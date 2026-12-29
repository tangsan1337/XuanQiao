# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Direct-message, guild channel and thread models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "ChannelFlag",
    "ChannelFollow",
    "ChannelType",
    "DMChannel",
    "ForumLayoutType",
    "ForumSortOrderType",
    "ForumTag",
    "GroupDMChannel",
    "GuildCategory",
    "GuildChannel",
    "GuildForumChannel",
    "GuildMediaChannel",
    "GuildNewsChannel",
    "GuildNewsThread",
    "GuildPrivateThread",
    "GuildPublicThread",
    "GuildStageChannel",
    "GuildTextChannel",
    "GuildThreadChannel",
    "GuildVoiceChannel",
    "PartialChannel",
    "PermissibleGuildChannel",
    "PermissionOverwrite",
    "PermissionOverwriteType",
    "PrivateChannel",
    "TextableChannel",
    "TextableGuildChannel",
    "ThreadMember",
    "ThreadMetadata",
    "VideoQualityMode",
    "WebhookChannelT",
    "WebhookChannelTypes",
)

import enum
import importlib
import typing

import attrs
import typing_extensions

from xuanqiao import emojis
from xuanqiao import permissions
from xuanqiao import snowflakes
from xuanqiao import traits
from xuanqiao import undefined
from xuanqiao import urls
from xuanqiao.intents import FlagMethods
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import embeds_
    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import iterators
    from xuanqiao._typing_facade import messages_
    from xuanqiao._typing_facade import special_endpoints
    from xuanqiao._typing_facade import stickers_
    from xuanqiao._typing_facade import time
    from xuanqiao._typing_facade import users
    from xuanqiao._typing_facade import voices
    from xuanqiao._typing_facade import webhooks


class _IntEnum(enum.IntEnum):
    """Integer enum representing unknown values as pseudo-members."""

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


@typing.final
class ChannelType(_IntEnum):
    """Channel kinds exposed by Discord."""

    GUILD_TEXT = 0
    DM = 1
    GUILD_VOICE = 2
    GROUP_DM = 3
    GUILD_CATEGORY = 4
    GUILD_NEWS = 5
    GUILD_NEWS_THREAD = 10
    GUILD_PUBLIC_THREAD = 11
    GUILD_PRIVATE_THREAD = 12
    GUILD_STAGE = 13
    GUILD_FORUM = 15
    GUILD_MEDIA = 16


@typing.final
class ChannelFlag(FlagMethods):
    """Flags describing special channel behaviour."""

    NONE = 0 << 1
    PINNED = 1 << 1
    REQUIRE_TAG = 1 << 4
    HIDE_MEDIA_DOWNLOAD_OPTIONS = 1 << 15
    CHANNEL_OBFUSCATED = 1 << 17
    IS_SPOILER_CHANNEL = 1 << 21

    def __str__(self) -> str:
        return self.name or str(self.value)


@typing.final
class VideoQualityMode(_IntEnum):
    """Voice-channel camera quality mode."""

    AUTO = 1
    FULL = 2


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ChannelFollow:
    """Relationship between a news channel and its follower channel."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    channel_id: snowflakes.Snowflake = attrs.field(hash=True, repr=True)
    webhook_id: snowflakes.Snowflake = attrs.field(hash=True, repr=True)

    async def fetch_channel(self) -> GuildNewsChannel | GuildTextChannel:
        """Fetch the channel being followed."""
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, (GuildTextChannel, GuildNewsChannel))
        return channel

    async def fetch_webhook(self) -> webhooks.ChannelFollowerWebhook:
        """Fetch the follower webhook attached to this relationship."""
        webhook = await self.app.rest.fetch_webhook(self.webhook_id)
        webhooks_module = importlib.import_module("xuanqiao.webhooks")
        follower_type = webhooks_module.ChannelFollowerWebhook
        assert isinstance(webhook, follower_type)
        return typing.cast("webhooks.ChannelFollowerWebhook", webhook)

    def get_channel(self) -> GuildNewsChannel | GuildTextChannel | None:
        """Return the followed channel from cache, if available."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        channel = self.app.cache.get_guild_channel(self.channel_id)
        assert channel is None or isinstance(channel, (GuildNewsChannel, GuildTextChannel))
        return channel


