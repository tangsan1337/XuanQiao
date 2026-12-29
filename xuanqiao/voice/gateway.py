# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Discord voice gateway (WebSocket v8) implementation.

This module owns the voice control plane only: the WebSocket handshake,
heartbeats, select-protocol, speaking state and DAVE signalling. Audio framing
and transport encryption live in :mod:`xuanqiao.voice.connection` and
:mod:`xuanqiao.voice.encryption`.

References
----------
- https://discord.com/developers/docs/topics/voice-connections
- https://discord.com/developers/docs/topics/opcodes-and-status-codes#voice
"""

# mypy: disable-error-code="explicit-any"

from __future__ import annotations

__all__: tuple[str, ...] = ("VOICE_GATEWAY_VERSION", "VoiceGateway", "VoiceReady", "VoiceSessionDescription")

import asyncio
import contextlib
import dataclasses
import enum
import inspect
import json
import logging
import struct
import time
import typing

import aiohttp

import xuanqiao.voice.errors as voice_errors
from xuanqiao import snowflakes
from xuanqiao.voice.dave.backend import DaveConfig
from xuanqiao.voice.dave.backend import create_backend

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import DaveBackend
    from xuanqiao._typing_facade import data_binding

_LOGGER: typing.Final[logging.Logger] = logging.getLogger("xuanqiao.voice.gateway")

VOICE_GATEWAY_VERSION: typing.Final[int] = 8

_HELLO_TIMEOUT = 15.0


class VoiceOp(enum.IntEnum):
    """Voice gateway opcodes."""

    IDENTIFY = 0
    SELECT_PROTOCOL = 1
    READY = 2
    HEARTBEAT = 3
    SESSION_DESCRIPTION = 4
    SPEAKING = 5
    HEARTBEAT_ACK = 6
    RESUME = 7
    HELLO = 8
    RESUMED = 9
    CLIENTS_CONNECT = 11
    CLIENT_DISCONNECT = 13
    MEDIA_SINK_WANTS = 15
    DAVE_PREPARE_TRANSITION = 21
    DAVE_EXECUTE_TRANSITION = 22
    DAVE_TRANSITION_READY = 23
    DAVE_PREPARE_EPOCH = 24
    DAVE_MLS_EXTERNAL_SENDER = 25
    DAVE_MLS_KEY_PACKAGE = 26
    DAVE_MLS_PROPOSALS = 27
    DAVE_MLS_COMMIT_WELCOME = 28
    DAVE_MLS_ANNOUNCE_COMMIT_TRANSITION = 29
    DAVE_MLS_WELCOME = 30
    DAVE_MLS_INVALID_COMMIT_WELCOME = 31


@dataclasses.dataclass(frozen=True, slots=True)
class VoiceReady:
    """The ``Ready`` payload of the voice gateway."""

    ssrc: int
    ip: str
    port: int
    modes: tuple[str, ...]
    experiments: tuple[str, ...] = ()


@dataclasses.dataclass(frozen=True, slots=True)
class VoiceSessionDescription:
    """The ``Session Description`` payload of the voice gateway."""

    mode: str
    secret_key: bytes
    dave_protocol_version: int


AsyncCallback = typing.Callable[..., typing.Awaitable[None] | None]


class VoiceGateway:
    """A single voice WebSocket connection."""

    __slots__ = (
        "_channel_id",
        "_close_code",
        "_closed",
        "_closed_event",
        "_dave",
        "_dave_config",
        "_dave_downgraded",
        "_dave_version",
        "_enable_dave",
        "_endpoint",
        "_external_sender",
        "_fatal_error",
        "_gateway_version",
        "_guild_id",
        "_heartbeat_interval",
        "_heartbeat_sent_at",
        "_heartbeat_task",
        "_hello_event",
        "_http",
        "_last_transition_id",
        "_latency",
        "_missed_acks",
        "_pending_transitions",
        "_reader_task",
        "_ready",
        "_ready_event",
        "_recognized_users",
        "_recovery_task",
        "_reinitializing",
        "_resumed_event",
        "_seq",
        "_session",
        "_session_event",
        "_session_id",
        "_ssl",
        "_token",
        "_user_id",
        "_ws",
        "on_clients_connect",
        "on_clients_disconnect",
        "on_closed",
        "on_dave_state",
        "on_ready",
        "on_session_description",
        "on_speaking",
    )

    def __init__(
        self,
        *,
        guild_id: int,
        channel_id: int,
        user_id: int,
        session_id: str,
        token: str,
        endpoint: str,
        dave_config: DaveConfig | None = None,
        enable_dave: bool = True,
        ssl: bool | None = None,
    ) -> None:
        self._guild_id = int(guild_id)
        self._channel_id = int(channel_id)
        self._user_id = int(user_id)
        self._session_id = session_id
        self._token = token
        self._endpoint = endpoint
        self._dave_config = dave_config or DaveConfig()
        self._enable_dave = enable_dave
        self._ssl = ssl

        self._ws: aiohttp.ClientWebSocketResponse | None = None
        self._http: aiohttp.ClientSession | None = None
        self._heartbeat_task: asyncio.Task[None] | None = None
        self._reader_task: asyncio.Task[None] | None = None
        self._recovery_task: asyncio.Task[None] | None = None
        self._hello_event = asyncio.Event()
        self._ready_event = asyncio.Event()
        self._session_event = asyncio.Event()
        self._resumed_event = asyncio.Event()
        self._closed_event = asyncio.Event()
        self._closed = False
        self._close_code: int | None = None
        self._fatal_error: BaseException | None = None
        self._ready: VoiceReady | None = None
        self._session: VoiceSessionDescription | None = None
        self._seq = -1
        self._latency: float | None = None
        self._missed_acks = 0
        self._heartbeat_interval = 0.0
        self._heartbeat_sent_at: float | None = None
        self._gateway_version = 0

        self._dave: DaveBackend | None = None
        self._dave_version = 0
        self._dave_downgraded = False
        self._external_sender: bytes | None = None
        self._recognized_users: set[int] = {self._user_id}
        self._pending_transitions: dict[int, int] = {}
        self._last_transition_id: int | None = None
        self._reinitializing = False

        self.on_ready: AsyncCallback | None = None
        self.on_session_description: AsyncCallback | None = None
        self.on_speaking: AsyncCallback | None = None
        self.on_clients_connect: AsyncCallback | None = None
        self.on_clients_disconnect: AsyncCallback | None = None
        self.on_dave_state: AsyncCallback | None = None
        self.on_closed: AsyncCallback | None = None

    # ------------------------------------------------------------------
    # Public state
    # ------------------------------------------------------------------
    @property
    def guild_id(self) -> int:
        return self._guild_id

    @property
    def channel_id(self) -> int:
        return self._channel_id

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def ssrc(self) -> int | None:
        return self._ready.ssrc if self._ready is not None else None

    @property
    def ready(self) -> VoiceReady | None:
        return self._ready

    @property
    def session(self) -> VoiceSessionDescription | None:
        return self._session

    @property
    def dave(self) -> DaveBackend | None:
        return self._dave

    @property
    def dave_protocol_version(self) -> int:
        return self._dave_version

    @property
    def gateway_version(self) -> int:
        """Voice gateway version reported by the server in ``Hello`` (0 if unknown)."""
        return self._gateway_version

    @property
    def dave_downgraded(self) -> bool:
        return self._dave_downgraded

    @property
    def latency(self) -> float | None:
        return self._latency

    @property
    def seq(self) -> int:
        return self._seq

    @property
    def close_code(self) -> int | None:
        return self._close_code

    @property
    def is_connected(self) -> bool:
        return self._ws is not None and not self._closed and self._session is not None

    @property
    def recognized_users(self) -> frozenset[int]:
        return frozenset(self._recognized_users)

    # ------------------------------------------------------------------
    # Connection lifecycle
    # ------------------------------------------------------------------
    async def connect(self, *, timeout: float = 15.0) -> VoiceReady:
        """Open the WebSocket, identify and wait for the ``Ready`` payload."""
        self._seq = -1
        self._ready = None
        self._session = None
        try:
            await self._open_socket(timeout)
            await self._send_identify()
            if not await self._wait_for_event(self._ready_event, timeout=timeout):
                self._raise_connection_failure("Ready")
            if self._fatal_error is not None:
                raise self._fatal_error  # noqa: TRY301
            assert self._ready is not None
        except Exception:
            await self.close()
            raise
        else:
            return self._ready

    @property
    def can_resume(self) -> bool:
        """Whether the current session can be resumed after a transport drop."""
        return self._ready is not None and bool(self._session_id) and bool(self._token)

    async def resume_connection(self, *, timeout: float = 15.0) -> VoiceReady:
        """Reconnect the WebSocket and resume the interrupted voice session.

        Resuming keeps the SSRC, the transport key and the DAVE MLS group, so
        playback and decryption continue without a new handshake. If the voice
        server rejects the resume the caller is expected to fall back to a full
        identify.
        """
        if not self.can_resume:
            msg = "voice session cannot be resumed"
            raise voice_errors.VoiceStateError(msg)

        # A rejected resume closes the socket, which would otherwise be treated
        # as a fatal gateway failure before the caller can fall back.
        callback = self.on_closed
        self.on_closed = None
        try:
            await self._close_socket()
            await self._open_socket(timeout)
            await self.resume()
            await self.wait_for_resume(timeout=timeout)
            if self._fatal_error is not None:
                raise self._fatal_error  # noqa: TRY301
            assert self._ready is not None
        except Exception:
            await self.close()
            raise
        finally:
            self.on_closed = callback
        return self._ready

    async def wait_for_session_description(self, *, timeout: float = 15.0) -> VoiceSessionDescription:
        """Wait until Discord sends the transport encryption key."""
        if not await self._wait_for_event(self._session_event, timeout=timeout):
            self._raise_connection_failure("Session Description")
        if self._fatal_error is not None:
            raise self._fatal_error
        assert self._session is not None
        return self._session

    async def select_protocol(self, address: str, port: int, mode: str) -> None:
        """Send voice opcode 1 exactly once per session."""
        await self.send_json(
            {
                "op": int(VoiceOp.SELECT_PROTOCOL),
                "d": {"protocol": "udp", "data": {"address": address, "port": port, "mode": mode}},
            }
        )

    async def set_speaking(self, speaking: bool) -> None:
        """Send a speaking state update (opcode 5)."""
        ssrc = self.ssrc
        if ssrc is None:
            return
        await self.send_json(
            {"op": int(VoiceOp.SPEAKING), "d": {"speaking": 1 if speaking else 0, "delay": 0, "ssrc": ssrc}}
        )

    async def set_media_sink_wants(self, wants: typing.Mapping[int, int], *, default: int = 100) -> None:
        """Ask the SFU which SSRCs to send (opcode 15)."""
        payload: dict[str, int] = {"any": default}
        for ssrc, value in wants.items():
            payload[str(ssrc)] = value
        await self.send_json({"op": int(VoiceOp.MEDIA_SINK_WANTS), "d": payload})

    async def resume(self) -> None:
        """Send opcode 7 to resume an interrupted session."""
        await self.send_json(
            {
                "op": int(VoiceOp.RESUME),
                "d": {
                    "server_id": str(self._guild_id),
                    "session_id": self._session_id,
                    "token": self._token,
                    "seq_ack": self._seq,
                },
            }
        )

    async def wait_for_resume(self, *, timeout: float = 15.0) -> None:
        """Wait for the ``Resumed`` opcode, failing fast if the socket closes."""
        if await self._wait_for_event(self._resumed_event, timeout=timeout):
            return
        self._raise_connection_failure("Resumed")

    async def _wait_for_event(self, event: asyncio.Event, *, timeout: float) -> bool:
        """Wait for ``event`` or return ``False`` when the socket closes or times out."""
        if event.is_set():
            return True
        if self._closed_event.is_set():
            return False
        waiter = asyncio.create_task(event.wait())
        closed = asyncio.create_task(self._closed_event.wait())
        tasks = {waiter, closed}
        try:
            await asyncio.wait(tasks, timeout=timeout, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for task in tasks:
                if not task.done():
                    task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await asyncio.gather(*tasks)
        return event.is_set()

    def _raise_connection_failure(self, stage: str) -> typing.NoReturn:
        if self._fatal_error is not None:
            raise self._fatal_error
        if self._closed_event.is_set():
            msg = f"voice gateway closed before {stage}"
            raise voice_errors.VoiceGatewayClosedError(self._close_code, msg)
        msg = f"timed out waiting for the voice gateway {stage}"
        raise TimeoutError(msg)

    async def close(self, code: int = 1000, reason: str = "", *, keep_dave: bool = False) -> None:
        """Close the WebSocket and release its resources.

        ``keep_dave`` leaves the MLS session intact so that a later resume can
        reuse it; it is only appropriate while the transport is being replaced.
        """
        if self._dave is not None and not keep_dave:
            with contextlib.suppress(Exception):
                self._dave.close()
            self._dave = None
        await self._close_socket(code, reason)

    async def _open_socket(self, timeout: float) -> None:
        """Open the WebSocket and wait for ``Hello``."""
        self._closed = False
        self._close_code = None
        self._fatal_error = None
        self._hello_event.clear()
        self._ready_event.clear()
        self._session_event.clear()
        self._resumed_event.clear()
        self._closed_event.clear()

        url = self._build_url()
        _LOGGER.debug("connecting to voice gateway %s", url)
        self._http = aiohttp.ClientSession()
        if self._ssl is None:
            socket = self._http.ws_connect(url, max_msg_size=0, heartbeat=None)
        else:
            socket = self._http.ws_connect(url, max_msg_size=0, ssl=self._ssl, heartbeat=None)
        self._ws = await asyncio.wait_for(socket, timeout)
        self._reader_task = asyncio.create_task(self._reader(), name="xuanqiao-voice-gateway-reader")
        if not await self._wait_for_event(self._hello_event, timeout=_HELLO_TIMEOUT):
            self._raise_connection_failure("Hello")

    async def _close_socket(self, code: int = 1000, reason: str = "") -> None:
        """Close the WebSocket and its tasks, keeping the DAVE session."""
        current = asyncio.current_task()
        for task in (self._heartbeat_task, self._reader_task, self._recovery_task):
            if task is not None and task is not current:
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task
        self._heartbeat_task = None
        self._reader_task = None
        self._recovery_task = None

        ws = self._ws
        self._ws = None
        if ws is not None and not ws.closed:
            with contextlib.suppress(Exception):
                await ws.close(code=code, message=reason.encode())
        if self._http is not None:
            with contextlib.suppress(Exception):
                await self._http.close()
            self._http = None
        self._closed = True
        self._closed_event.set()

    # ------------------------------------------------------------------
    # Sending
    # ------------------------------------------------------------------
    async def send_json(self, payload: data_binding.JSONObject) -> None:
        ws = self._ws
        if ws is None or ws.closed:
            msg = "voice gateway is not connected"
            raise voice_errors.VoiceStateError(msg)
        await ws.send_str(json.dumps(payload, separators=(",", ":")))

    async def send_binary(self, op: int, payload: bytes) -> None:
        ws = self._ws
        if ws is None or ws.closed:
            msg = "voice gateway is not connected"
            raise voice_errors.VoiceStateError(msg)
        await ws.send_bytes(bytes((op,)) + payload)

    async def _send_identify(self) -> None:
        max_version = self._dave_config.protocol_version if self._enable_dave else 0
        await self.send_json(
            {
                "op": int(VoiceOp.IDENTIFY),
                "d": {
                    "server_id": str(self._guild_id),
                    "user_id": str(self._user_id),
                    "session_id": self._session_id,
                    "token": self._token,
                    "max_dave_protocol_version": max_version,
                },
            }
        )

    # ------------------------------------------------------------------
    # Receive loop
    # ------------------------------------------------------------------
    async def _reader(self) -> None:  # noqa: PLR0912
        assert self._ws is not None
        try:
            async for message in self._ws:
                if message.type is aiohttp.WSMsgType.TEXT:
                    payload = json.loads(message.data)
                    seq = payload.get("seq")
                    if isinstance(seq, int):
                        self._seq = seq
                    await self._handle_json(int(payload["op"]), payload.get("d") or {})
                elif message.type is aiohttp.WSMsgType.BINARY:
                    data = typing.cast("bytes", message.data)
                    if len(data) < 3:
                        continue
                    seq, op = struct.unpack_from(">HB", data)
                    self._seq = seq
                    await self._handle_binary(op, data[3:])
                elif message.type is aiohttp.WSMsgType.CLOSED:
                    self._close_code = self._ws.close_code
                    break
                elif message.type is aiohttp.WSMsgType.ERROR:
                    raise voice_errors.VoiceGatewayClosedError(self._ws.close_code, str(self._ws.exception()))  # noqa: TRY301
        except asyncio.CancelledError:
            raise
        except voice_errors.VoiceGatewayClosedError:
            raise
        except Exception as exc:  # surfaced to the connection owner
            self._fatal_error = exc
            _LOGGER.debug("voice gateway reader stopped: %s", exc)
        finally:
            self._closed = True
            self._closed_event.set()
            if self._fatal_error is None and self._close_code is None:
                self._close_code = self._ws.close_code
            if self.on_closed is not None:
                await self._call(self.on_closed, self._fatal_error or self._close_code)

    async def _handle_json(self, op: int, data: data_binding.JSONObject) -> None:  # noqa: C901, PLR0912, PLR0915
        if op == VoiceOp.HELLO:
            version = data.get("v")
            if isinstance(version, int):
                self._gateway_version = version
                if version < VOICE_GATEWAY_VERSION:
                    _LOGGER.warning(
                        "voice gateway negotiated v%s but v%s was requested; "
                        "opcodes or buffered resume may behave differently",
                        version,
                        VOICE_GATEWAY_VERSION,
                    )
                elif version > VOICE_GATEWAY_VERSION:
                    _LOGGER.info(
                        "voice gateway negotiated v%s, newer than the v%s requested", version, VOICE_GATEWAY_VERSION
                    )
            else:
                _LOGGER.debug("voice Hello did not include a gateway version")
            self._heartbeat_interval = float(data["heartbeat_interval"]) / 1000.0
            self._hello_event.set()
            self._start_heartbeat()
        elif op == VoiceOp.READY:
            self._ready = VoiceReady(
                ssrc=int(data["ssrc"]),
                ip=str(data["ip"]),
                port=int(data["port"]),
                modes=tuple(str(mode) for mode in data.get("modes", ())),
                experiments=tuple(str(item) for item in data.get("experiments", ())),
            )
            self._ready_event.set()
            if self.on_ready is not None:
                await self._call(self.on_ready, self._ready)
        elif op == VoiceOp.HEARTBEAT_ACK:
            if self._heartbeat_sent_at is not None:
                self._latency = max(0.0, time.monotonic() - self._heartbeat_sent_at)
                self._heartbeat_sent_at = None
            self._missed_acks = 0
        elif op == VoiceOp.RESUMED:
            self._resumed_event.set()
        elif op == VoiceOp.SESSION_DESCRIPTION:
            secret_key = data.get("secret_key", ())
            self._session = VoiceSessionDescription(
                mode=str(data["mode"]),
                secret_key=bytes(int(value) & 0xFF for value in secret_key),
                dave_protocol_version=int(data.get("dave_protocol_version", 0)),
            )
            await self._init_dave(self._session.dave_protocol_version)
            await self.set_speaking(False)
            self._session_event.set()
            if self.on_session_description is not None:
                await self._call(self.on_session_description, self._session)
        elif op == VoiceOp.SPEAKING:
            user_id = int(data["user_id"]) if "user_id" in data else None
            ssrc = int(data["ssrc"])
            speaking = int(data["speaking"])
            if self.on_speaking is not None:
                await self._call(self.on_speaking, user_id, ssrc, speaking)
        elif op == VoiceOp.CLIENTS_CONNECT:
            user_ids = tuple(int(value) for value in data.get("user_ids", ()))
            self._recognized_users.update(user_ids)
            self._add_dave_users(user_ids)
            if self.on_clients_connect is not None:
                await self._call(self.on_clients_connect, user_ids)
        elif op == VoiceOp.CLIENT_DISCONNECT:
            user_id = int(data["user_id"])
            self._recognized_users.discard(user_id)
            if self._dave is not None:
                self._remove_dave_user(user_id)
            if self.on_clients_disconnect is not None:
                await self._call(self.on_clients_disconnect, user_id)
        elif op == VoiceOp.DAVE_PREPARE_TRANSITION:
            transition_id = int(data["transition_id"])
            protocol_version = int(data["protocol_version"])
            dave = self._dave
            if protocol_version > 0 and dave is None:
                try:
                    await self._reinit_dave(protocol_version)
                except Exception as exc:
                    await self._fail_dave(exc)
                    return
                dave = self._dave
            if dave is not None:
                try:
                    dave.prepare_transition(transition_id, protocol_version)
                except Exception as exc:
                    _LOGGER.warning("failed to prepare DAVE transition %s: %s", transition_id, exc)
                    return
            if transition_id == 0:
                # The initialisation transition is applied immediately and
                # does not require an Execute Transition from the gateway.
                self._pending_transitions.pop(transition_id, None)
                self._apply_dave_version(protocol_version, transition_id=transition_id)
                await self._emit_dave_state()
            else:
                self._pending_transitions[transition_id] = protocol_version
                if protocol_version == 0 and dave is not None:
                    with contextlib.suppress(Exception):
                        dave.set_passthrough_mode(True)
                await self.send_json({"op": int(VoiceOp.DAVE_TRANSITION_READY), "d": {"transition_id": transition_id}})
        elif op == VoiceOp.DAVE_EXECUTE_TRANSITION:
            transition_id = int(data["transition_id"])
            version = self._pending_transitions.pop(transition_id, None)
            if version is None:
                _LOGGER.debug("ignoring unknown DAVE execute transition %s", transition_id)
                return
            dave = self._dave
            if dave is not None:
                try:
                    executed = dave.execute_transition(transition_id)
                except Exception as exc:
                    await self._recover_dave(transition_id, exc)
                    return
                if not executed:
                    _LOGGER.warning("DAVE backend did not execute transition %s", transition_id)
                    return
            self._apply_dave_version(version, transition_id=transition_id)
            await self._emit_dave_state()
        elif op == VoiceOp.DAVE_PREPARE_EPOCH:
            epoch = int(data["epoch"])
            protocol_version = int(data["protocol_version"])
            if epoch == 1:
                self._reinitializing = False
                try:
                    await self._reinit_dave(protocol_version)
                except Exception as exc:
                    await self._fail_dave(exc)
            else:
                _LOGGER.debug("ignoring DAVE prepare epoch %s (protocol version %s)", epoch, protocol_version)
        else:
            _LOGGER.debug("unhandled voice gateway opcode %s", op)

    async def _handle_binary(self, op: int, payload: bytes) -> None:  # noqa: PLR0912
        if op == VoiceOp.DAVE_MLS_EXTERNAL_SENDER:
            self._external_sender = payload
            if self._dave is not None:
                try:
                    self._dave.set_external_sender(payload)
                except Exception as exc:
                    # The external sender is re-applied to every new MLS group;
                    # a duplicate after the group is established is harmless.
                    _LOGGER.warning("failed to apply DAVE external sender: %s", exc)
        elif op == VoiceOp.DAVE_MLS_PROPOSALS:
            if self._dave is None or len(payload) < 1:
                return
            operation = payload[0]
            if operation not in (0, 1):
                _LOGGER.warning("ignoring DAVE proposals with unknown operation %s", operation)
                return
            proposals = payload[1:]
            try:
                from xuanqiao.voice.dave.backend import ProposalsOperation

                result = self._dave.process_proposals(
                    ProposalsOperation.APPEND if operation == 0 else ProposalsOperation.REVOKE,
                    proposals,
                    tuple(self._recognized_users),
                )
            except Exception as exc:
                _LOGGER.warning("failed to process DAVE proposals: %s", exc)
                return
            if result is not None:
                commit = result.commit or b""
                welcome = result.welcome or b""
                if commit:
                    await self.send_binary(VoiceOp.DAVE_MLS_COMMIT_WELCOME, commit + welcome)
        elif op == VoiceOp.DAVE_MLS_ANNOUNCE_COMMIT_TRANSITION:
            if self._dave is None or len(payload) < 2:
                return
            transition_id = struct.unpack_from(">H", payload)[0]
            commit = payload[2:]
            try:
                applied = self._dave.process_commit(commit)
                if not applied:
                    _LOGGER.debug("ignored DAVE commit for transition %s", transition_id)
                    return
                await self._prepare_joined_transition(transition_id)
            except Exception as exc:
                await self._recover_dave(transition_id, exc)
        elif op == VoiceOp.DAVE_MLS_WELCOME:
            if self._dave is None or len(payload) < 2:
                return
            transition_id = struct.unpack_from(">H", payload)[0]
            welcome = payload[2:]
            try:
                self._dave.process_welcome(welcome, tuple(self._recognized_users))
                await self._prepare_joined_transition(transition_id)
            except Exception as exc:
                await self._recover_dave(transition_id, exc)
        else:
            _LOGGER.debug("unhandled binary voice opcode %s (%d bytes)", op, len(payload))

    # ------------------------------------------------------------------
    # DAVE
    # ------------------------------------------------------------------
    async def _init_dave(self, version: int) -> None:
        self._pending_transitions.clear()
        self._last_transition_id = None
        self._reinitializing = False
        if version <= 0:
            self._dave_version = 0
            self._dave_downgraded = True
            if self._enable_dave:
                _LOGGER.warning("voice server negotiated DAVE v0; media is protected by transport encryption only")
            if self._dave is not None:
                with contextlib.suppress(Exception):
                    self._dave.reset()
                    self._dave.set_passthrough_mode(True)
            return

        if not self._enable_dave:
            msg = "Discord requires DAVE but this voice connection disabled it"
            self._fatal_error = voice_errors.DaveUnavailableError(msg)
            with contextlib.suppress(Exception):
                await self.close(4017, "DAVE required")
            return

        self._dave_version = version
        self._dave_downgraded = False
        try:
            self._create_dave(version)
            assert self._dave is not None
            if self._external_sender is not None:
                self._dave.set_external_sender(self._external_sender)
            self._add_dave_users(self._recognized_users)
            key_package = self._dave.get_serialized_key_package()
            await self.send_binary(VoiceOp.DAVE_MLS_KEY_PACKAGE, key_package)
        except Exception as exc:
            await self._fail_dave(exc)
            return

        await self._emit_dave_state()

    def _create_dave(self, version: int) -> None:
        if self._dave is not None:
            with contextlib.suppress(Exception):
                self._dave.close()
        config = dataclasses.replace(self._dave_config, protocol_version=version)
        self._dave = create_backend(config, user_id=self._user_id, channel_id=self._channel_id)
        # libdave derives the outbound codec from the SSRC, so it must know our
        # SSRC before the first frame is encrypted.
        if self._ready is not None:
            self._dave.set_ssrc(self._ready.ssrc)

    async def _reinit_dave(self, version: int) -> None:
        self._pending_transitions.clear()
        if version <= 0:
            self._dave_version = 0
            self._dave_downgraded = True
            self._reinitializing = False
            if self._dave is not None:
                with contextlib.suppress(Exception):
                    self._dave.reset()
                    self._dave.set_passthrough_mode(True)
            await self._emit_dave_state()
            return

        self._dave_version = version
        self._dave_downgraded = False
        if self._dave is None:
            self._create_dave(version)
        else:
            # Reuse the existing MLS session so davey keeps the current
            # encryption/decryption keys until the next transition replaces them.
            self._dave.reinit(protocol_version=version, user_id=self._user_id, channel_id=self._channel_id)
        dave = self._dave
        assert dave is not None
        if self._external_sender is not None:
            dave.set_external_sender(self._external_sender)
        self._add_dave_users(self._recognized_users)
        key_package = dave.get_serialized_key_package()
        await self.send_binary(VoiceOp.DAVE_MLS_KEY_PACKAGE, key_package)

    async def _prepare_joined_transition(self, transition_id: int) -> None:
        dave = self._dave
        if dave is None:
            return
        version = self._dave_version
        self._reinitializing = False
        dave.prepare_transition(transition_id, version)
        if transition_id == 0:
            self._pending_transitions.pop(transition_id, None)
            self._apply_dave_version(version, transition_id=transition_id)
            await self._emit_dave_state()
            return
        self._pending_transitions[transition_id] = version
        await self.send_json({"op": int(VoiceOp.DAVE_TRANSITION_READY), "d": {"transition_id": transition_id}})

    def _apply_dave_version(self, version: int, *, transition_id: int | None = None) -> None:
        self._dave_version = version
        self._dave_downgraded = version == 0
        if version == 0:
            self._reinitializing = False
        if transition_id not in (None, 0):
            self._last_transition_id = transition_id
        dave = self._dave
        if dave is None:
            return
        with contextlib.suppress(Exception):
            if version == 0:
                dave.set_passthrough_mode(True)
            else:
                dave.set_passthrough_mode(False, 10)

    async def _emit_dave_state(self) -> None:
        if self.on_dave_state is None:
            return
        dave = self._dave
        ready = False
        epoch: int | None = None
        if self._dave_version > 0 and dave is not None:
            try:
                ready = bool(dave.ready)
                epoch = dave.epoch
            except Exception:
                ready = False
                epoch = None
        await self._call(self.on_dave_state, self._dave_version, ready, epoch)

    def request_dave_recovery(self) -> None:
        """Request a DAVE group recovery after persistent decrypt failures."""
        if self._closed or self._reinitializing or self._dave is None:
            return
        if self._recovery_task is not None and not self._recovery_task.done():
            return
        transition_id = self._last_transition_id
        if transition_id is None:
            return
        _LOGGER.warning("DAVE decryption keeps failing; requesting recovery for transition %s", transition_id)
        self._recovery_task = asyncio.create_task(
            self._recover_dave(transition_id), name="xuanqiao-voice-dave-recovery"
        )
        self._recovery_task.add_done_callback(_log_task_exception)

    def _add_dave_users(self, user_ids: typing.Iterable[int]) -> None:
        dave = self._dave
        if dave is None:
            return
        add = getattr(dave, "add_recognized_user", None)
        if add is None:
            return
        for user_id in user_ids:
            with contextlib.suppress(Exception):
                add(user_id)

    def _remove_dave_user(self, user_id: int) -> None:
        dave = self._dave
        if dave is None:
            return
        remove = getattr(dave, "remove_recognized_user", None)
        if remove is not None:
            with contextlib.suppress(Exception):
                remove(user_id)

    async def _fail_dave(self, exc: BaseException) -> None:
        msg = f"DAVE is required but could not be initialised: {exc}"
        self._fatal_error = voice_errors.DaveUnavailableError(msg)
        _LOGGER.error(msg)
        with contextlib.suppress(Exception):
            await self.close(4017, "DAVE required")

    async def _recover_dave(self, transition_id: int, exc: BaseException | None = None) -> None:
        if self._reinitializing:
            _LOGGER.debug("ignoring repeated DAVE recovery for transition %s", transition_id)
            return
        if exc is not None:
            _LOGGER.warning("DAVE transition %s failed: %s", transition_id, exc)
        self._reinitializing = True
        with contextlib.suppress(Exception):
            await self.send_json(
                {"op": int(VoiceOp.DAVE_MLS_INVALID_COMMIT_WELCOME), "d": {"transition_id": transition_id}}
            )
        try:
            await self._reinit_dave(max(self._dave_version, 1))
        except Exception as reinit_exc:
            await self._fail_dave(reinit_exc)

    # ------------------------------------------------------------------
    # Heartbeat
    # ------------------------------------------------------------------
    def _start_heartbeat(self) -> None:
        if self._heartbeat_task is None or self._heartbeat_task.done():
            self._heartbeat_task = asyncio.create_task(self._heartbeat(), name="xuanqiao-voice-heartbeat")

    async def _heartbeat(self) -> None:
        try:
            while not self._closed:
                await asyncio.sleep(self._heartbeat_interval)
                if self._closed:
                    return
                self._missed_acks += 1
                if self._missed_acks > 2:
                    raise voice_errors.VoiceGatewayClosedError(4000, "voice heartbeat was not acknowledged")  # noqa: TRY301
                self._heartbeat_sent_at = time.monotonic()
                await self.send_json(
                    {"op": int(VoiceOp.HEARTBEAT), "d": {"t": int(time.time() * 1000), "seq_ack": self._seq}}
                )
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            _LOGGER.warning("voice heartbeat stopped: %s", exc)
            self._fatal_error = exc
            with contextlib.suppress(Exception):
                # Keep DAVE alive: the connection layer resumes this session.
                await self.close(4000, keep_dave=True)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _build_url(self) -> str:
        endpoint = self._endpoint
        for prefix in ("wss://", "https://"):
            if endpoint.startswith(prefix):
                endpoint = endpoint[len(prefix) :]
                break
        endpoint = endpoint.rstrip("/")
        return f"wss://{endpoint}/?v={VOICE_GATEWAY_VERSION}"

    async def _call(self, callback: AsyncCallback, *args: object) -> None:
        try:
            result = callback(*args)
            if inspect.isawaitable(result):
                await result
        except Exception:
            _LOGGER.exception("voice gateway callback raised")


def _log_task_exception(task: asyncio.Task[None]) -> None:
    if task.cancelled():
        return
    exc = task.exception()
    if exc is not None:
        _LOGGER.warning("voice background task failed: %s", exc)


_ = snowflakes  # re-exported typing helper kept for future use
