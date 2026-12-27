# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Channel, pins, invite, webhook and thread gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "ChannelEvent",
    "DMChannelEvent",
    "DMPinsUpdateEvent",
    "GuildChannelCreateEvent",
    "GuildChannelDeleteEvent",
    "GuildChannelEvent",
    "GuildChannelUpdateEvent",
    "GuildPinsUpdateEvent",
    "GuildThreadAccessEvent",
    "GuildThreadCreateEvent",
    "GuildThreadDeleteEvent",
    "GuildThreadEvent",
    "GuildThreadUpdateEvent",
    "InviteCreateEvent",
    "InviteDeleteEvent",
    "InviteEvent",
    "PinsUpdateEvent",
    "ThreadListSyncEvent",
    "ThreadMemberUpdateEvent",
    "ThreadMembersUpdateEvent",
    "WebhookUpdateEvent",
)

import abc
import typing

import attrs
import typing_extensions

from xuanqiao import channels
from xuanqiao import intents
from xuanqiao import iterators
from xuanqiao import traits
from xuanqiao.events import base_events
from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao import guilds
    from xuanqiao import invites
    from xuanqiao import messages
    from xuanqiao import presences
    from xuanqiao import snowflakes
    from xuanqiao import webhooks
    from xuanqiao.api import shard as gateway_shard


@base_events.requires_intents(intents.Intents.GUILDS, intents.Intents.DM_MESSAGES)
class ChannelEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for channel events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def channel_id(self) -> snowflakes.Snowflake:
        """Affected channel ID."""

    @abc.abstractmethod
    async def fetch_channel(self) -> channels.PartialChannel:
        """Fetch the affected channel."""


@base_events.requires_intents(intents.Intents.GUILDS)
class GuildChannelEvent(ChannelEvent, abc.ABC):
    """Base class for guild channel events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild containing the channel."""

    def get_guild(self) -> guilds.GatewayGuild | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_available_guild(self.guild_id) or self.app.cache.get_unavailable_guild(self.guild_id)

    async def fetch_guild(self) -> guilds.RESTGuild:
        return await self.app.rest.fetch_guild(self.guild_id)

    def get_channel(self) -> channels.PermissibleGuildChannel | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_guild_channel(self.channel_id)

    @typing_extensions.override
    async def fetch_channel(self) -> channels.GuildChannel:
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels.GuildChannel)
        return channel


class DMChannelEvent(ChannelEvent, abc.ABC):
    """Base class for direct-message channel events."""

    __slots__: typing.Sequence[str] = ()

    @typing_extensions.override
    async def fetch_channel(self) -> channels.PrivateChannel:
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels.PrivateChannel)
        return channel


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildChannelCreateEvent(GuildChannelEvent):
    """A guild channel was created."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel: channels.PermissibleGuildChannel = attrs.field(repr=True)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.channel.app

    @property
    @typing_extensions.override
    def channel_id(self) -> snowflakes.Snowflake:
        return self.channel.id

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.channel.guild_id


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildChannelUpdateEvent(GuildChannelEvent):
    """A guild channel was updated."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    old_channel: channels.PermissibleGuildChannel | None = attrs.field(repr=True)
    channel: channels.PermissibleGuildChannel = attrs.field(repr=True)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.channel.app

    @property
    @typing_extensions.override
    def channel_id(self) -> snowflakes.Snowflake:
        return self.channel.id

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.channel.guild_id


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildChannelDeleteEvent(GuildChannelEvent):
    """A guild channel was deleted."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel: channels.PermissibleGuildChannel = attrs.field(repr=True)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.channel.app

    @property
    @typing_extensions.override
    def channel_id(self) -> snowflakes.Snowflake:
        return self.channel.id

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.channel.guild_id

    if typing.TYPE_CHECKING:

        @typing_extensions.override
        async def fetch_channel(self) -> typing.NoReturn: ...


@base_events.requires_intents(intents.Intents.DM_MESSAGES, intents.Intents.GUILDS)
class PinsUpdateEvent(ChannelEvent, abc.ABC):
    """Base class for pins update events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def last_pin_timestamp(self) -> datetime.datetime | None:
        """Timestamp of the latest pinned message."""

    @abc.abstractmethod
    @typing_extensions.override
    async def fetch_channel(self) -> channels.TextableChannel:
        pass

    def fetch_pins(self) -> iterators.LazyIterator[messages.PinnedMessage]:
        """Return a lazy iterator over pinned messages."""
        return self.app.rest.fetch_pins(self.channel_id)


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildPinsUpdateEvent(PinsUpdateEvent, GuildChannelEvent):
    """Pins were updated in a guild channel."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    last_pin_timestamp: datetime.datetime | None = attrs.field(repr=True)

    @typing_extensions.override
    def get_channel(self) -> channels.PermissibleGuildChannel | None:
        channel = super().get_channel()
        assert channel is None or isinstance(channel, channels.PermissibleGuildChannel)
        return channel

    @typing_extensions.override
    async def fetch_channel(self) -> channels.TextableGuildChannel:
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels.TextableGuildChannel)
        return channel


@base_events.requires_intents(intents.Intents.DM_MESSAGES)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class DMPinsUpdateEvent(PinsUpdateEvent, DMChannelEvent):
    """Pins were updated in a direct message."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel_id: snowflakes.Snowflake = attrs.field()
    last_pin_timestamp: datetime.datetime | None = attrs.field(repr=True)

    @typing_extensions.override
    async def fetch_channel(self) -> channels.DMChannel:
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels.DMChannel)
        return channel