@typing.final
class PermissionOverwriteType(_IntEnum):
    """Entity type targeted by a permission overwrite."""

    ROLE = 0
    MEMBER = 1


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class PermissionOverwrite(snowflakes.Unique):
    """Permission overwrite for a member or role in a channel."""

    id: snowflakes.Snowflake = attrs.field(converter=snowflakes.Snowflake, repr=True)
    type: PermissionOverwriteType | int = attrs.field(converter=PermissionOverwriteType, repr=True)
    allow: permissions.Permissions = attrs.field(
        converter=permissions.Permissions, default=permissions.Permissions.NONE, repr=True
    )
    deny: permissions.Permissions = attrs.field(
        converter=permissions.Permissions, default=permissions.Permissions.NONE, repr=True
    )

    @property
    def unset(self) -> permissions.Permissions:
        """Permissions not explicitly allowed or denied by this overwrite."""
        return ~(self.allow | self.deny)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialChannel(snowflakes.Unique):
    """Common fields and operations for all channel models."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    name: str | None = attrs.field(eq=False, hash=False, repr=True)
    type: ChannelType | int = attrs.field(eq=False, hash=False, repr=True)

    @property
    def mention(self) -> str:
        """Channel mention string."""
        return f"<#{self.id}>"

    @typing_extensions.override
    def __str__(self) -> str:
        return self.name if self.name is not None else f"Unnamed {self.__class__.__name__} ID {self.id}"

    async def delete(self) -> PartialChannel:
        """Delete this guild channel or close this private channel."""
        return await self.app.rest.delete_channel(self.id)

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


class TextableChannel(PartialChannel):
    """Mixin for channels that can contain text messages."""

    __slots__: typing.Sequence[str] = ()

    def fetch_history(
        self,
        *,
        before: undefined.UndefinedOr[snowflakes.SearchableSnowflakeishOr[snowflakes.Unique]] = undefined.UNDEFINED,
        after: undefined.UndefinedOr[snowflakes.SearchableSnowflakeishOr[snowflakes.Unique]] = undefined.UNDEFINED,
        around: undefined.UndefinedOr[snowflakes.SearchableSnowflakeishOr[snowflakes.Unique]] = undefined.UNDEFINED,
    ) -> iterators.LazyIterator[messages_.Message]:
        """Return a lazy iterator over this channel's message history."""
        return self.app.rest.fetch_messages(self.id, before=before, after=after, around=around)

    async def fetch_message(self, message: snowflakes.SnowflakeishOr[messages_.PartialMessage]) -> messages_.Message:
        """Fetch a single message from this channel."""
        return await self.app.rest.fetch_message(self.id, message)

    async def send(
        self,
        content: undefined.UndefinedOr[object] = undefined.UNDEFINED,
        *,
        attachment: undefined.UndefinedOr[files.Resourceish] = undefined.UNDEFINED,
        attachments: undefined.UndefinedOr[typing.Sequence[files.Resourceish]] = undefined.UNDEFINED,
        component: undefined.UndefinedOr[special_endpoints.ComponentBuilder] = undefined.UNDEFINED,
        components: undefined.UndefinedOr[typing.Sequence[special_endpoints.ComponentBuilder]] = undefined.UNDEFINED,
        embed: undefined.UndefinedOr[embeds_.Embed] = undefined.UNDEFINED,
        embeds: undefined.UndefinedOr[typing.Sequence[embeds_.Embed]] = undefined.UNDEFINED,
        sticker: undefined.UndefinedOr[snowflakes.SnowflakeishOr[stickers_.PartialSticker]] = undefined.UNDEFINED,
        stickers: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[stickers_.PartialSticker]
        ] = undefined.UNDEFINED,
        nonce: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        tts: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        reply: undefined.UndefinedOr[snowflakes.SnowflakeishOr[messages_.PartialMessage]] = undefined.UNDEFINED,
        reply_must_exist: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        mentions_everyone: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        mentions_reply: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        user_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[users.PartialUser] | bool
        ] = undefined.UNDEFINED,
        role_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool
        ] = undefined.UNDEFINED,
        flags: undefined.UndefinedType | int | messages_.MessageFlag = undefined.UNDEFINED,
    ) -> messages_.Message:
        """Create and send a message in this channel."""
        return await self.app.rest.create_message(
            channel=self.id,
            content=content,
            attachment=attachment,
            attachments=attachments,
            component=component,
            components=components,
            embed=embed,
            embeds=embeds,
            sticker=sticker,
            stickers=stickers,
            nonce=nonce,
            tts=tts,
            reply=reply,
            reply_must_exist=reply_must_exist,
            mentions_everyone=mentions_everyone,
            user_mentions=user_mentions,
            role_mentions=role_mentions,
            mentions_reply=mentions_reply,
            flags=flags,
        )

    def trigger_typing(self) -> special_endpoints.TypingIndicator:
        """Return a typing indicator for this channel."""
        return self.app.rest.trigger_typing(self.id)

    def fetch_pins(self) -> iterators.LazyIterator[messages_.PinnedMessage]:
        """Return a lazy iterator over pinned messages in this channel."""
        return self.app.rest.fetch_pins(self.id)

    async def pin_message(self, message: snowflakes.SnowflakeishOr[messages_.PartialMessage]) -> None:
        """Pin an existing message in this channel."""
        return await self.app.rest.pin_message(self.id, message)

    async def unpin_message(self, message: snowflakes.SnowflakeishOr[messages_.PartialMessage]) -> None:
        """Unpin an existing message in this channel."""
        return await self.app.rest.unpin_message(self.id, message)

    async def delete_messages(
        self,
        messages: snowflakes.SnowflakeishOr[messages_.PartialMessage]
        | typing.Iterable[snowflakes.SnowflakeishOr[messages_.PartialMessage]]
        | typing.AsyncIterable[snowflakes.SnowflakeishOr[messages_.PartialMessage]],
        /,
        *other_messages: snowflakes.SnowflakeishOr[messages_.PartialMessage],
    ) -> None:
        """Bulk-delete messages from this channel."""
        return await self.app.rest.delete_messages(self.id, messages, *other_messages)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PrivateChannel(PartialChannel):
    """Base for channels that are not bound to a guild."""

    last_message_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class DMChannel(PrivateChannel, TextableChannel):
    """Direct-message channel with another user."""

    recipient: users.User = attrs.field(eq=False, hash=False, repr=False)

    @property
    def shard_id(self) -> typing.Literal[0]:
        """DM channels do not belong to a gateway shard."""
        return 0

    @typing_extensions.override
    def __str__(self) -> str:
        return f"{self.__class__.__name__} with: {self.recipient}"


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GroupDMChannel(PrivateChannel):
    """Group direct-message channel."""

    owner_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    icon_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    nicknames: typing.MutableMapping[snowflakes.Snowflake, str] = attrs.field(eq=False, hash=False, repr=False)
    recipients: typing.Mapping[snowflakes.Snowflake, users.User] = attrs.field(eq=False, hash=False, repr=False)
    application_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    is_managed: bool = attrs.field(eq=False, hash=False, repr=False)

    @typing_extensions.override
    def __str__(self) -> str:
        if self.name is None:
            recipients = ", ".join(str(user) for user in self.recipients.values())
            return f"{self.__class__.__name__} with: {recipients}"
        return self.name

    def make_icon_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the group DM icon URL, if an icon is set."""
        if self.icon_hash is None:
            return None

        return routes.CDN_CHANNEL_ICON.compile_to_file(
            urls.CDN_URL, channel_id=self.id, hash=self.icon_hash, size=size, file_format=file_format, lossless=lossless
        )


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildChannel(PartialChannel):
    """Base model for channels belonging to a guild."""

    guild_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    application_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    _parent_id: snowflakes.Snowflake | None = attrs.field(alias="parent_id", eq=False, hash=False, repr=True)

    @property
    def shard_id(self) -> int | None:
        """Gateway shard responsible for this guild channel."""
        if isinstance(self.app, traits.ShardAware):
            return snowflakes.calculate_shard_id(self.app, self.guild_id)
        return None

    def get_guild(self) -> guilds.GatewayGuild | None:
        """Return this channel's guild from cache, if available."""
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_guild(self.guild_id)

    async def fetch_guild(self) -> guilds.PartialGuild:
        """Fetch the guild this channel belongs to."""
        return await self.app.rest.fetch_guild(self.guild_id)

    async def edit(
        self,
        *,
        name: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        position: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        topic: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        nsfw: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        bitrate: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        video_quality_mode: undefined.UndefinedOr[VideoQualityMode | int] = undefined.UNDEFINED,
        user_limit: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        rate_limit_per_user: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        region: undefined.UndefinedOr[voices.VoiceRegion | str] = undefined.UNDEFINED,
        permission_overwrites: undefined.UndefinedOr[typing.Sequence[PermissionOverwrite]] = undefined.UNDEFINED,
        parent_category: undefined.UndefinedOr[snowflakes.SnowflakeishOr[GuildCategory]] = undefined.UNDEFINED,
        default_auto_archive_duration: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        flags: undefined.UndefinedOr[ChannelFlag] = undefined.UNDEFINED,
        archived: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        auto_archive_duration: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        locked: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        invitable: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        applied_tags: undefined.UndefinedOr[snowflakes.SnowflakeishSequence[ForumTag]] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> PartialChannel:
        """Edit this guild channel."""
        return await self.app.rest.edit_channel(
            self.id,
            name=name,
            position=position,
            topic=topic,
            nsfw=nsfw,
            bitrate=bitrate,
            video_quality_mode=video_quality_mode,
            user_limit=user_limit,
            rate_limit_per_user=rate_limit_per_user,
            region=region,
            permission_overwrites=permission_overwrites,
            parent_category=parent_category,
            default_auto_archive_duration=default_auto_archive_duration,
            flags=flags,
            archived=archived,
            auto_archive_duration=auto_archive_duration,
            locked=locked,
            invitable=invitable,
            applied_tags=applied_tags,
            reason=reason,
        )

    @property
    def parent_id(self) -> snowflakes.Snowflake | None:
        return self._parent_id

    @parent_id.setter
    def parent_id(self, value: snowflakes.Snowflake | None) -> None:
        self._parent_id = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PermissibleGuildChannel(GuildChannel):
    """Guild channel supporting permission overwrites."""

    position: int = attrs.field(eq=False, hash=False, repr=False)
    is_nsfw: bool = attrs.field(eq=False, hash=False, repr=False)
    permission_overwrites: typing.Mapping[snowflakes.Snowflake, PermissionOverwrite] = attrs.field(
        eq=False, hash=False, repr=False
    )
    flags: ChannelFlag = attrs.field(eq=False, hash=False, repr=False)

    async def edit_overwrite(
        self,
        target: snowflakes.Snowflakeish | users.PartialUser | guilds.PartialRole | PermissionOverwrite,
        *,
        target_type: undefined.UndefinedOr[PermissionOverwriteType | int] = undefined.UNDEFINED,
        allow: undefined.UndefinedOr[permissions.Permissions] = undefined.UNDEFINED,
        deny: undefined.UndefinedOr[permissions.Permissions] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> None:
        """Create or edit a permission overwrite for an entity."""
        if isinstance(target_type, undefined.UndefinedType):
            assert not isinstance(target, int), (
                "Cannot determine the type of the target to update. Try specifying 'target_type' manually."
            )
            return await self.app.rest.edit_permission_overwrite(self.id, target, allow=allow, deny=deny, reason=reason)

        return await self.app.rest.edit_permission_overwrite(
            self.id, typing.cast("int", target), target_type=target_type, allow=allow, deny=deny, reason=reason
        )

    async def remove_overwrite(
        self, target: PermissionOverwrite | guilds.PartialRole | users.PartialUser | snowflakes.Snowflakeish
    ) -> None:
        """Delete a permission overwrite from this channel."""
        return await self.app.rest.delete_permission_overwrite(self.id, target)


class TextableGuildChannel(GuildChannel, TextableChannel):
    """Mixin for guild channels that can contain text messages."""

    __slots__: typing.Sequence[str] = ()


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildCategory(PermissibleGuildChannel):
    """Guild channel category."""

    @property
    def parent_id(self) -> None:
        return None

    @parent_id.setter
    def parent_id(self, value: snowflakes.Snowflake | None) -> None:
        self._parent_id = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildTextChannel(PermissibleGuildChannel, TextableGuildChannel):
    """Guild text channel."""

    topic: str | None = attrs.field(eq=False, hash=False, repr=False)
    last_message_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    rate_limit_per_user: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    last_pin_timestamp: datetime.datetime | None = attrs.field(eq=False, hash=False, repr=False)
    default_auto_archive_duration: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildNewsChannel(PermissibleGuildChannel, TextableGuildChannel):
    """Guild announcement/news channel."""

    topic: str | None = attrs.field(eq=False, hash=False, repr=False)
    last_message_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    last_pin_timestamp: datetime.datetime | None = attrs.field(eq=False, hash=False, repr=False)
    default_auto_archive_duration: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildVoiceChannel(PermissibleGuildChannel, TextableGuildChannel):
    """Guild voice channel."""

    bitrate: int = attrs.field(eq=False, hash=False, repr=True)
    region: str | None = attrs.field(eq=False, hash=False, repr=False)
    user_limit: int = attrs.field(eq=False, hash=False, repr=True)
    video_quality_mode: VideoQualityMode | int = attrs.field(eq=False, hash=False, repr=False)
    last_message_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildStageChannel(PermissibleGuildChannel, TextableGuildChannel):
    """Guild stage channel."""

    bitrate: int = attrs.field(eq=False, hash=False, repr=True)
    region: str | None = attrs.field(eq=False, hash=False, repr=False)
    user_limit: int = attrs.field(eq=False, hash=False, repr=True)
    video_quality_mode: VideoQualityMode | int = attrs.field(eq=False, hash=False, repr=False)
    last_message_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)


@typing.final
class ForumSortOrderType(_IntEnum):
    """Default sorting order of forum threads."""

    LATEST_ACTIVITY = 0
    CREATION_DATE = 1


@typing.final
class ForumLayoutType(_IntEnum):
    """Default layout of forum channels."""

    NOT_SET = 0
    LIST_VIEW = 1
    GALLERY_VIEW = 2


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ForumTag(snowflakes.Unique):
    """Tag selectable on threads in a forum or media channel."""

    id: snowflakes.Snowflake = attrs.field(
        eq=True, hash=True, repr=True, converter=snowflakes.Snowflake, factory=snowflakes.Snowflake.min
    )
    name: str = attrs.field(eq=False, hash=False, repr=True)
    moderated: bool = attrs.field(eq=False, hash=False, repr=False, default=False)
    _emoji: str | int | emojis.Emoji | None = attrs.field(alias="emoji", default=None)

    @property
    def unicode_emoji(self) -> emojis.UnicodeEmoji | None:
        """Unicode emoji of this tag, if it uses one."""
        if isinstance(self._emoji, str):
            return emojis.UnicodeEmoji(self._emoji)
        return None

    @property
    def emoji_id(self) -> snowflakes.Snowflake | None:
        """Custom emoji ID of this tag, if it uses one."""
        if isinstance(self._emoji, (int, emojis.CustomEmoji)):
            return snowflakes.Snowflake(self._emoji)
        return None


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildForumChannel(PermissibleGuildChannel):
    """Guild forum channel containing public threads."""

    topic: str | None = attrs.field(eq=False, hash=False, repr=False)
    last_thread_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    rate_limit_per_user: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    default_thread_rate_limit_per_user: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    default_auto_archive_duration: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    available_tags: typing.Sequence[ForumTag] = attrs.field(eq=False, hash=False, repr=False)
    default_sort_order: ForumSortOrderType = attrs.field(eq=False, hash=False, repr=False)
    default_layout: ForumLayoutType = attrs.field(eq=False, hash=False, repr=False)
    default_reaction_emoji_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    default_reaction_emoji_name: str | emojis.UnicodeEmoji | None = attrs.field(eq=False, hash=False, repr=False)


WebhookChannelT = GuildTextChannel | GuildNewsChannel
WebhookChannelTypes: tuple[type[GuildTextChannel], type[GuildNewsChannel]] = (GuildTextChannel, GuildNewsChannel)


@attrs.define(kw_only=True, weakref_slot=False)
class ThreadMember:
    """Membership information for a thread."""

    thread_id: snowflakes.Snowflake = attrs.field(eq=True, repr=True)
    user_id: snowflakes.Snowflake = attrs.field(eq=True, repr=True)
    joined_at: datetime.datetime = attrs.field(eq=True, repr=True)
    flags: int = attrs.field(eq=True, repr=True)


@attrs.define(kw_only=True, weakref_slot=False)
class ThreadMetadata:
    """Archive and lock metadata for a thread channel."""

    is_archived: bool = attrs.field(repr=True)
    is_invitable: bool = attrs.field(repr=True)
    auto_archive_duration: datetime.timedelta = attrs.field(repr=True)
    archive_timestamp: datetime.datetime = attrs.field(repr=True)
    is_locked: bool = attrs.field(repr=True)
    created_at: datetime.datetime | None = attrs.field(repr=True)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildThreadChannel(TextableGuildChannel):
    """Base model for guild thread channels."""

    last_message_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    last_pin_timestamp: datetime.datetime | None = attrs.field(eq=False, hash=False, repr=False)
    rate_limit_per_user: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    approximate_message_count: int = attrs.field(eq=False, hash=False, repr=True)
    approximate_member_count: int = attrs.field(eq=False, hash=False, repr=True)
    member: ThreadMember | None = attrs.field(eq=False, hash=False, repr=True)
    owner_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    metadata: ThreadMetadata = attrs.field(eq=False, hash=False, repr=False)

    @property
    def is_archived(self) -> bool:
        """Whether the thread is archived."""
        return self.metadata.is_archived

    @property
    def auto_archive_duration(self) -> datetime.timedelta:
        """Inactivity duration before automatic archival."""
        return self.metadata.auto_archive_duration

    @property
    def archive_timestamp(self) -> datetime.datetime:
        """Timestamp of the last archive state change."""
        return self.metadata.archive_timestamp

    @property
    def is_locked(self) -> bool:
        """Whether the thread is locked."""
        return self.metadata.is_locked

    @property
    def thread_created_at(self) -> datetime.datetime | None:
        """When the thread was created, if known."""
        return self.metadata.created_at

    @property
    def parent_id(self) -> snowflakes.Snowflake:
        return typing.cast("snowflakes.Snowflake", self._parent_id)

    @parent_id.setter
    def parent_id(self, value: snowflakes.Snowflake | None) -> None:
        self._parent_id = value


class GuildNewsThread(GuildThreadChannel):
    """Public thread belonging to a guild news channel."""

    __slots__: typing.Sequence[str] = ()


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildPublicThread(GuildThreadChannel):
    """Public thread belonging to a guild text/forum/media channel."""

    applied_tag_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(eq=False, hash=False, repr=False)
    flags: ChannelFlag = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildPrivateThread(GuildThreadChannel):
    """Private guild thread."""

    @property
    def is_invitable(self) -> bool:
        """Whether non-moderators can invite members to this private thread."""
        return self.metadata.is_invitable


@attrs.define(hash=True, kw_only=True, weakref_slot=False)
class GuildMediaChannel(PermissibleGuildChannel):
    """Guild media channel containing media threads."""

    topic: str | None = attrs.field(eq=False, hash=False, repr=False)
    last_thread_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    rate_limit_per_user: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    default_thread_rate_limit_per_user: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    default_auto_archive_duration: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    available_tags: typing.Sequence[ForumTag] = attrs.field(eq=False, hash=False, repr=False)
    default_sort_order: ForumSortOrderType = attrs.field(eq=False, hash=False, repr=False)
    default_layout: ForumLayoutType = attrs.field(eq=False, hash=False, repr=False)
    default_reaction_emoji_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    default_reaction_emoji_name: str | emojis.UnicodeEmoji | None = attrs.field(eq=False, hash=False, repr=False)
