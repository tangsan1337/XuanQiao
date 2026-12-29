# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import typing
import pytest
from xuanqiao.voice import encryption
from xuanqiao.voice import errors
from xuanqiao.voice import gateway as gateway_module
from xuanqiao.voice import media
from xuanqiao.voice import rtp
from xuanqiao.voice import udp
from xuanqiao.voice.dave import DaveBackend
from xuanqiao.voice.dave import DaveConfig
from xuanqiao.voice.dave import create_backend
from xuanqiao.voice.dave import davey_available
from xuanqiao.voice.dave import libdave_available
from xuanqiao.voice.gateway import VoiceGateway


class _FakeDaveBackend:
    def __init__(self, *, ready: bool = True, can_encrypt: bool = True) -> None:
        self.ready = ready
        self.can_encrypt = can_encrypt
        self.epoch: int | None = None
        self.voice_privacy_code: str | None = None
        self.prepared: list[tuple[int, int]] = []
        self.executed: list[int] = []
        self.passthrough_calls: list[tuple[bool, int | None]] = []
        self.reinitialised: list[tuple[int, int, int, object | None]] = []
        self.external_senders: list[bytes] = []
        self.welcomes: list[tuple[bytes, tuple[int, ...] | None]] = []
        self.resets = 0
        self.closed = False
        self.key_packages = 0

    def set_ssrc(self, ssrc: int) -> None:
        del ssrc

    def reinit(self, *, protocol_version: int, user_id: int, channel_id: int, key_pair: object | None = None) -> None:
        self.reinitialised.append((protocol_version, user_id, channel_id, key_pair))

    def set_external_sender(self, data: bytes) -> None:
        self.external_senders.append(data)

    def get_serialized_key_package(self) -> bytes:
        self.key_packages += 1
        return b"key-package"

    def process_proposals(
        self, operation: object, proposals: bytes, expected_user_ids: typing.Sequence[int] | None = None
    ) -> None:
        del operation, proposals, expected_user_ids
        return None

    def process_commit(self, commit: bytes) -> bool:
        del commit
        return True

    def process_welcome(self, welcome: bytes, recognized_user_ids: typing.Sequence[int] | None = None) -> None:
        self.welcomes.append((welcome, tuple(recognized_user_ids) if recognized_user_ids is not None else None))

    def prepare_transition(self, transition_id: int, protocol_version: int) -> None:
        self.prepared.append((transition_id, protocol_version))

    def execute_transition(self, transition_id: int) -> bool:
        self.executed.append(transition_id)
        return True

    def encrypt_opus(self, frame: bytes) -> bytes:
        return b"enc:" + frame

    def decrypt(self, user_id: int, frame: bytes) -> bytes:
        del user_id
        return b"dec:" + frame

    def can_passthrough(self, user_id: int) -> bool:
        del user_id
        return False

    def set_passthrough_mode(self, enabled: bool, expiry_seconds: int | None = None) -> None:
        self.passthrough_calls.append((enabled, expiry_seconds))

    def reset(self) -> None:
        self.resets += 1

    def close(self) -> None:
        self.closed = True


class _PacketStreamUDP:
    def __init__(self, datagrams: list[bytes]) -> None:
        self._datagrams = datagrams

    async def packets(self) -> typing.AsyncIterator[bytes]:
        for datagram in self._datagrams:
            yield datagram


class _PayloadEncryption:
    def decrypt(self, packet: rtp.RTPPacket) -> bytes:
        return packet.payload


def _make_gateway() -> VoiceGateway:
    return VoiceGateway(
        guild_id=1, channel_id=2, user_id=3, session_id="session", token="token", endpoint="example.discord.media"
    )


@pytest.mark.skipif(not davey_available(), reason="davey is not installed")
def test_davey_backend_basics() -> None:
    backend = create_backend(DaveConfig(backend="davey"), user_id=123, channel_id=456)
    try:
        assert backend.protocol_version == 1
        key_package = backend.get_serialized_key_package()
        assert len(key_package) > 32
        assert backend.can_encrypt is False
        assert backend.voice_privacy_code is None
        backend.set_ssrc(1234)
    finally:
        backend.close()


