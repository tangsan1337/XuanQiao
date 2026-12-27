# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Guild member gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("MemberCreateEvent", "MemberDeleteEvent", "MemberEvent", "MemberUpdateEvent")

import abc
import typing

import attrs
import typing_extensions

from xuanqiao import intents
from xuanqiao import traits
from xuanqiao.events import base_events
from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao import guilds
    from xuanqiao import snowflakes
    from xuanqiao import users
    from xuanqiao.api import shard as gateway_shard


@base_events.requires_intents(intents.Intents.GUILD_MEMBERS)
class MemberEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for guild member events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.user.app

    @property
    @abc.abstractmethod
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild in which the member event occurred."""

    @property
    @abc.abstractmethod
    def user(self) -> users.User:
        """User affected by the event."""

    @property
    def user_id(self) -> snowflakes.Snowflake:
        """ID of the affected user."""
        return self.user.id

    def get_guild(self) -> guilds.GatewayGuild | None:
        """Return the guild from cache, available or unavailable."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_available_guild(self.guild_id) or self.app.cache.get_unavailable_guild(self.guild_id)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MEMBERS)
class MemberCreateEvent(MemberEvent):
    """A member joined a guild."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    member: guilds.Member = attrs.field()

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.member.guild_id

    @property
    @typing_extensions.override
    def user(self) -> users.User:
        return self.member.user


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MEMBERS)
class MemberUpdateEvent(MemberEvent):
    """A guild member was updated."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    old_member: guilds.Member | None = attrs.field()
    member: guilds.Member = attrs.field()

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.member.guild_id

    @property
    @typing_extensions.override
    def user(self) -> users.User:
        return self.member.user


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MEMBERS)
class MemberDeleteEvent(MemberEvent):
    """A member left or was removed from a guild."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    user: users.User = attrs.field()
    old_member: guilds.Member | None = attrs.field()
