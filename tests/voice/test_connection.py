# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import pytest
from xuanqiao.voice import connection as connection_module


class _FakeGateway:
    can_resume = True
    ssrc = 1234

    def __init__(self, calls: list[str], *, fail: bool = False) -> None:
        self.calls = calls
        self.fail = fail

    async def resume_connection(self, *, timeout: float) -> None:
        self.calls.append("resume")
        if self.fail:
            msg = "resume rejected"
            raise RuntimeError(msg)


class _FakeMedia:
    pass


def _make_connection() -> connection_module.VoiceConnectionImpl:
    connection = connection_module.VoiceConnectionImpl()
    connection._guild_id = 1
    connection._media = _FakeMedia()
    connection._resume_allowed = True
    return connection


@pytest.mark.asyncio
async def test_reconnect_resumes_when_possible() -> None:
    connection = _make_connection()
    calls: list[str] = []
    connection._gateway = _FakeGateway(calls)
    await connection._reconnect()
    assert calls == ["resume"]
    assert connection._connected.is_set()


@pytest.mark.asyncio
async def test_reconnect_falls_back_to_identify(monkeypatch: pytest.MonkeyPatch) -> None:
    connection = _make_connection()
    calls: list[str] = []
    connection._gateway = _FakeGateway(calls, fail=True)

    async def fake_close_transport(self: object) -> None:
        calls.append("close")

    async def fake_connect(self: object) -> None:
        calls.append("connect")

    monkeypatch.setattr(connection_module.VoiceConnectionImpl, "_close_transport", fake_close_transport)
    monkeypatch.setattr(connection_module.VoiceConnectionImpl, "_connect", fake_connect)
    await connection._reconnect()
    assert calls == ["resume", "close", "connect"]
    assert connection._resume_allowed is False


@pytest.mark.asyncio
async def test_reconnect_skips_resume_after_a_new_session(monkeypatch: pytest.MonkeyPatch) -> None:
    connection = _make_connection()
    connection._resume_allowed = False
    calls: list[str] = []
    connection._gateway = _FakeGateway(calls)

    async def fake_close_transport(self: object) -> None:
        calls.append("close")

    async def fake_connect(self: object) -> None:
        calls.append("connect")

    monkeypatch.setattr(connection_module.VoiceConnectionImpl, "_close_transport", fake_close_transport)
    monkeypatch.setattr(connection_module.VoiceConnectionImpl, "_connect", fake_connect)
    await connection._reconnect()
    assert calls == ["close", "connect"]


@pytest.mark.asyncio
async def test_move_to_disables_resume_before_requesting_move() -> None:
    import types

    connection = _make_connection()
    connection._shard_id = 0
    calls: list[tuple[object, object]] = []
    seen: list[tuple[int, bool]] = []

    async def update_voice_state(self: object, *, guild: object, channel: object) -> None:
        seen.append((int(connection._channel_id), connection._resume_allowed))
        calls.append((guild, channel))

    shard = types.SimpleNamespace(update_voice_state=types.MethodType(update_voice_state, object()))
    connection._app = types.SimpleNamespace(shards={0: shard})  # type: ignore[assignment]
    await connection.move_to(99)
    assert calls == [(1, 99)]
    assert seen == [(99, False)]
    assert connection._channel_id == 99
    assert connection._resume_allowed is False
    assert connection._awaiting_voice_server is True


@pytest.mark.asyncio
async def test_move_to_restores_channel_when_request_fails() -> None:
    import types

    connection = _make_connection()
    connection._channel_id = 5
    connection._shard_id = 0

    async def update_voice_state(self: object, *, guild: object, channel: object) -> None:
        raise RuntimeError("gateway send failed")

    shard = types.SimpleNamespace(update_voice_state=types.MethodType(update_voice_state, object()))
    connection._app = types.SimpleNamespace(shards={0: shard})  # type: ignore[assignment]
    with pytest.raises(RuntimeError, match="gateway send failed"):
        await connection.move_to(99)
    assert connection._channel_id == 5
    assert connection._resume_allowed is True
    assert connection._awaiting_voice_server is False


@pytest.mark.asyncio
async def test_gateway_close_is_deferred_while_awaiting_voice_server_update(monkeypatch: pytest.MonkeyPatch) -> None:
    from xuanqiao.events import voice_events
    from xuanqiao.voice import errors

    connection = _make_connection()
    connection._awaiting_voice_server = True
    scheduled: list[bool] = []

    def fake_schedule(self: object) -> None:
        scheduled.append(True)

    monkeypatch.setattr(connection_module.VoiceConnectionImpl, "_schedule_reconnect", fake_schedule)
    await connection._on_gateway_closed(errors.VoiceGatewayClosedError(1006, "transport lost"))
    assert scheduled == []

    event = voice_events.VoiceServerUpdateEvent(
        app=None,  # type: ignore[arg-type]
        shard=None,  # type: ignore[arg-type]
        guild_id=1,
        token="new-token",
        raw_endpoint="new.example.discord.media:443",
    )
    await connection.notify(event)
    assert connection._awaiting_voice_server is False
    assert connection._token == "new-token"
    assert connection._endpoint == "wss://new.example.discord.media:443"
    assert scheduled == [True]


@pytest.mark.asyncio
async def test_speaking_ssrc_mapping_is_replayed_after_media_creation() -> None:
    connection = connection_module.VoiceConnectionImpl()
    await connection._on_gateway_speaking(42, 555, 1)
    assert connection._ssrc_to_user == {555: 42}

    mapped: list[tuple[int, int]] = []

    class _TrackingMedia:
        def map_ssrc(self, ssrc: int, user_id: int) -> None:
            mapped.append((ssrc, user_id))

        def unmap_user(self, user_id: int) -> None:
            mapped[:] = [(ssrc, user) for ssrc, user in mapped if user != user_id]

    media = _TrackingMedia()
    connection._apply_ssrc_mappings(media)
    connection._media = media  # type: ignore[assignment]
    assert mapped == [(555, 42)]

    await connection._on_gateway_speaking(43, 777, 1)
    assert mapped == [(555, 42), (777, 43)]
    await connection._on_clients_disconnect(42)
    assert connection._ssrc_to_user == {777: 43}
    assert mapped == [(777, 43)]


@pytest.mark.asyncio
async def test_expired_session_falls_back_to_identify(monkeypatch: pytest.MonkeyPatch) -> None:
    from xuanqiao.voice import errors

    connection = _make_connection()
    calls: list[str] = []

    def fake_schedule(self: object) -> None:
        calls.append("reconnect")

    monkeypatch.setattr(connection_module.VoiceConnectionImpl, "_schedule_reconnect", fake_schedule)
    await connection._on_gateway_closed(errors.VoiceGatewayClosedError(4006, "session no longer valid"))
    assert calls == ["reconnect"]
    assert connection._resume_allowed is False