@pytest.mark.skipif(not libdave_available(), reason="libdave is not available")
def test_libdave_backend_basics() -> None:
    backend = create_backend(DaveConfig(backend="libdave"), user_id=123, channel_id=456)
    try:
        assert backend.protocol_version == 1
        key_package = backend.get_serialized_key_package()
        assert len(key_package) > 32
        assert backend.encrypt_opus(b"frame") == b"frame"
        backend.set_ssrc(1234)
    finally:
        backend.close()


def test_libdave_reinit_reinitialises_session_with_group_id(monkeypatch: pytest.MonkeyPatch) -> None:
    from xuanqiao.voice.dave import libdave_backend

    initialised: list[tuple[object, int, int, bytes]] = []
    cleared: list[bool] = []

    class FakeLib:
        def daveSessionInit(self, session: object, version: int, channel_id: int, user_id: bytes) -> None:
            initialised.append((session, version, channel_id, user_id))

    backend = object.__new__(libdave_backend.LibdaveBackend)
    backend._lib = FakeLib()
    backend._session = object()
    backend._user_id = 1
    backend._channel_id = 2
    backend._pending_transition = 9
    backend._pending_version = 0
    backend._ready = True
    session = backend._session
    monkeypatch.setattr(libdave_backend.LibdaveBackend, "_clear_media_state", lambda _self: cleared.append(True))
    backend.reinit(protocol_version=1, user_id=123, channel_id=456)
    assert cleared == [True]
    assert initialised == [(session, 1, 456, b"123")]
    assert backend._user_id == 123
    assert backend._channel_id == 456
    assert backend._pending_transition is None
    assert backend._pending_version == 1


def test_libdave_process_proposals_reincludes_operation(monkeypatch: pytest.MonkeyPatch) -> None:
    from xuanqiao.voice.dave import backend as backend_module
    from xuanqiao.voice.dave import libdave_backend

    proposals = b"A\xee\x00\x01"
    captured: list[bytes] = []

    class FakeLib:
        daveSessionProcessProposals = object()

    def fake_read_owned_bytes(_self: object, _function: object, *args: object) -> bytes:
        buffer = args[1]
        length = args[2]
        captured.append(bytes(buffer[:length]))
        return b""

    backend = object.__new__(libdave_backend.LibdaveBackend)
    backend._lib = FakeLib()
    backend._session = object()
    monkeypatch.setattr(libdave_backend.LibdaveBackend, "_read_owned_bytes", fake_read_owned_bytes)
    assert backend.process_proposals(backend_module.ProposalsOperation.APPEND, proposals) is None
    assert backend.process_proposals(backend_module.ProposalsOperation.REVOKE, proposals) is None
    assert captured == [b"\x00" + proposals, b"\x01" + proposals]


def test_missing_backends_raise_instead_of_downgrading(monkeypatch: pytest.MonkeyPatch) -> None:
    from xuanqiao.voice.dave import backend as backend_module
    from xuanqiao.voice.dave import libdave_backend

    monkeypatch.setattr(backend_module, "davey_available", lambda: False)
    monkeypatch.setattr(libdave_backend.LibdaveBackend, "is_available", staticmethod(lambda *_args, **_kwargs: False))
    with pytest.raises(errors.DaveUnavailableError):
        create_backend(DaveConfig(backend="auto"), user_id=1, channel_id=2)


def test_media_drops_frames_when_dave_is_required_but_missing() -> None:
    plane = media.VoiceMedia(ssrc=1)
    plane.bind_dave(None, protocol_version=1, downgraded=False)
    assert plane._protect_frame(b"frame") is None


def test_media_passes_silence_and_transport_only_frames() -> None:
    plane = media.VoiceMedia(ssrc=1)
    plane.bind_dave(None, protocol_version=1, downgraded=True)
    assert plane._protect_frame(b"frame") == b"frame"
    plane.bind_dave(None, protocol_version=1, downgraded=False)
    assert plane._protect_frame(media._SILENCE_FRAME) == media._SILENCE_FRAME


