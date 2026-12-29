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
    from xuanqiao._typing_facade import colors
    from xuanqiao._typing_facade import colours
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import traits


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

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    member: guilds.Member = attrs.field()
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")
    _emoji_name: str | emojis.UnicodeEmoji | None = attrs.field(alias="emoji_name")
    _emoji_id: snowflakes.Snowflake | None = attrs.field(alias="emoji_id")
    _is_animated: bool = attrs.field(alias="is_animated")
    _is_burst: bool = attrs.field(alias="is_burst")
    _burst_colors: typing.Sequence[colors.Color] = attrs.field(alias="burst_colors")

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

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def message_id(self) -> snowflakes.Snowflake:
        return self._message_id

    @message_id.setter
    def message_id(self, value: snowflakes.Snowflake) -> None:
        self._message_id = value

    @property
    def is_burst(self) -> bool:
        return self._is_burst

    @is_burst.setter
    def is_burst(self, value: bool) -> None:
        self._is_burst = value

    @property
    def is_animated(self) -> bool:
        return self._is_animated

    @is_animated.setter
    def is_animated(self, value: bool) -> None:
        self._is_animated = value

    @property
    def emoji_name(self) -> str | emojis.UnicodeEmoji | None:
        return self._emoji_name

    @emoji_name.setter
    def emoji_name(self, value: str | emojis.UnicodeEmoji | None) -> None:
        self._emoji_name = value

    @property
    def emoji_id(self) -> snowflakes.Snowflake | None:
        return self._emoji_id

    @emoji_id.setter
    def emoji_id(self, value: snowflakes.Snowflake | None) -> None:
        self._emoji_id = value

    @property
    def channel_id(self) -> snowflakes.Snowflake:
        return self._channel_id

    @channel_id.setter
    def channel_id(self, value: snowflakes.Snowflake) -> None:
        self._channel_id = value

    @property
    def burst_colors(self) -> typing.Sequence[colors.Color]:
        return self._burst_colors

    @burst_colors.setter
    def burst_colors(self, value: typing.Sequence[colors.Color]) -> None:
        self._burst_colors = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS)
class GuildReactionDeleteEvent(GuildReactionEvent, ReactionDeleteEvent):
    """A reaction was removed in a guild."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _user_id: snowflakes.Snowflake = attrs.field(alias="user_id")
    _guild_id: snowflakes.Snowflake = attrs.field(alias="guild_id")
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")
    _emoji_name: str | emojis.UnicodeEmoji | None = attrs.field(alias="emoji_name")
    _emoji_id: snowflakes.Snowflake | None = attrs.field(alias="emoji_id")
    _is_burst: bool = attrs.field(alias="is_burst")

    @property
    def user_id(self) -> snowflakes.Snowflake:
        return self._user_id

    @user_id.setter
    def user_id(self, value: snowflakes.Snowflake) -> None:
        self._user_id = value

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def message_id(self) -> snowflakes.Snowflake:
        return self._message_id

    @message_id.setter
    def message_id(self, value: snowflakes.Snowflake) -> None:
        self._message_id = value

    @property
    def is_burst(self) -> bool:
        return self._is_burst

    @is_burst.setter
    def is_burst(self, value: bool) -> None:
        self._is_burst = value

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        return self._guild_id

    @guild_id.setter
    def guild_id(self, value: snowflakes.Snowflake) -> None:
        self._guild_id = value

    @property
    def emoji_name(self) -> str | emojis.UnicodeEmoji | None:
        return self._emoji_name

    @emoji_name.setter
    def emoji_name(self, value: str | emojis.UnicodeEmoji | None) -> None:
        self._emoji_name = value

    @property
    def emoji_id(self) -> snowflakes.Snowflake | None:
        return self._emoji_id

    @emoji_id.setter
    def emoji_id(self, value: snowflakes.Snowflake | None) -> None:
        self._emoji_id = value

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
@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS)
class GuildReactionDeleteEmojiEvent(GuildReactionEvent, ReactionDeleteEmojiEvent):
    """All reactions for one emoji were removed in a guild."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _guild_id: snowflakes.Snowflake = attrs.field(alias="guild_id")
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")
    _emoji_name: str | emojis.UnicodeEmoji | None = attrs.field(alias="emoji_name")
    _emoji_id: snowflakes.Snowflake | None = attrs.field(alias="emoji_id")

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def message_id(self) -> snowflakes.Snowflake:
        return self._message_id

    @message_id.setter
    def message_id(self, value: snowflakes.Snowflake) -> None:
        self._message_id = value

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        return self._guild_id

    @guild_id.setter
    def guild_id(self, value: snowflakes.Snowflake) -> None:
        self._guild_id = value

    @property
    def emoji_name(self) -> str | emojis.UnicodeEmoji | None:
        return self._emoji_name

    @emoji_name.setter
    def emoji_name(self, value: str | emojis.UnicodeEmoji | None) -> None:
        self._emoji_name = value

    @property
    def emoji_id(self) -> snowflakes.Snowflake | None:
        return self._emoji_id

    @emoji_id.setter
    def emoji_id(self, value: snowflakes.Snowflake | None) -> None:
        self._emoji_id = value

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
@base_events.requires_intents(intents.Intents.GUILD_MESSAGE_REACTIONS)
class GuildReactionDeleteAllEvent(GuildReactionEvent, ReactionDeleteAllEvent):
    """All reactions were removed from a guild message."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _guild_id: snowflakes.Snowflake = attrs.field(alias="guild_id")
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def message_id(self) -> snowflakes.Snowflake:
        return self._message_id

    @message_id.setter
    def message_id(self, value: snowflakes.Snowflake) -> None:
        self._message_id = value

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        return self._guild_id

    @guild_id.setter
    def guild_id(self, value: snowflakes.Snowflake) -> None:
        self._guild_id = value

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
@base_events.requires_intents(intents.Intents.DM_MESSAGE_REACTIONS)
class DMReactionAddEvent(DMReactionEvent, ReactionAddEvent):
    """A reaction was added in a direct message."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _user_id: snowflakes.Snowflake = attrs.field(alias="user_id")
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")
    _emoji_name: str | emojis.UnicodeEmoji | None = attrs.field(alias="emoji_name")
    _emoji_id: snowflakes.Snowflake | None = attrs.field(alias="emoji_id")
    _is_animated: bool = attrs.field(alias="is_animated")
    _is_burst: bool = attrs.field(alias="is_burst")
    _burst_colors: typing.Sequence[colors.Color] = attrs.field(alias="burst_colors")

    @property
    def user_id(self) -> snowflakes.Snowflake:
        return self._user_id

    @user_id.setter
    def user_id(self, value: snowflakes.Snowflake) -> None:
        self._user_id = value

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def message_id(self) -> snowflakes.Snowflake:
        return self._message_id

    @message_id.setter
    def message_id(self, value: snowflakes.Snowflake) -> None:
        self._message_id = value

    @property
    def is_burst(self) -> bool:
        return self._is_burst

    @is_burst.setter
    def is_burst(self, value: bool) -> None:
        self._is_burst = value

    @property
    def is_animated(self) -> bool:
        return self._is_animated

    @is_animated.setter
    def is_animated(self, value: bool) -> None:
        self._is_animated = value

    @property
    def emoji_name(self) -> str | emojis.UnicodeEmoji | None:
        return self._emoji_name

    @emoji_name.setter
    def emoji_name(self, value: str | emojis.UnicodeEmoji | None) -> None:
        self._emoji_name = value

    @property
    def emoji_id(self) -> snowflakes.Snowflake | None:
        return self._emoji_id

    @emoji_id.setter
    def emoji_id(self, value: snowflakes.Snowflake | None) -> None:
        self._emoji_id = value

    @property
    def channel_id(self) -> snowflakes.Snowflake:
        return self._channel_id

    @channel_id.setter
    def channel_id(self, value: snowflakes.Snowflake) -> None:
        self._channel_id = value

    @property
    def burst_colors(self) -> typing.Sequence[colors.Color]:
        return self._burst_colors

    @burst_colors.setter
    def burst_colors(self, value: typing.Sequence[colors.Color]) -> None:
        self._burst_colors = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.DM_MESSAGE_REACTIONS)
