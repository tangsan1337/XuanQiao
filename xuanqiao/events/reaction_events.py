# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Reaction add/delete gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "DMReactionAddEvent",
    "DMReactionDeleteAllEvent",
    "DMReactionDeleteEmojiEvent",
    "DMReactionDeleteEvent",
    "DMReactionEvent",
    "GuildReactionAddEvent",
    "GuildReactionDeleteAllEvent",
    "GuildReactionDeleteEmojiEvent",
    "GuildReactionDeleteEvent",
    "GuildReactionEvent",
    "ReactionAddEvent",
    "ReactionDeleteAllEvent",
    "ReactionDeleteEmojiEvent",
    "ReactionDeleteEvent",
    "ReactionEvent",
)

import abc
import typing

import attrs
import typing_extensions

from xuanqiao import emojis
from xuanqiao import intents
from xuanqiao.events import base_events
from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao import colors
    from xuanqiao import colours
    from xuanqiao import guilds
    from xuanqiao import snowflakes
    from xuanqiao import traits
    from xuanqiao.api import shard as gateway_shard


@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS, intents.Intents.DM_MESSAGE_REACTIONS)
class ReactionEvent(shard_events.ShardEvent, abc.ABC):
    """Base reaction event."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def channel_id(self) -> snowflakes.Snowflake:
        """Channel containing the message."""

    @property
    @abc.abstractmethod
    def message_id(self) -> snowflakes.Snowflake:
        """Message that was reacted to."""


@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS)
class GuildReactionEvent(ReactionEvent, abc.ABC):
    """Base reaction event in a guild."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild containing the reaction."""


@base_events.requires_intents(intents.Intents.DM_MESSAGE_REACTIONS)
class DMReactionEvent(ReactionEvent, abc.ABC):
    """Base reaction event in a direct message."""

    __slots__: typing.Sequence[str] = ()


@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS, intents.Intents.DM_MESSAGE_REACTIONS)
class ReactionAddEvent(ReactionEvent, abc.ABC):
    """Base event for a reaction being added."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def user_id(self) -> snowflakes.Snowflake:
        """User who added the reaction."""

    @property
    @abc.abstractmethod
    def emoji_name(self) -> emojis.UnicodeEmoji | str | None:
        """Unicode emoji or custom emoji name."""

    @property
    @abc.abstractmethod
    def emoji_id(self) -> snowflakes.Snowflake | None:
        """Custom emoji ID, if custom."""

    @property
    @abc.abstractmethod
    def is_animated(self) -> bool:
        """Whether the emoji is animated."""

    @property
    @abc.abstractmethod
    def is_burst(self) -> bool:
        """Whether this is a burst reaction."""

    @property
    @abc.abstractmethod
    def burst_colors(self) -> typing.Sequence[colors.Color]:
        """Colors of the burst reaction animation."""

    @property
    def burst_colours(self) -> typing.Sequence[colours.Colour]:
        """British-English alias of :attr:`burst_colors`."""
        return self.burst_colors

    def is_for_emoji(self, emoji: emojis.Emoji | str, /) -> bool:
        """Return whether the event's emoji matches ``emoji``."""
        return emoji.id == self.emoji_id if isinstance(emoji, emojis.CustomEmoji) else emoji == self.emoji_name


@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS, intents.Intents.DM_MESSAGE_REACTIONS)
class ReactionDeleteEvent(ReactionEvent, abc.ABC):
    """Base event for a reaction being removed."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def user_id(self) -> snowflakes.Snowflake:
        """User whose reaction was removed."""

    @property
    @abc.abstractmethod
    def emoji_name(self) -> emojis.UnicodeEmoji | str | None:
        """Unicode emoji or custom emoji name."""

    @property
    @abc.abstractmethod
    def emoji_id(self) -> snowflakes.Snowflake | None:
        """Custom emoji ID, if custom."""

    @property
    @abc.abstractmethod
    def is_burst(self) -> bool:
        """Whether this was a burst reaction."""

    def is_for_emoji(self, emoji: emojis.Emoji | str, /) -> bool:
        """Return whether the event's emoji matches ``emoji``."""
        return emoji.id == self.emoji_id if isinstance(emoji, emojis.CustomEmoji) else emoji == self.emoji_name


