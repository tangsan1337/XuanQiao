# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Gateway shard protocol and payload format enums."""

# mypy: disable-error-code="override"

from __future__ import annotations

__all__: typing.Sequence[str] = ("ChannelInfoField", "GatewayCompression", "GatewayDataFormat", "GatewayShard")

import abc
import enum
import typing

from xuanqiao import undefined

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import capabilities_
    from xuanqiao._typing_facade import channels
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import intents_
    from xuanqiao._typing_facade import presences
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import users_


class _StrEnumMeta(enum.EnumMeta):
    """Pass unknown string values through unchanged."""

    @typing.overload
    def __call__(cls, value: object, names: None = None) -> _StrEnum: ...

    @typing.overload
    def __call__(
        cls,
        value: str,
        names: object,
        *,
        module: str | None = None,
        qualname: str | None = None,
        type: type | None = None,
        start: int = 1,
        boundary: enum.FlagBoundary | None = None,
    ) -> type[enum.Enum]: ...

    def __call__(
        cls, value: object = None, names: object = None, *args: object, **kwargs: object
    ) -> _StrEnum | type[enum.Enum]:
        try:
            if names is None:
                result = super().__call__(value, *args, **kwargs)  # type: ignore[call-overload]
            else:
                result = super().__call__(value, names, *args, **kwargs)  # type: ignore[call-overload]
        except ValueError:
            if names is not None or args or kwargs:
                raise
            return typing.cast("_StrEnum", value)
        return typing.cast("_StrEnum | type[enum.Enum]", result)


class _StrEnum(str, enum.Enum, metaclass=_StrEnumMeta):  # noqa: UP042
    """String enum whose unknown values remain raw strings."""

    def __str__(self) -> str:
        return str(self.value)

    def __format__(self, format_spec: str) -> str:
        return str.__format__(str(self), format_spec)


@typing.final
class GatewayDataFormat(_StrEnum):
    """Encoding format used for gateway transport."""

    JSON = "json"
    ETF = "etf"


@typing.final
class ChannelInfoField(_StrEnum):
    """Channel info field selectable in channel-info requests."""

    STATUS = "status"
    VOICE_START_TIME = "voice_start_time"


@typing.final
class GatewayCompression(_StrEnum):
    """Gateway transport compression mode."""

    TRANSPORT_ZLIB_STREAM = "transport_zlib_stream"
    TRANSPORT_ZSTD_STREAM = "transport_zstd_stream"
    PAYLOAD_ZLIB_STREAM = "payload_zlib_stream"


class GatewayShard(abc.ABC):
    """Abstract interface for one gateway connection shard."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def capabilities(self) -> capabilities_.GatewayCapabilities:
        """Gateway capability bitfield."""

    @property
    @abc.abstractmethod
    def heartbeat_latency(self) -> float:
        """Current heartbeat latency in seconds."""

    @property
    @abc.abstractmethod
    def id(self) -> int:
        """Zero-based shard ID."""

    @property
    @abc.abstractmethod
    def intents(self) -> intents_.Intents:
        """Intents configured for this shard."""

    @property
    @abc.abstractmethod
    def is_alive(self) -> bool:
        """Whether the shard is running."""

    @property
    @abc.abstractmethod
    def is_connected(self) -> bool:
        """Whether the shard has an active gateway connection."""

    @property
    @abc.abstractmethod
    def shard_count(self) -> int:
        """Total shard count."""

    @abc.abstractmethod
    def get_user_id(self) -> snowflakes.Snowflake:
        """Return the bot user ID for this shard."""

    @abc.abstractmethod
    async def close(self) -> None:
        """Close the shard connection."""

    @abc.abstractmethod
    async def join(self) -> None:
        """Wait for the shard to finish closing."""

    @abc.abstractmethod
    async def start(self) -> None:
        """Start the shard connection."""

    @abc.abstractmethod
    async def update_presence(
        self,
        *,
        idle_since: undefined.UndefinedNoneOr[datetime.datetime] = undefined.UNDEFINED,
        afk: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        activity: undefined.UndefinedNoneOr[presences.Activity] = undefined.UNDEFINED,
        status: undefined.UndefinedOr[presences.Status] = undefined.UNDEFINED,
    ) -> None:
        """Update this shard's presence."""

    @abc.abstractmethod
    async def update_voice_state(
        self,
        guild: snowflakes.SnowflakeishOr[guilds.PartialGuild],
        channel: snowflakes.SnowflakeishOr[channels.GuildVoiceChannel] | None,
        *,
        self_mute: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        self_deaf: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
    ) -> None:
        """Update the bot's voice state in a guild."""

    @abc.abstractmethod
    async def request_guild_members(
        self,
        guild: snowflakes.SnowflakeishOr[guilds.PartialGuild],
        *,
        include_presences: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        query: str = "",
        limit: int = 0,
        users: undefined.UndefinedOr[snowflakes.SnowflakeishSequence[users_.User]] = undefined.UNDEFINED,
        nonce: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> None:
        """Request guild members from the gateway."""

    @abc.abstractmethod
    async def request_channel_info(
        self, guild: snowflakes.SnowflakeishOr[guilds.PartialGuild], *, fields: typing.Sequence[ChannelInfoField]
    ) -> None:
        """Request bulk channel info."""

    @abc.abstractmethod
    async def request_soundboard_sounds(self, guilds: snowflakes.SnowflakeishSequence[guilds.PartialGuild]) -> None:
        """Request default soundboard sounds."""
