# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Message create, update and delete gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "DMMessageCreateEvent",
    "DMMessageDeleteEvent",
    "DMMessageUpdateEvent",
    "GuildBulkMessageDeleteEvent",
    "GuildMessageCreateEvent",
    "GuildMessageDeleteEvent",
    "GuildMessageUpdateEvent",
    "MessageCreateEvent",
    "MessageDeleteEvent",
    "MessageEvent",
    "MessageUpdateEvent",
)

import abc
import typing

import attrs
import typing_extensions

from xuanqiao import channels
from xuanqiao import intents
from xuanqiao import snowflakes
from xuanqiao import traits
from xuanqiao import undefined
from xuanqiao.events import base_events
from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import embeds_
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import messages
    from xuanqiao._typing_facade import shard_
    from xuanqiao._typing_facade import users


@base_events.requires_intents(intents.Intents.DM_MESSAGES, intents.Intents.GUILD_MESSAGES)
class MessageEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for message events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def channel_id(self) -> snowflakes.Snowflake:
        """Channel containing the message."""

    @property
    @abc.abstractmethod
    def message_id(self) -> snowflakes.Snowflake:
        """Affected message ID."""


@base_events.requires_intents(intents.Intents.DM_MESSAGES, intents.Intents.GUILD_MESSAGES)
class MessageCreateEvent(MessageEvent, abc.ABC):
    """Base class for message creation events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.message.app

    @property
    def author(self) -> users.User:
        """Message author."""
        return self.message.author

    @property
    def author_id(self) -> snowflakes.Snowflake:
        """Author user ID."""
        return self.author.id

    @property
    @typing_extensions.override
    def channel_id(self) -> snowflakes.Snowflake:
        return self.message.channel_id

    @property
    def content(self) -> str | None:
        """Message text content."""
        return self.message.content

    @property
    def embeds(self) -> typing.Sequence[embeds_.Embed]:
        """Message embeds."""
        return self.message.embeds

    @property
    def is_bot(self) -> bool:
        """Whether the author is a bot account."""
        return self.message.author.is_bot

    @property
    def is_human(self) -> bool:
        """Whether the message was sent by a non-bot, non-webhook user."""
        return not self.message.author.is_bot and self.message.webhook_id is None

    @property
    def is_webhook(self) -> bool:
        """Whether the message was sent by a webhook."""
        return self.message.webhook_id is not None

    @property
    @abc.abstractmethod
    def message(self) -> messages.Message:
        """Created message."""

    @property
    @typing_extensions.override
    def message_id(self) -> snowflakes.Snowflake:
        return self.message.id


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MESSAGES)
class GuildMessageCreateEvent(MessageCreateEvent):
    """A message was created in a guild channel."""

    _message: messages.Message = attrs.field(alias="message")
    _shard: shard_.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    @typing_extensions.override
    def author(self) -> users.User:
        return self.message.author

    @property
    def member(self) -> guilds.Member | None:
        """Guild member data attached to the message, if present."""
        return self.message.member

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild containing the message."""
        guild_id = self.message.guild_id
        assert isinstance(guild_id, snowflakes.Snowflake), "no guild_id attribute set"
        return guild_id

    def get_channel(self) -> channels.TextableGuildChannel | None:
        """Return the channel from cache, if available."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        channel = self.app.cache.get_guild_channel(self.channel_id)
        assert channel is None or isinstance(channel, channels.TextableGuildChannel), (
            f"Cached channel ID is not a TextableGuildChannel, but a {type(channel).__name__}!"
        )
        return channel

    def get_guild(self) -> guilds.GatewayGuild | None:
        """Return the guild from cache, if available."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_guild(self.guild_id)

    def get_member(self) -> guilds.Member | None:
        """Return the author's member object from cache, if available."""
        if isinstance(self.app, traits.CacheAware):
            return self.app.cache.get_member(self.guild_id, self.message.author.id)
        return None

    @property
    def shard(self) -> shard_.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: shard_.GatewayShard) -> None:
        self._shard = value

    @property
    def message(self) -> messages.Message:
        return self._message

    @message.setter
    def message(self, value: messages.Message) -> None:
        self._message = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.DM_MESSAGES)
