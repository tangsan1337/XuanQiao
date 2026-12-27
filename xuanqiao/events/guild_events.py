# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Guild, ban, emoji, sticker, soundboard, integration and presence events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "AuditLogEntryCreateEvent",
    "BanCreateEvent",
    "BanDeleteEvent",
    "BanEvent",
    "EmojisUpdateEvent",
    "GuildAvailableEvent",
    "GuildEvent",
    "GuildJoinEvent",
    "GuildLeaveEvent",
    "GuildSoundboardSoundCreateEvent",
    "GuildSoundboardSoundDeleteEvent",
    "GuildSoundboardSoundUpdateEvent",
    "GuildSoundboardSoundsUpdateEvent",
    "GuildUnavailableEvent",
    "GuildUpdateEvent",
    "GuildVisibilityEvent",
    "IntegrationCreateEvent",
    "IntegrationDeleteEvent",
    "IntegrationEvent",
    "IntegrationUpdateEvent",
    "PresenceUpdateEvent",
    "SoundboardSoundsEvent",
    "StickersUpdateEvent",
)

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
    from xuanqiao import audit_logs
    from xuanqiao import channels as channels_
    from xuanqiao import emojis as emojis_
    from xuanqiao import guilds
    from xuanqiao import presences as presences_
    from xuanqiao import snowflakes
    from xuanqiao import soundboard as soundboard_
    from xuanqiao import stickers as stickers_
    from xuanqiao import users
    from xuanqiao import voices
    from xuanqiao.api import shard as gateway_shard


@base_events.requires_intents(
    intents.Intents.GUILDS,
    intents.Intents.GUILD_MODERATION,
    intents.Intents.GUILD_EMOJIS,
    intents.Intents.GUILD_PRESENCES,
)
class GuildEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for guild-related events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild affected by the event."""

    async def fetch_guild(self) -> guilds.RESTGuild:
        """Fetch the full guild object."""
        return await self.app.rest.fetch_guild(self.guild_id)

    async def fetch_guild_preview(self) -> guilds.GuildPreview:
        """Fetch the guild preview."""
        return await self.app.rest.fetch_guild_preview(self.guild_id)

    def get_guild(self) -> guilds.GatewayGuild | None:
        """Return the guild from cache, available or unavailable."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_available_guild(self.guild_id) or self.app.cache.get_unavailable_guild(self.guild_id)


@base_events.requires_intents(intents.Intents.GUILDS)
class GuildVisibilityEvent(GuildEvent, abc.ABC):
    """Base event for guild availability changes."""

    __slots__: typing.Sequence[str] = ()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class GuildAvailableEvent(GuildVisibilityEvent):
    """A guild became available."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild: guilds.GatewayGuild = attrs.field()
    emojis: typing.Mapping[snowflakes.Snowflake, emojis_.KnownCustomEmoji] = attrs.field(repr=False)
    stickers: typing.Mapping[snowflakes.Snowflake, stickers_.GuildSticker] = attrs.field(repr=False)
    roles: typing.Mapping[snowflakes.Snowflake, guilds.Role] = attrs.field(repr=False)
    channels: typing.Mapping[snowflakes.Snowflake, channels_.PermissibleGuildChannel] = attrs.field(repr=False)
    threads: typing.Mapping[snowflakes.Snowflake, channels_.GuildThreadChannel] = attrs.field(repr=False)
    members: typing.Mapping[snowflakes.Snowflake, guilds.Member] = attrs.field(repr=False)
    presences: typing.Mapping[snowflakes.Snowflake, presences_.MemberPresence] = attrs.field(repr=False)
    voice_states: typing.Mapping[snowflakes.Snowflake, voices.VoiceState] = attrs.field(repr=False)
    chunk_nonce: str | None = attrs.field(repr=False, default=None)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.guild.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.guild.id


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class GuildJoinEvent(GuildVisibilityEvent):
    """The bot joined a guild."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild: guilds.GatewayGuild = attrs.field()
    emojis: typing.Mapping[snowflakes.Snowflake, emojis_.KnownCustomEmoji] = attrs.field(repr=False)
    stickers: typing.Mapping[snowflakes.Snowflake, stickers_.GuildSticker] = attrs.field(repr=False)
    roles: typing.Mapping[snowflakes.Snowflake, guilds.Role] = attrs.field(repr=False)
    channels: typing.Mapping[snowflakes.Snowflake, channels_.PermissibleGuildChannel] = attrs.field(repr=False)
    threads: typing.Mapping[snowflakes.Snowflake, channels_.GuildThreadChannel] = attrs.field(repr=False)
    members: typing.Mapping[snowflakes.Snowflake, guilds.Member] = attrs.field(repr=False)
    presences: typing.Mapping[snowflakes.Snowflake, presences_.MemberPresence] = attrs.field(repr=False)
    voice_states: typing.Mapping[snowflakes.Snowflake, voices.VoiceState] = attrs.field(repr=False)
    chunk_nonce: str | None = attrs.field(repr=False, default=None)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.guild.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.guild.id


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class GuildLeaveEvent(GuildVisibilityEvent):
    """The bot left a guild."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    old_guild: guilds.GatewayGuild | None = attrs.field()

    if typing.TYPE_CHECKING:

        @typing_extensions.override
        async def fetch_guild(self) -> typing.NoReturn: ...


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class GuildUnavailableEvent(GuildVisibilityEvent):
    """A guild became unavailable."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class GuildUpdateEvent(GuildEvent):
    """A guild was updated."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    old_guild: guilds.GatewayGuild | None = attrs.field()
    guild: guilds.GatewayGuild = attrs.field()
    emojis: typing.Mapping[snowflakes.Snowflake, emojis_.KnownCustomEmoji] = attrs.field(repr=False)
    stickers: typing.Mapping[snowflakes.Snowflake, stickers_.GuildSticker] = attrs.field(repr=False)
    roles: typing.Mapping[snowflakes.Snowflake, guilds.Role] = attrs.field(repr=False)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.guild.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.guild.id


@base_events.requires_intents(intents.Intents.GUILD_MODERATION)
class BanEvent(GuildEvent, abc.ABC):
    """Base class for ban events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.user.app

    @property
    @abc.abstractmethod
    def user(self) -> users.User:
        """Banned user."""

    @property
    def user_id(self) -> snowflakes.Snowflake:
        """ID of the banned user."""
        return self.user.id

    async def fetch_user(self) -> users.User:
        """Fetch the banned user."""
        return await self.app.rest.fetch_user(self.user)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MODERATION)