@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS, intents.Intents.DM_MESSAGE_REACTIONS)
class ReactionDeleteAllEvent(ReactionEvent, abc.ABC):
    """Base event for all reactions being removed."""

    __slots__: typing.Sequence[str] = ()


@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS, intents.Intents.DM_MESSAGE_REACTIONS)
class ReactionDeleteEmojiEvent(ReactionEvent, abc.ABC):
    """Base event for all reactions of one emoji being removed."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def emoji_name(self) -> emojis.UnicodeEmoji | str | None:
        """Unicode emoji or custom emoji name."""

    @property
    @abc.abstractmethod
    def emoji_id(self) -> snowflakes.Snowflake | None:
        """Custom emoji ID, if custom."""

    def is_for_emoji(self, emoji: emojis.Emoji | str, /) -> bool:
        """Return whether the event's emoji matches ``emoji``."""
        return emoji.id == self.emoji_id if isinstance(emoji, emojis.CustomEmoji) else emoji == self.emoji_name


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS)
class GuildReactionAddEvent(GuildReactionEvent, ReactionAddEvent):
    """A reaction was added in a guild."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    member: guilds.Member = attrs.field()
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()
    emoji_name: str | emojis.UnicodeEmoji | None = attrs.field()
    emoji_id: snowflakes.Snowflake | None = attrs.field()
    is_animated: bool = attrs.field()
    is_burst: bool = attrs.field()
    burst_colors: typing.Sequence[colors.Color] = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.member.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.member.guild_id

    @property
    @typing_extensions.override
    def user_id(self) -> snowflakes.Snowflake:
        return self.member.user.id


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS)
class GuildReactionDeleteEvent(GuildReactionEvent, ReactionDeleteEvent):
    """A reaction was removed in a guild."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    user_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()
    emoji_name: str | emojis.UnicodeEmoji | None = attrs.field()
    emoji_id: snowflakes.Snowflake | None = attrs.field()
    is_burst: bool = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS)
class GuildReactionDeleteEmojiEvent(GuildReactionEvent, ReactionDeleteEmojiEvent):
    """All reactions for one emoji were removed in a guild."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()
    emoji_name: str | emojis.UnicodeEmoji | None = attrs.field()
    emoji_id: snowflakes.Snowflake | None = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS)
class GuildReactionDeleteAllEvent(GuildReactionEvent, ReactionDeleteAllEvent):
    """All reactions were removed from a guild message."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.DM_MESSAGE_REACTIONS)
class DMReactionAddEvent(DMReactionEvent, ReactionAddEvent):
    """A reaction was added in a direct message."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    user_id: snowflakes.Snowflake = attrs.field()
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()
    emoji_name: str | emojis.UnicodeEmoji | None = attrs.field()
    emoji_id: snowflakes.Snowflake | None = attrs.field()
    is_animated: bool = attrs.field()
    is_burst: bool = attrs.field()
    burst_colors: typing.Sequence[colors.Color] = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.DM_MESSAGE_REACTIONS)
class DMReactionDeleteEvent(DMReactionEvent, ReactionDeleteEvent):
    """A reaction was removed in a direct message."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    user_id: snowflakes.Snowflake = attrs.field()
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()
    emoji_name: str | emojis.UnicodeEmoji | None = attrs.field()
    emoji_id: snowflakes.Snowflake | None = attrs.field()
    is_burst: bool = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.DM_MESSAGE_REACTIONS)
class DMReactionDeleteEmojiEvent(DMReactionEvent, ReactionDeleteEmojiEvent):
    """All reactions for one emoji were removed in a direct message."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()
    emoji_name: str | emojis.UnicodeEmoji | None = attrs.field()
    emoji_id: snowflakes.Snowflake | None = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.DM_MESSAGE_REACTIONS)
class DMReactionDeleteAllEvent(DMReactionEvent, ReactionDeleteAllEvent):
    """All reactions were removed from a direct message."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()