class DMMessageCreateEvent(MessageCreateEvent):
    """A message was created in a direct message."""

    _message: messages.Message = attrs.field(alias="message")
    _shard: shard_.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def shard(self) -> shard_.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: shard_.GatewayShard) -> None:
        self._shard = value

    @property
    def message(self) -> messages.Message:
        return self._message

    @message.setter
    def message(self, value: messages.Message) -> None:
        self._message = value


@base_events.requires_intents(intents.Intents.DM_MESSAGES, intents.Intents.GUILD_MESSAGES)
class MessageUpdateEvent(MessageEvent, abc.ABC):
    """Base class for partial message update events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.message.app

    @property
    def author(self) -> undefined.UndefinedOr[users.User]:
        """Message author, if provided."""
        return self.message.author

    @property
    def author_id(self) -> undefined.UndefinedOr[snowflakes.Snowflake]:
        """Author ID, if the author is present."""
        author = self.message.author
        if isinstance(author, undefined.UndefinedType):
            return undefined.UNDEFINED
        return author.id

    @property
    @typing_extensions.override
    def channel_id(self) -> snowflakes.Snowflake:
        return self.message.channel_id

    @property
    def content(self) -> undefined.UndefinedNoneOr[str]:
        """Updated content, if provided."""
        return self.message.content

    @property
    def embeds(self) -> undefined.UndefinedOr[typing.Sequence[embeds_.Embed]]:
        """Updated embeds, if provided."""
        return self.message.embeds

    @property
    def is_bot(self) -> undefined.UndefinedOr[bool]:
        """Whether the author is a bot, if author data is available."""
        author = self.message.author
        if isinstance(author, undefined.UndefinedType):
            return undefined.UNDEFINED
        return author.is_bot

    @property
    def is_human(self) -> undefined.UndefinedOr[bool]:
        """Whether the message was sent by a non-bot, non-webhook user."""
        if (webhook_id := self.message.webhook_id) is not undefined.UNDEFINED:
            return webhook_id is None
        author = self.message.author
        if not isinstance(author, undefined.UndefinedType):
            return not author.is_bot
        return undefined.UNDEFINED

    @property
    def is_webhook(self) -> undefined.UndefinedOr[bool]:
        """Whether the message was sent by a webhook, if known."""
        if (webhook_id := self.message.webhook_id) is not undefined.UNDEFINED:
            return webhook_id is not None
        return undefined.UNDEFINED

    @property
    @abc.abstractmethod
    def message(self) -> messages.PartialMessage:
        """Updated partial message."""

    @property
    @typing_extensions.override
    def message_id(self) -> snowflakes.Snowflake:
        return self.message.id


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MESSAGES)
class GuildMessageUpdateEvent(MessageUpdateEvent):
    """A message was updated in a guild channel."""

    old_message: messages.PartialMessage | None = attrs.field()
    _message: messages.PartialMessage = attrs.field(alias="message")
    _shard: shard_.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def member(self) -> undefined.UndefinedNoneOr[guilds.Member]:
        """Updated member data, if provided."""
        return self.message.member

    def get_member(self) -> guilds.Member | None:
        """Return the author's member object from cache, if available."""
        author = self.message.author
        if not isinstance(author, undefined.UndefinedType) and isinstance(self.app, traits.CacheAware):
            return self.app.cache.get_member(self.guild_id, author.id)
        return None

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild containing the message."""
        guild_id = self.message.guild_id
        assert isinstance(guild_id, snowflakes.Snowflake), f"expected guild_id, got {guild_id}"
        return guild_id

    def get_channel(self) -> channels.TextableGuildChannel | None:
        """Return the channel from cache, if available."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        channel = self.app.cache.get_guild_channel(self.channel_id)
        assert channel is None or isinstance(channel, channels.TextableGuildChannel), (
            f"Cached channel ID is not a TextableGuildChannel, but a {type(channel).__name__}!"
        )
        return channel

    def get_guild(self) -> guilds.GatewayGuild | None:
        """Return the guild from cache, if available."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_guild(self.guild_id)

    @property
    def shard(self) -> shard_.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: shard_.GatewayShard) -> None:
        self._shard = value

    @property
    def message(self) -> messages.PartialMessage:
        return self._message

    @message.setter
    def message(self, value: messages.PartialMessage) -> None:
        self._message = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.DM_MESSAGES)
class DMMessageUpdateEvent(MessageUpdateEvent):
    """A message was updated in a direct message."""

    old_message: messages.PartialMessage | None = attrs.field()
    _message: messages.PartialMessage = attrs.field(alias="message")
    _shard: shard_.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def shard(self) -> shard_.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: shard_.GatewayShard) -> None:
        self._shard = value

    @property
    def message(self) -> messages.PartialMessage:
        return self._message

    @message.setter
    def message(self, value: messages.PartialMessage) -> None:
        self._message = value


@base_events.requires_intents(intents.Intents.GUILD_MESSAGES, intents.Intents.DM_MESSAGES)
class MessageDeleteEvent(MessageEvent, abc.ABC):
    """Base class for message deletion events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def message_id(self) -> snowflakes.Snowflake:
        pass

    @property
    @abc.abstractmethod
    def old_message(self) -> messages.Message | None:
        """Previous message data, if cached."""


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MESSAGES)
class GuildMessageDeleteEvent(MessageDeleteEvent):
    """A message was deleted in a guild channel."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    guild_id: snowflakes.Snowflake = attrs.field()
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")
    _old_message: messages.Message | None = attrs.field(alias="old_message")
    _shard: shard_.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    def get_channel(self) -> channels.TextableGuildChannel | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        channel = self.app.cache.get_guild_channel(self.channel_id)
        assert channel is None or isinstance(channel, channels.TextableGuildChannel), (
            f"Cached channel ID is not a TextableGuildChannel, but a {type(channel).__name__}!"
        )
        return channel

    def get_guild(self) -> guilds.GatewayGuild | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_guild(self.guild_id)

    @property
    def shard(self) -> shard_.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: shard_.GatewayShard) -> None:
        self._shard = value

    @property
    def old_message(self) -> messages.Message | None:
        return self._old_message

    @old_message.setter
    def old_message(self, value: messages.Message | None) -> None:
        self._old_message = value

    @property
    def message_id(self) -> snowflakes.Snowflake:
        return self._message_id

    @message_id.setter
    def message_id(self, value: snowflakes.Snowflake) -> None:
        self._message_id = value

    @property
    def channel_id(self) -> snowflakes.Snowflake:
        return self._channel_id

    @channel_id.setter
    def channel_id(self, value: snowflakes.Snowflake) -> None:
        self._channel_id = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.DM_MESSAGES)
class DMMessageDeleteEvent(MessageDeleteEvent):
    """A message was deleted in a direct message."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")
    _old_message: messages.Message | None = attrs.field(alias="old_message")
    _shard: shard_.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def shard(self) -> shard_.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: shard_.GatewayShard) -> None:
        self._shard = value

    @property
    def old_message(self) -> messages.Message | None:
        return self._old_message

    @old_message.setter
    def old_message(self, value: messages.Message | None) -> None:
        self._old_message = value

    @property
    def message_id(self) -> snowflakes.Snowflake:
        return self._message_id

    @message_id.setter
    def message_id(self, value: snowflakes.Snowflake) -> None:
        self._message_id = value

    @property
    def channel_id(self) -> snowflakes.Snowflake:
        return self._channel_id

    @channel_id.setter
    def channel_id(self, value: snowflakes.Snowflake) -> None:
        self._channel_id = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MESSAGES)
class GuildBulkMessageDeleteEvent(shard_events.ShardEvent):
    """Multiple messages were bulk-deleted in a guild channel."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    message_ids: typing.AbstractSet[snowflakes.Snowflake] = attrs.field()
    old_messages: typing.Mapping[snowflakes.Snowflake, messages.Message] = attrs.field()
    _shard: shard_.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    def get_channel(self) -> channels.TextableGuildChannel | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        channel = self.app.cache.get_guild_channel(self.channel_id)
        assert channel is None or isinstance(channel, channels.TextableGuildChannel), (
            f"Cached channel ID is not a TextableGuildChannel, but a {type(channel).__name__}!"
        )
        return channel

    def get_guild(self) -> guilds.GatewayGuild | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_guild(self.guild_id)

    @property
    def shard(self) -> shard_.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: shard_.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value