class BanCreateEvent(BanEvent):
    """A user was banned."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    user: users.User = attrs.field()

    async def fetch_ban(self) -> guilds.GuildBan:
        """Fetch the ban entry."""
        return await self.app.rest.fetch_ban(self.guild_id, self.user)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MODERATION)
class BanDeleteEvent(BanEvent):
    """A user was unbanned."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    user: users.User = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_EMOJIS)
class EmojisUpdateEvent(GuildEvent):
    """Guild emojis were updated."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    old_emojis: typing.Sequence[emojis_.KnownCustomEmoji] | None = attrs.field()
    emojis: typing.Sequence[emojis_.KnownCustomEmoji] = attrs.field()

    async def fetch_emojis(self) -> typing.Sequence[emojis_.KnownCustomEmoji]:
        """Fetch all emojis of the guild."""
        return await self.app.rest.fetch_guild_emojis(self.guild_id)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_EMOJIS)
class StickersUpdateEvent(GuildEvent):
    """Guild stickers were updated."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    old_stickers: typing.Sequence[stickers_.GuildSticker] | None = attrs.field()
    stickers: typing.Sequence[stickers_.GuildSticker] = attrs.field()

    async def fetch_stickers(self) -> typing.Sequence[stickers_.GuildSticker]:
        """Fetch all stickers of the guild."""
        return await self.app.rest.fetch_guild_stickers(self.guild_id)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_EMOJIS)
class GuildSoundboardSoundCreateEvent(GuildEvent):
    """A guild soundboard sound was created."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    sound: soundboard_.SoundboardSound = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_EMOJIS)
class GuildSoundboardSoundUpdateEvent(GuildEvent):
    """A guild soundboard sound was updated."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    sound: soundboard_.SoundboardSound = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_EMOJIS)
class GuildSoundboardSoundDeleteEvent(GuildEvent):
    """A guild soundboard sound was deleted."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    sound_id: snowflakes.Snowflake = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_EMOJIS)
class GuildSoundboardSoundsUpdateEvent(GuildEvent):
    """All guild soundboard sounds were updated."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    sounds: typing.Sequence[soundboard_.SoundboardSound] = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class SoundboardSoundsEvent(shard_events.ShardEvent):
    """Default soundboard sounds were received."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field()
    sounds: typing.Sequence[soundboard_.SoundboardSound] = attrs.field()


@base_events.requires_intents(intents.Intents.GUILD_INTEGRATIONS)
class IntegrationEvent(GuildEvent, abc.ABC):
    """Base class for integration events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def application_id(self) -> snowflakes.Snowflake | None:
        """Application ID attached to the integration, if any."""

    @property
    @abc.abstractmethod
    def id(self) -> snowflakes.Snowflake:
        """Integration ID."""

    async def fetch_integrations(self) -> typing.Sequence[guilds.Integration]:
        """Fetch all integrations of the guild."""
        return await self.app.rest.fetch_integrations(self.guild_id)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_INTEGRATIONS)
class IntegrationCreateEvent(IntegrationEvent):
    """A guild integration was created."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    integration: guilds.Integration = attrs.field()

    @property
    @typing_extensions.override
    def application_id(self) -> snowflakes.Snowflake | None:
        return self.integration.application.id if self.integration.application else None

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.integration.guild_id

    @property
    @typing_extensions.override
    def id(self) -> snowflakes.Snowflake:
        return self.integration.id


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_INTEGRATIONS)
class IntegrationDeleteEvent(IntegrationEvent):
    """A guild integration was deleted."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    application_id: snowflakes.Snowflake | None = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    id: snowflakes.Snowflake = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_INTEGRATIONS)
class IntegrationUpdateEvent(IntegrationEvent):
    """A guild integration was updated."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    integration: guilds.Integration = attrs.field()

    @property
    @typing_extensions.override
    def application_id(self) -> snowflakes.Snowflake | None:
        return self.integration.application.id if self.integration.application else None

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.integration.guild_id

    @property
    @typing_extensions.override
    def id(self) -> snowflakes.Snowflake:
        return self.integration.id


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_PRESENCES)
class PresenceUpdateEvent(shard_events.ShardEvent):
    """A guild member presence was updated."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    old_presence: presences_.MemberPresence | None = attrs.field()
    presence: presences_.MemberPresence = attrs.field()
    user: users.PartialUser | None = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.presence.app

    @property
    def user_id(self) -> snowflakes.Snowflake:
        """ID of the user whose presence changed."""
        return self.presence.user_id

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild in which the presence changed."""
        return self.presence.guild_id

    def get_user(self) -> users.User | None:
        """Return the user from cache, if available."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_user(self.user_id)

    async def fetch_user(self) -> users.User:
        """Fetch the user whose presence changed."""
        return await self.app.rest.fetch_user(self.user_id)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILD_MODERATION)
class AuditLogEntryCreateEvent(GuildEvent):
    """An audit log entry was created."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    entry: audit_logs.AuditLogEntry = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.entry.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.entry.guild_id
