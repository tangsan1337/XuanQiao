# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Voice state and voice channel gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "VoiceChannelEffectAnimationType",
    "VoiceChannelEffectSendEvent",
    "VoiceChannelStartTimeUpdateEvent",
    "VoiceChannelStatusUpdateEvent",
    "VoiceEvent",
    "VoiceServerUpdateEvent",
    "VoiceStateUpdateEvent",
)

import abc
import enum
import typing

import attrs
import typing_extensions

from xuanqiao import intents
from xuanqiao.events import base_events
from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import emojis_
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import voices


@typing.final
class VoiceChannelEffectAnimationType(enum.IntEnum):
    """Animation type of voice channel effect."""

    PREMIUM = 0
    BASIC = 1

    @classmethod
    def _missing_(cls, value: object) -> typing.Self:
        if isinstance(value, int):
            pseudo = int.__new__(cls, value)
            pseudo._name_ = typing.cast("str", None)
            pseudo._value_ = value
            return pseudo
        msg = f"{value!r} is not a valid {cls.__name__}"
        raise ValueError(msg)

    def __str__(self) -> str:
        name = typing.cast("str | None", self._name_)
        return name if name is not None else str(self._value_)

    def __repr__(self) -> str:
        name = typing.cast("str | None", self._name_)
        if name is None:
            return repr(self._value_)
        return f"<{type(self).__name__}.{name}: {self._value_!r}>"


class VoiceEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for voice-related events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild associated with the voice event."""


@base_events.requires_intents(intents.Intents.GUILD_VOICE_STATES)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class VoiceStateUpdateEvent(VoiceEvent):
    """A guild voice state was updated."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    old_state: voices.VoiceState | None = attrs.field(repr=True)
    state: voices.VoiceState = attrs.field(repr=True)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.state.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.state.guild_id

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class VoiceServerUpdateEvent(VoiceEvent):
    """Voice server connection details changed."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _guild_id: snowflakes.Snowflake = attrs.field(alias="guild_id", repr=True)
    token: str = attrs.field(repr=False)
    raw_endpoint: str | None = attrs.field(repr=True)

    @property
    def endpoint(self) -> str | None:
        """Full WebSocket endpoint URL, if provided."""
        if self.raw_endpoint is None:
            return None
        return f"wss://{self.raw_endpoint}"

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        return self._guild_id

    @guild_id.setter
    def guild_id(self, value: snowflakes.Snowflake) -> None:
        self._guild_id = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class VoiceChannelStartTimeUpdateEvent(VoiceEvent):
    """Voice channel start time changed."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _guild_id: snowflakes.Snowflake = attrs.field(alias="guild_id", repr=True)
    channel_id: snowflakes.Snowflake = attrs.field(repr=True)
    voice_start_time: datetime.datetime | None = attrs.field(repr=True)

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        return self._guild_id

    @guild_id.setter
    def guild_id(self, value: snowflakes.Snowflake) -> None:
        self._guild_id = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class VoiceChannelStatusUpdateEvent(VoiceEvent):
    """Voice channel status changed."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _guild_id: snowflakes.Snowflake = attrs.field(alias="guild_id", repr=True)
    channel_id: snowflakes.Snowflake = attrs.field(repr=True)
    status: str | None = attrs.field(repr=True)

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        return self._guild_id

    @guild_id.setter
    def guild_id(self, value: snowflakes.Snowflake) -> None:
        self._guild_id = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@base_events.requires_intents(intents.Intents.GUILD_VOICE_STATES)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class VoiceChannelEffectSendEvent(VoiceEvent):
    """A voice channel effect was sent."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _guild_id: snowflakes.Snowflake = attrs.field(alias="guild_id", repr=True)
    channel_id: snowflakes.Snowflake = attrs.field(repr=True)
    user_id: snowflakes.Snowflake = attrs.field(repr=True)
    emoji: emojis_.Emoji | None = attrs.field(repr=True)
    animation_type: VoiceChannelEffectAnimationType | int | None = attrs.field(repr=True)
    animation_id: int = attrs.field(repr=True)
    sound_id: snowflakes.Snowflake | None = attrs.field(repr=True)
    sound_volume: float | None = attrs.field(repr=True)

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        return self._guild_id

    @guild_id.setter
    def guild_id(self, value: snowflakes.Snowflake) -> None:
        self._guild_id = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value
