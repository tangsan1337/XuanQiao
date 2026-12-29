# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Gateway shard lifecycle, rate limit and payload events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "ChannelInfo",
    "ChannelInfoEvent",
    "MemberChunkEvent",
    "RequestGuildMembersRateLimitedEvent",
    "ShardConnectedEvent",
    "ShardDisconnectedEvent",
    "ShardEvent",
    "ShardPayloadEvent",
    "ShardRateLimitedEvent",
    "ShardReadyEvent",
    "ShardResumedEvent",
    "ShardStateEvent",
)

import abc
import typing

import attrs
import typing_extensions

from xuanqiao.events import base_events
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import collections

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import applications
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import presences_
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users

    _SliceType = slice[int | None, int | None, int | None]
else:
    _SliceType = slice


class ShardEvent(base_events.Event, abc.ABC):
    """Base event tied to one gateway shard."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def shard(self) -> gateway_shard.GatewayShard:
        """Shard associated with this event."""


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ShardPayloadEvent(ShardEvent):
    """Raw gateway payload received by a shard."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    name: str = attrs.field()
    payload: typing.Mapping[str, object] = attrs.field()

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


class ShardStateEvent(ShardEvent, abc.ABC):
    """Base event for shard connection state changes."""

    __slots__: typing.Sequence[str] = ()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ShardConnectedEvent(ShardStateEvent):
    """Shard established a gateway connection."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ShardDisconnectedEvent(ShardStateEvent):
    """Shard disconnected from the gateway."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ShardReadyEvent(ShardStateEvent):
    """Shard finished the gateway READY handshake."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    actual_gateway_version: int = attrs.field(repr=True)
    resume_gateway_url: str = attrs.field(repr=False)
    session_id: str = attrs.field(repr=True)
    my_user: users.OwnUser = attrs.field(repr=True)
    unavailable_guilds: typing.Sequence[snowflakes.Snowflake] = attrs.field(repr=False)
    application_id: snowflakes.Snowflake = attrs.field(repr=True)
    application_flags: applications.ApplicationFlags = attrs.field(repr=True)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.my_user.app

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ShardResumedEvent(ShardStateEvent):
    """Shard resumed an existing gateway session."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ShardRateLimitedEvent(ShardEvent):
    """Shard was rate-limited while sending a gateway payload."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    opcode: int = attrs.field(repr=True)
    retry_after: float = attrs.field(repr=True)
    meta: typing.Mapping[str, object] = attrs.field(repr=True)

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class RequestGuildMembersRateLimitedEvent(ShardRateLimitedEvent):
    """Guild member request was rate-limited."""

    guild_id: snowflakes.Snowflake = attrs.field(repr=True)
    nonce: str | None = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MemberChunkEvent(ShardEvent, typing.Sequence["guilds.Member"]):
    """Chunk of members received in response to a member request."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field(repr=True)
    members: typing.Mapping[snowflakes.Snowflake, guilds.Member] = attrs.field(repr=False)
    chunk_index: int = attrs.field(repr=True)
    chunk_count: int = attrs.field(repr=True)
    not_found: typing.Sequence[snowflakes.Snowflake] = attrs.field(repr=True)
    presences: typing.Mapping[snowflakes.Snowflake, presences_.MemberPresence] = attrs.field(repr=False)
    nonce: str | None = attrs.field(repr=True)

    @typing.overload
    def __getitem__(self, index_or_slice: int, /) -> guilds.Member: ...

    @typing.overload
    def __getitem__(self, index_or_slice: _SliceType, /) -> typing.Sequence[guilds.Member]: ...

    @typing_extensions.override
    def __getitem__(self, index_or_slice: int | _SliceType, /) -> guilds.Member | typing.Sequence[guilds.Member]:
        return collections.get_index_or_slice(self.members, index_or_slice)

    @typing_extensions.override
    def __iter__(self) -> typing.Iterator[guilds.Member]:
        return iter(self.members.values())

    @typing_extensions.override
    def __len__(self) -> int:
        return len(self.members)

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ChannelInfo:
    """Gateway channel summary used by channel info events."""

    channel_id: snowflakes.Snowflake = attrs.field(repr=True)
    status: str | None = attrs.field(repr=True)
    voice_start_time: datetime.datetime | None = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ChannelInfoEvent(ShardEvent):
    """Bulk channel info summary event."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field(repr=True)
    channels: typing.Mapping[snowflakes.Snowflake, ChannelInfo] = attrs.field(repr=False)

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value