@base_events.requires_intents(intents.Intents.GUILD_INVITES)
class InviteEvent(GuildChannelEvent, abc.ABC):
    """Base class for invite events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def code(self) -> str:
        """Invite code."""

    async def fetch_invite(self) -> invites.Invite:
        """Fetch the invite."""
        return await self.app.rest.fetch_invite(self.code)


@base_events.requires_intents(intents.Intents.GUILD_INVITES)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class InviteCreateEvent(InviteEvent):
    """An invite was created."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    invite: invites.InviteWithMetadata = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.invite.app

    @property
    @typing_extensions.override
    def channel_id(self) -> snowflakes.Snowflake:
        assert self.invite.channel_id is not None
        return self.invite.channel_id

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        assert self.invite.guild_id is not None
        return self.invite.guild_id

    @property
    @typing_extensions.override
    def code(self) -> str:
        return self.invite.code


@base_events.requires_intents(intents.Intents.GUILD_INVITES)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class InviteDeleteEvent(InviteEvent):
    """An invite was deleted."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    code: str = attrs.field()
    old_invite: invites.InviteWithMetadata | None = attrs.field()

    if typing.TYPE_CHECKING:

        @typing_extensions.override
        async def fetch_invite(self) -> typing.NoReturn: ...


@base_events.requires_intents(intents.Intents.GUILD_WEBHOOKS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class WebhookUpdateEvent(GuildChannelEvent):
    """Webhooks were updated in a channel."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()

    async def fetch_channel_webhooks(self) -> typing.Sequence[webhooks.PartialWebhook]:
        return await self.app.rest.fetch_channel_webhooks(self.channel_id)

    async def fetch_guild_webhooks(self) -> typing.Sequence[webhooks.PartialWebhook]:
        return await self.app.rest.fetch_guild_webhooks(self.guild_id)


@base_events.requires_intents(intents.Intents.GUILDS, intents.Intents.GUILDS | intents.Intents.GUILD_MEMBERS)
class GuildThreadEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for thread events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild containing the thread."""

    @property
    @abc.abstractmethod
    def thread_id(self) -> snowflakes.Snowflake:
        """Thread ID."""

    async def fetch_channel(self) -> channels.GuildThreadChannel:
        channel = await self.app.rest.fetch_channel(self.thread_id)
        assert isinstance(channel, channels.GuildThreadChannel)
        return channel


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildThreadAccessEvent(GuildThreadEvent):
    """The bot gained access to a thread."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    thread: channels.GuildThreadChannel = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.thread.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.thread.guild_id

    @property
    @typing_extensions.override
    def thread_id(self) -> snowflakes.Snowflake:
        return self.thread.id


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildThreadCreateEvent(GuildThreadEvent):
    """A guild thread was created."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    thread: channels.GuildThreadChannel = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.thread.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.thread.guild_id

    @property
    @typing_extensions.override
    def thread_id(self) -> snowflakes.Snowflake:
        return self.thread.id


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildThreadUpdateEvent(GuildThreadEvent):
    """A guild thread was updated."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    old_thread: channels.GuildThreadChannel | None = attrs.field(repr=True)
    thread: channels.GuildThreadChannel = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.thread.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.thread.guild_id

    @property
    @typing_extensions.override
    def thread_id(self) -> snowflakes.Snowflake:
        return self.thread.id


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildThreadDeleteEvent(GuildThreadEvent):
    """A guild thread was deleted."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    thread_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    parent_id: snowflakes.Snowflake = attrs.field()
    type: channels.ChannelType = attrs.field()


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ThreadMembersUpdateEvent(GuildThreadEvent):
    """Thread members were added or removed."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    thread_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    approximate_member_count: int = attrs.field(eq=False, hash=False, repr=True)
    added_members: typing.Mapping[snowflakes.Snowflake, channels.ThreadMember] = attrs.field()
    removed_member_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field()
    guild_members: typing.Mapping[snowflakes.Snowflake, guilds.Member] = attrs.field()
    guild_presences: typing.Mapping[snowflakes.Snowflake, presences.MemberPresence] = attrs.field()


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ThreadMemberUpdateEvent(GuildThreadEvent):
    """The current user's thread member object was updated."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    member: channels.ThreadMember = attrs.field()

    @property
    @typing_extensions.override
    def thread_id(self) -> snowflakes.Snowflake:
        return self.member.thread_id


@base_events.requires_intents(intents.Intents.GUILDS)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ThreadListSyncEvent(shard_events.ShardEvent):
    """Threads were synced after access to channels was gained."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    channel_ids: typing.Sequence[snowflakes.Snowflake] | None = attrs.field()
    threads: typing.Mapping[snowflakes.Snowflake, channels.GuildThreadChannel] = attrs.field()
