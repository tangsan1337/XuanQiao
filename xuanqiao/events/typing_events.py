# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Typing indicator gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("DMTypingEvent", "GuildTypingEvent", "TypingEvent")

import abc
import typing

import attrs
import typing_extensions

from xuanqiao import channels
from xuanqiao import intents
from xuanqiao import traits
from xuanqiao.events import base_events
from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao import guilds
    from xuanqiao import snowflakes
    from xuanqiao import users
    from xuanqiao.api import shard as gateway_shard
    from xuanqiao.api import special_endpoints


@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_TYPING, intents.Intents.DM_MESSAGE_TYPING)
class TypingEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for typing indicator events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def channel_id(self) -> snowflakes.Snowflake:
        """Channel where typing occurred."""

    @property
    @abc.abstractmethod
    def user_id(self) -> snowflakes.Snowflake:
        """User who started typing."""

    @property
    @abc.abstractmethod
    def timestamp(self) -> datetime.datetime:
        """When typing started."""

    async def fetch_channel(self) -> channels.TextableChannel:
        """Fetch the channel where typing occurred."""
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels.TextableChannel)
        return channel

    def get_user(self) -> users.User | None:
        """Return the typing user from cache, if available."""
        if isinstance(self.app, traits.CacheAware):
            return self.app.cache.get_user(self.user_id)
        return None

    async def fetch_user(self) -> users.User:
        """Fetch the typing user."""
        return await self.app.rest.fetch_user(self.user_id)

    def trigger_typing(self) -> special_endpoints.TypingIndicator:
        """Start typing in the event's channel."""
        return self.app.rest.trigger_typing(self.channel_id)


@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_TYPING)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildTypingEvent(TypingEvent):
    """A guild member started typing."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel_id: snowflakes.Snowflake = attrs.field()
    timestamp: datetime.datetime = attrs.field(repr=False)
    guild_id: snowflakes.Snowflake = attrs.field()
    member: guilds.Member = attrs.field(repr=False)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.member.app

    @property
    @typing_extensions.override
    def user_id(self) -> snowflakes.Snowflake:
        return self.member.id

    @typing_extensions.override
    async def fetch_channel(self) -> channels.TextableGuildChannel:
        channel = await super().fetch_channel()
        assert isinstance(channel, channels.TextableGuildChannel), (
            f"expected TextableGuildChannel from API, got {channel}"
        )
        return channel

    async def fetch_guild(self) -> guilds.Guild:
        """Fetch the guild where typing occurred."""
        return await self.app.rest.fetch_guild(self.guild_id)

    async def fetch_guild_preview(self) -> guilds.GuildPreview:
        """Fetch the guild preview for the guild where typing occurred."""
        return await self.app.rest.fetch_guild_preview(self.guild_id)

    async def fetch_member(self) -> guilds.Member:
        """Fetch the typing member."""
        return await self.app.rest.fetch_member(self.guild_id, self.user_id)

    def get_channel(self) -> channels.TextableGuildChannel | None:
        """Return the channel from cache, if available."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        channel = self.app.cache.get_guild_channel(self.channel_id)
        assert channel is None or isinstance(channel, channels.TextableGuildChannel), (
            f"expected TextableGuildChannel from cache, got {channel}"
        )
        return channel

    def get_guild(self) -> guilds.GatewayGuild | None:
        """Return the guild from cache, available or unavailable."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_available_guild(self.guild_id) or self.app.cache.get_unavailable_guild(self.guild_id)


@base_events.requires_intents(intents.Intents.DM_MESSAGES)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class DMTypingEvent(TypingEvent):
    """A user started typing in a DM."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel_id: snowflakes.Snowflake = attrs.field()
    user_id: snowflakes.Snowflake = attrs.field(repr=True)
    timestamp: datetime.datetime = attrs.field(repr=False)

    @typing_extensions.override
    async def fetch_channel(self) -> channels.DMChannel:
        channel = await super().fetch_channel()
        assert isinstance(channel, channels.DMChannel), f"expected DMChannel from API, got {channel}"
        return channel
