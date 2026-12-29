# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
# ruff: noqa: ASYNC109

"""Voice component and voice connection protocols."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("VoiceComponent", "VoiceConnection")
import abc
import typing

if typing.TYPE_CHECKING:
    from typing import Self

    from xuanqiao._typing_facade import AudioCallbackT
    from xuanqiao._typing_facade import AudioSink
    from xuanqiao._typing_facade import AudioSource
    from xuanqiao._typing_facade import DaveBackend
    from xuanqiao._typing_facade import DaveConfig
    from xuanqiao._typing_facade import channels
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import voice_events

    _VoiceConnectionT = typing.TypeVar("_VoiceConnectionT", bound="VoiceConnection")


class VoiceComponent(abc.ABC):
    """VoiceComponent protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def is_alive(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def connections(self) -> typing.Mapping[snowflakes.Snowflake, VoiceConnection]:
        pass

    @abc.abstractmethod
    async def close(self) -> None:
        pass

    @abc.abstractmethod
    async def disconnect(self, guild: snowflakes.SnowflakeishOr[guilds.PartialGuild]) -> None:
        pass

    @abc.abstractmethod
    async def disconnect_all(self) -> None:
        pass

    @abc.abstractmethod
    async def connect_to(
        self,
        guild: snowflakes.SnowflakeishOr[guilds.Guild],
        channel: snowflakes.SnowflakeishOr[channels.GuildVoiceChannel],
        voice_connection_type: type[_VoiceConnectionT],
        *,
        deaf: bool = False,
        mute: bool = False,
        timeout: float | None = 5,
        **kwargs: object,
    ) -> _VoiceConnectionT:
        pass

    @abc.abstractmethod
    async def connect(
        self,
        guild: snowflakes.SnowflakeishOr[guilds.PartialGuild],
        channel: snowflakes.SnowflakeishOr[channels.GuildVoiceChannel],
        *,
        deaf: bool = False,
        mute: bool = False,
        timeout: float | None = 5,
        dave_config: DaveConfig | None = None,
        enable_dave: bool = True,
    ) -> VoiceConnection:
        pass


class VoiceConnection(abc.ABC):
    """VoiceConnection protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @classmethod
    @abc.abstractmethod
    async def initialize(
        cls,
        channel_id: snowflakes.Snowflake,
        endpoint: str,
        guild_id: snowflakes.Snowflake,
        on_close: typing.Callable[[Self], typing.Awaitable[None]],
        owner: VoiceComponent,
        session_id: str,
        shard_id: int,
        token: str,
        user_id: snowflakes.Snowflake,
        **kwargs: object,
    ) -> Self:
        pass

    @property
    @abc.abstractmethod
    def channel_id(self) -> snowflakes.Snowflake:
        pass

    @property
    @abc.abstractmethod
    def guild_id(self) -> snowflakes.Snowflake:
        pass

    @property
    @abc.abstractmethod
    def is_alive(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def shard_id(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def owner(self) -> VoiceComponent:
        pass

    @abc.abstractmethod
    async def disconnect(self) -> None:
        pass

    @abc.abstractmethod
    async def join(self) -> None:
        pass

    @abc.abstractmethod
    async def notify(self, event: voice_events.VoiceEvent) -> None:
        pass

    @abc.abstractmethod
    async def move_to(
        self, channel: snowflakes.SnowflakeishOr[channels.GuildVoiceChannel], *, timeout: float | None = None
    ) -> None:
        pass

    @abc.abstractmethod
    async def play(self, source: AudioSource, *, volume: float | None = None, loop: bool = False) -> None:
        pass

    @abc.abstractmethod
    async def wait_for_audio(self) -> None:
        pass

    @abc.abstractmethod
    async def pause(self) -> None:
        pass

    @abc.abstractmethod
    async def resume(self) -> None:
        pass

    @abc.abstractmethod
    async def stop(self) -> None:
        pass

    @property
    @abc.abstractmethod
    def volume(self) -> float:
        pass

    @volume.setter
    @abc.abstractmethod
    def volume(self, value: float) -> None: ...

    @property
    @abc.abstractmethod
    def is_playing(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def is_paused(self) -> bool:
        pass

    @abc.abstractmethod
    def add_audio_sink(self, sink: AudioSink | AudioCallbackT) -> None:
        pass

    @abc.abstractmethod
    def remove_audio_sink(self, sink: AudioSink | AudioCallbackT) -> None:
        pass

    @property
    @abc.abstractmethod
    def ssrc(self) -> int | None:
        pass

    @property
    @abc.abstractmethod
    def mode(self) -> str | None:
        pass

    @property
    @abc.abstractmethod
    def dave_protocol_version(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def privacy_code(self) -> str | None:
        pass

    @property
    @abc.abstractmethod
    def latency(self) -> float | None:
        pass

    @property
    @abc.abstractmethod
    def udp_latency(self) -> float | None:
        pass

    @property
    @abc.abstractmethod
    def dave_session(self) -> DaveBackend | None:
        pass

    @property
    @abc.abstractmethod
    def participants(self) -> typing.Mapping[int, int]:
        pass