class DMReactionDeleteEvent(DMReactionEvent, ReactionDeleteEvent):
    """A reaction was removed in a direct message."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _user_id: snowflakes.Snowflake = attrs.field(alias="user_id")
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")
    _emoji_name: str | emojis.UnicodeEmoji | None = attrs.field(alias="emoji_name")
    _emoji_id: snowflakes.Snowflake | None = attrs.field(alias="emoji_id")
    _is_burst: bool = attrs.field(alias="is_burst")

    @property
    def user_id(self) -> snowflakes.Snowflake:
        return self._user_id

    @user_id.setter
    def user_id(self, value: snowflakes.Snowflake) -> None:
        self._user_id = value

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def message_id(self) -> snowflakes.Snowflake:
        return self._message_id

    @message_id.setter
    def message_id(self, value: snowflakes.Snowflake) -> None:
        self._message_id = value

    @property
    def is_burst(self) -> bool:
        return self._is_burst

    @is_burst.setter
    def is_burst(self, value: bool) -> None:
        self._is_burst = value

    @property
    def emoji_name(self) -> str | emojis.UnicodeEmoji | None:
        return self._emoji_name

    @emoji_name.setter
    def emoji_name(self, value: str | emojis.UnicodeEmoji | None) -> None:
        self._emoji_name = value

    @property
    def emoji_id(self) -> snowflakes.Snowflake | None:
        return self._emoji_id

    @emoji_id.setter
    def emoji_id(self, value: snowflakes.Snowflake | None) -> None:
        self._emoji_id = value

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
@base_events.requires_intents(intents.Intents.DM_MESSAGE_REACTIONS)
class DMReactionDeleteEmojiEvent(DMReactionEvent, ReactionDeleteEmojiEvent):
    """All reactions for one emoji were removed in a direct message."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")
    _emoji_name: str | emojis.UnicodeEmoji | None = attrs.field(alias="emoji_name")
    _emoji_id: snowflakes.Snowflake | None = attrs.field(alias="emoji_id")

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def message_id(self) -> snowflakes.Snowflake:
        return self._message_id

    @message_id.setter
    def message_id(self, value: snowflakes.Snowflake) -> None:
        self._message_id = value

    @property
    def emoji_name(self) -> str | emojis.UnicodeEmoji | None:
        return self._emoji_name

    @emoji_name.setter
    def emoji_name(self, value: str | emojis.UnicodeEmoji | None) -> None:
        self._emoji_name = value

    @property
    def emoji_id(self) -> snowflakes.Snowflake | None:
        return self._emoji_id

    @emoji_id.setter
    def emoji_id(self, value: snowflakes.Snowflake | None) -> None:
        self._emoji_id = value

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
@base_events.requires_intents(intents.Intents.DM_MESSAGE_REACTIONS)
class DMReactionDeleteAllEvent(DMReactionEvent, ReactionDeleteAllEvent):
    """All reactions were removed from a direct message."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _channel_id: snowflakes.Snowflake = attrs.field(alias="channel_id")
    _message_id: snowflakes.Snowflake = attrs.field(alias="message_id")

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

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