@pytest.mark.skipif(not davey_available(), reason="davey is not installed")
def test_davey_backend_reinit_reuses_session() -> None:
    backend = create_backend(DaveConfig(backend="davey"), user_id=123, channel_id=456)
    try:
        session = backend._session  # type: ignore[attr-defined]
        backend.reinit(protocol_version=1, user_id=123, channel_id=456)
        assert backend._session is session  # type: ignore[attr-defined]
        assert backend.protocol_version == 1
    finally:
        backend.close()


@pytest.mark.asyncio
async def test_prepare_transition_keeps_media_encrypted_until_execute(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = _FakeDaveBackend()
    gateway = _make_gateway()
    gateway._dave = typing.cast(DaveBackend, fake)
    gateway._dave_version = 1
    plane = media.VoiceMedia(ssrc=1)
    plane.bind_dave(gateway.dave, protocol_version=1, downgraded=False)
    states: list[int] = []

    async def on_state(version: int, ready: bool, epoch: int | None) -> None:
        del ready, epoch
        states.append(version)
        plane.update_dave_state(gateway.dave, protocol_version=version, downgraded=version == 0)

    gateway.on_dave_state = on_state
    sent_json: list[object] = []

    async def fake_send_json(_self: object, payload: object) -> None:
        sent_json.append(payload)

    monkeypatch.setattr(VoiceGateway, "send_json", fake_send_json)
    await gateway._handle_json(
        gateway_module.VoiceOp.DAVE_PREPARE_TRANSITION, {"transition_id": 10, "protocol_version": 0}
    )
    assert fake.prepared == [(10, 0)]
    assert fake.passthrough_calls == [(True, None)]
    assert sent_json == [{"op": int(gateway_module.VoiceOp.DAVE_TRANSITION_READY), "d": {"transition_id": 10}}]
    assert states == []
    assert plane._dave_version == 1
    assert plane._dave_downgraded is False
    assert plane._protect_frame(b"opus") == b"enc:opus"

    await gateway._handle_json(gateway_module.VoiceOp.DAVE_EXECUTE_TRANSITION, {"transition_id": 10})
    assert fake.executed == [10]
    assert states == [0]
    assert gateway.dave_protocol_version == 0
    assert gateway.dave_downgraded is True
    assert plane._dave_version == 0
    assert plane._dave_downgraded is True
    assert plane._protect_frame(b"opus") == b"opus"


@pytest.mark.asyncio
async def test_prepare_epoch_reuses_existing_session(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = _FakeDaveBackend()
    gateway = _make_gateway()
    gateway._dave = typing.cast(DaveBackend, fake)
    gateway._dave_version = 1
    gateway._external_sender = b"external"
    gateway._pending_transitions[7] = 1
    sent_binary: list[tuple[int, bytes]] = []

    async def fake_send_binary(_self: object, op: int, payload: bytes) -> None:
        sent_binary.append((int(op), payload))

    monkeypatch.setattr(VoiceGateway, "send_binary", fake_send_binary)
    await gateway._handle_json(gateway_module.VoiceOp.DAVE_PREPARE_EPOCH, {"epoch": 1, "protocol_version": 1})
    assert typing.cast(object, gateway.dave) is fake
    assert fake.reinitialised == [(1, 3, 2, None)]
    assert fake.external_senders == [b"external"]
    assert sent_binary == [(int(gateway_module.VoiceOp.DAVE_MLS_KEY_PACKAGE), b"key-package")]
    assert gateway._pending_transitions == {}


@pytest.mark.asyncio
async def test_recover_dave_guards_and_reuses_session(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = _FakeDaveBackend()
    gateway = _make_gateway()
    gateway._dave = typing.cast(DaveBackend, fake)
    gateway._dave_version = 1
    sent_json: list[object] = []
    sent_binary: list[tuple[int, bytes]] = []

    async def fake_send_json(_self: object, payload: object) -> None:
        sent_json.append(payload)

    async def fake_send_binary(_self: object, op: int, payload: bytes) -> None:
        sent_binary.append((int(op), payload))

    monkeypatch.setattr(VoiceGateway, "send_json", fake_send_json)
    monkeypatch.setattr(VoiceGateway, "send_binary", fake_send_binary)
    await gateway._recover_dave(10, RuntimeError("bad commit"))
    assert gateway._reinitializing is True
    assert sent_json == [
        {"op": int(gateway_module.VoiceOp.DAVE_MLS_INVALID_COMMIT_WELCOME), "d": {"transition_id": 10}}
    ]
    assert len(fake.reinitialised) == 1
    assert len(sent_binary) == 1

    await gateway._recover_dave(10, RuntimeError("still bad"))
    assert len(fake.reinitialised) == 1
    assert len(sent_json) == 1

    await gateway._handle_binary(gateway_module.VoiceOp.DAVE_MLS_WELCOME, b"\x00\x0bwelcome")
    assert gateway._reinitializing is False
    assert fake.welcomes == [(b"welcome", (3,))]
    assert fake.prepared == [(11, 1)]
    assert sent_json[-1] == {"op": int(gateway_module.VoiceOp.DAVE_TRANSITION_READY), "d": {"transition_id": 11}}
    assert gateway._pending_transitions == {11: 1}


@pytest.mark.asyncio
async def test_media_ignores_non_opus_rtp_packets() -> None:
    plane = media.VoiceMedia(ssrc=1)
    datagram = rtp.RTPPacket(sequence=1, timestamp=0, ssrc=55, payload=b"rtcp", payload_type=73).to_bytes()
    plane._udp = typing.cast(udp.VoiceUDP, _PacketStreamUDP([datagram]))
    plane._encryption = typing.cast(encryption.TransportEncryption, _PayloadEncryption())
    frames: list[tuple[int, bytes]] = []
    errors: list[BaseException] = []
    await plane._receive_loop(lambda uid, body: frames.append((uid, body)), errors.append)
    assert errors == []
    assert frames == []


@pytest.mark.asyncio
async def test_media_decrypts_when_ready_even_if_cannot_encrypt() -> None:
    fake = _FakeDaveBackend(ready=True, can_encrypt=False)
    plane = media.VoiceMedia(ssrc=1)
    plane.bind_dave(typing.cast(DaveBackend, fake), protocol_version=1, downgraded=False)
    plane.map_ssrc(55, 9)
    datagram = rtp.RTPPacket(sequence=1, timestamp=0, ssrc=55, payload=b"cipher").to_bytes()
    plane._udp = typing.cast(udp.VoiceUDP, _PacketStreamUDP([datagram]))
    plane._encryption = typing.cast(encryption.TransportEncryption, _PayloadEncryption())
    frames: list[tuple[int, bytes]] = []
    errors: list[BaseException] = []
    await plane._receive_loop(lambda uid, body: frames.append((uid, body)), errors.append)
    assert errors == []
    assert frames == [(9, b"dec:cipher")]


def test_media_decrypt_failure_recovery_is_guarded() -> None:
    plane = media.VoiceMedia(ssrc=1)
    recovered: list[bool] = []
    for _ in range(media._DECRYPT_FAILURE_TOLERANCE):
        plane._record_decrypt_failure(9, RuntimeError("boom"), lambda: recovered.append(True))
    assert recovered == []
    plane._record_decrypt_failure(9, RuntimeError("boom"), lambda: recovered.append(True))
    assert recovered == [True]
    for _ in range(media._DECRYPT_FAILURE_TOLERANCE + 1):
        plane._record_decrypt_failure(9, RuntimeError("boom"), lambda: recovered.append(True))
    assert recovered == [True]

    other = media.VoiceMedia(ssrc=1)
    for _ in range(media._DECRYPT_FAILURE_TOLERANCE + 1):
        other._record_decrypt_failure(
            9, RuntimeError("UnencryptedWhenPassthroughDisabled"), lambda: recovered.append(False)
        )
    assert recovered == [True]
