# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Message, attachment, reaction and search models."""

# mypy: disable-error-code="override"

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "Attachment",
    "AttachmentFlag",
    "Message",
    "MessageActivity",
    "MessageActivityType",
    "MessageFlag",
    "MessageReference",
    "MessageSearchAuthorType",
    "MessageSearchEmbedType",
    "MessageSearchHasType",
    "MessageSearchResult",
    "MessageSearchSortMode",
    "MessageSearchSortOrder",
    "MessageType",
    "PartialMessage",
    "PinnedMessage",
    "Reaction",
    "ReactionCountDetails",
    "ReactionType",
)

import enum
import typing

import attrs
import typing_extensions

from xuanqiao import components as component_models
from xuanqiao import files
from xuanqiao import guilds
from xuanqiao import snowflakes
from xuanqiao import traits
from xuanqiao import undefined
from xuanqiao import urls
from xuanqiao.intents import _FlagMethods
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao import channels as channels_
    from xuanqiao import colors as colors_
    from xuanqiao import colours
    from xuanqiao import embeds as embeds_
    from xuanqiao import emojis as emojis_
    from xuanqiao import polls as polls_
    from xuanqiao import stickers as stickers_
    from xuanqiao import users as users_
    from xuanqiao.api import special_endpoints
    from xuanqiao.interactions import base_interactions

_T = typing.TypeVar("_T")


class _IntEnum(enum.IntEnum):
    """Integer enum preserving unknown values as pseudo-members."""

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


class _StrEnumMeta(enum.EnumMeta):
    """Pass unknown string values through unchanged."""

    @typing.overload
    def __call__(cls, value: object, names: None = None) -> _StrEnum: ...

    @typing.overload
    def __call__(
        cls,
        value: str,
        names: object,
        *,
        module: str | None = None,
        qualname: str | None = None,
        type: type | None = None,
        start: int = 1,
        boundary: enum.FlagBoundary | None = None,
    ) -> type[enum.Enum]: ...

    def __call__(
        cls, value: object = None, names: object = None, *args: object, **kwargs: object
    ) -> _StrEnum | type[enum.Enum]:
        try:
            result = super().__call__(value, names, *args, **kwargs)  # type: ignore[call-overload]
        except ValueError:
            if names is not None or args or kwargs:
                raise
            return typing.cast("_StrEnum", value)
        return typing.cast("_StrEnum | type[enum.Enum]", result)


class _StrEnum(str, enum.Enum, metaclass=_StrEnumMeta):  # noqa: UP042
    """String enum whose unknown values remain raw strings."""

    def __str__(self) -> str:
        return str(self.value)

    def __format__(self, format_spec: str) -> str:
        return str.__format__(str(self), format_spec)


@typing.final
class MessageType(_IntEnum):
    """Discord message types."""

    DEFAULT = 0
    RECIPIENT_ADD = 1
    RECIPIENT_REMOVE = 2
    CALL = 3
    CHANNEL_NAME_CHANGE = 4
    CHANNEL_ICON_CHANGE = 5
    CHANNEL_PINNED_MESSAGE = 6
    GUILD_MEMBER_JOIN = 7
    USER_PREMIUM_GUILD_SUBSCRIPTION = 8
    USER_PREMIUM_GUILD_SUBSCRIPTION_TIER_1 = 9
    USER_PREMIUM_GUILD_SUBSCRIPTION_TIER_2 = 10
    USER_PREMIUM_GUILD_SUBSCRIPTION_TIER_3 = 11
    CHANNEL_FOLLOW_ADD = 12
    GUILD_DISCOVERY_DISQUALIFIED = 14
    GUILD_DISCOVERY_REQUALIFIED = 15
    GUILD_DISCOVERY_GRACE_PERIOD_INITIAL_WARNING = 16
    GUILD_DISCOVERY_GRACE_PERIOD_FINAL_WARNING = 17
    THREAD_CREATED = 18
    REPLY = 19
    CHAT_INPUT = 20
    THREAD_STARTER_MESSAGE = 21
    GUILD_INVITE_REMINDER = 22
    CONTEXT_MENU_COMMAND = 23
    AUTO_MODERATION_ACTION = 24
    ROLE_SUBSCRIPTION_PURCHASE = 25
    INTERACTION_PREMIUM_UPSELL = 26
    STAGE_START = 27
    STAGE_END = 28
    STAGE_SPEAKER = 29
    STAGE_TOPIC = 31
    GUILD_APPLICATION_PREMIUM_SUBSCRIPTION = 32
    GUILD_INCIDENT_ALERT_MODE_ENABLED = 36
    GUILD_INCIDENT_ALERT_MODE_DISABLED = 37
    GUILD_INCIDENT_REPORT_RAID = 38
    GUILD_INCIDENT_REPORT_FALSE_ALARM = 39
    PURCHASE_NOTIFICATION = 44
    POLL_RESULT = 46


@typing.final
class MessageReferenceType(_IntEnum):
    """Kind of reference attached to a message."""

    DEFAULT = 0
    FORWARD = 1


@typing.final
class MessageFlag(_FlagMethods):
    """Message flags describing special message states."""

    NONE = 0
    CROSSPOSTED = 1 << 0
    IS_CROSSPOST = 1 << 1
    SUPPRESS_EMBEDS = 1 << 2
    SOURCE_MESSAGE_DELETED = 1 << 3
    URGENT = 1 << 4
    HAS_THREAD = 1 << 5
    EPHEMERAL = 1 << 6
    LOADING = 1 << 7
    FAILED_TO_MENTION_SOME_ROLES_IN_THREAD = 1 << 8
    SUPPRESS_NOTIFICATIONS = 1 << 12
    IS_VOICE_MESSAGE = 1 << 13
    HAS_SNAPSHOT = 1 << 14
    IS_COMPONENTS_V2 = 1 << 15

    def __str__(self) -> str:
        return self.name or str(self.value)


@typing.final
class MessageActivityType(_IntEnum):
    """Type of rich-presence activity on a message."""

    NONE = 0
    JOIN = 1
    SPECTATE = 2
    LISTEN = 3
    JOIN_REQUEST = 5
    STREAM_REQUEST = 6


@typing.final
class AttachmentFlag(_FlagMethods):
    """Flags describing attachment metadata."""

    NONE = 0
    IS_CLIP = 1 << 0
    IS_THUMBNAIL = 1 << 1
    IS_REMIX = 1 << 2
    IS_SPOILER = 1 << 3
    CONTAINS_EXPLICIT_CONTENT = 1 << 4
    IS_ANIMATED = 1 << 5
    CONTAINS_GORE_CONTENT = 1 << 6
    CONTAINS_SELF_HARM_CONTENT = 1 << 7

    def __str__(self) -> str:
        return self.name or str(self.value)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Attachment(snowflakes.Unique, files.WebResource):
    """A file attached to a message."""

    id: snowflakes.Snowflake = attrs.field(hash=True, repr=True)
    url: str = attrs.field(hash=False, eq=False, repr=True)
    filename: str = attrs.field(hash=False, eq=False, repr=True)
    title: str | None = attrs.field(hash=False, eq=False, repr=True)
    description: str | None = attrs.field(hash=False, eq=False, repr=True)
    media_type: str | None = attrs.field(hash=False, eq=False, repr=True)
    size: int = attrs.field(hash=False, eq=False, repr=True)
    proxy_url: str = attrs.field(hash=False, eq=False, repr=False)
    height: int | None = attrs.field(hash=False, eq=False, repr=False)
    width: int | None = attrs.field(hash=False, eq=False, repr=False)
    is_ephemeral: bool = attrs.field(hash=False, eq=False, repr=True)
    duration: float | None = attrs.field(hash=False, eq=False, repr=False)
    waveform: str | None = attrs.field(hash=False, eq=False, repr=False)
    placeholder: str | None = attrs.field(hash=False, eq=False, repr=False)
    placeholder_version: int | None = attrs.field(hash=False, eq=False, repr=False)
    flags: AttachmentFlag = attrs.field(hash=False, eq=False, repr=False)

    @typing_extensions.override
    def __str__(self) -> str:
        return self.filename


@typing.final
class ReactionType(_IntEnum):
    """Reaction kind, either normal or super reaction."""

    NORMAL = 0
    BURST = 1


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ReactionCountDetails:
    """Reaction totals split by reaction type."""

    burst: int = attrs.field(repr=True)
    normal: int = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Reaction:
    """An emoji reaction on a message."""

    count: int = attrs.field(eq=False, hash=False, repr=True)
    count_details: ReactionCountDetails = attrs.field(eq=False, hash=False, repr=False)
    emoji: emojis_.UnicodeEmoji | emojis_.CustomEmoji = attrs.field(hash=True, repr=True)
    is_me: bool = attrs.field(eq=False, hash=False, repr=False)
    is_me_burst: bool = attrs.field(eq=False, hash=False, repr=False)
    burst_colors: typing.Sequence[colors_.Color] = attrs.field(eq=False, hash=False, repr=False)

    @property
    def burst_colours(self) -> typing.Sequence[colours.Colour]:
        """British-English alias of :attr:`burst_colors`."""
        return self.burst_colors

    @typing_extensions.override
    def __str__(self) -> str:
        return str(self.emoji)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MessageActivity:
    """Activity details of a rich-presence message."""

    type: MessageActivityType | int = attrs.field(repr=True)
    party_id: str | None = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MessageReference:
    """Information about the message or channel referenced by a message."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    type: MessageReferenceType | int = attrs.field(
        hash=False, eq=False, repr=False, default=MessageReferenceType.DEFAULT
    )
    id: snowflakes.Snowflake | None = attrs.field(repr=True)
    channel_id: snowflakes.Snowflake = attrs.field(repr=True)
    guild_id: snowflakes.Snowflake | None = attrs.field(repr=True)

    @property
    def message_link(self) -> str | None:
        """Jump link to the referenced message, if it has an ID."""
        if self.id is None:
            return None
        guild_id_str = "@me" if self.guild_id is None else self.guild_id
        return f"{urls.BASE_URL}/channels/{guild_id_str}/{self.channel_id}/{self.id}"

    @property
    def channel_link(self) -> str:
        """Jump link to the referenced channel."""
        guild_id_str = "@me" if self.guild_id is None else self.guild_id
        return f"{urls.BASE_URL}/channels/{guild_id_str}/{self.channel_id}"


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class MessageApplication(guilds.PartialApplication):
    """Application metadata embedded in a message."""

    cover_image_hash: str | None = attrs.field(eq=False, hash=False, repr=False)

    def make_cover_image_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the rich-presence cover image URL, if set."""
        if self.cover_image_hash is None:
            return None

        return routes.CDN_APPLICATION_COVER.compile_to_file(
            urls.CDN_URL,
            application_id=self.id,
            hash=self.cover_image_hash,
            size=size,
            file_format=file_format,
            lossless=lossless,
        )


def _map_cache_maybe_discover(
    ids: typing.Iterable[snowflakes.Snowflake], cache_call: typing.Callable[[snowflakes.Snowflake], _T | None]
) -> dict[snowflakes.Snowflake, _T]:
    results: dict[snowflakes.Snowflake, _T] = {}
    for id_ in ids:
        obj = cache_call(id_)
        if obj is not None:
            results[id_] = obj
    return results


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=True, eq=False, weakref_slot=False)
class MessageSnapshot:
    """Partial forward snapshot of a message."""

    type: MessageType | int = attrs.field(hash=False, eq=False, repr=False)
    content: str | None = attrs.field(hash=False, eq=False, repr=False)
    embeds: typing.Sequence[embeds_.Embed] = attrs.field(hash=False, eq=False, repr=False)
    attachments: typing.Sequence[Attachment] = attrs.field(hash=False, eq=False, repr=False)
    timestamp: undefined.UndefinedOr[datetime.datetime] = attrs.field(hash=False, eq=False, repr=False)
    edited_timestamp: datetime.datetime | None = attrs.field(hash=False, eq=False, repr=False)
    flags: undefined.UndefinedOr[MessageFlag] = attrs.field(hash=False, eq=False, repr=False)
    stickers: typing.Sequence[stickers_.PartialSticker] = attrs.field(hash=False, eq=False, repr=False)
    user_mentions: typing.Mapping[snowflakes.Snowflake, users_.User] = attrs.field(hash=False, eq=False, repr=False)
    role_mention_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(hash=False, eq=False, repr=False)
    components: typing.Sequence[component_models.TopLevelComponentTypesT] = attrs.field(
        hash=False, eq=False, repr=False
    )

    @property
    def user_mentions_ids(self) -> typing.Sequence[snowflakes.Snowflake] | None:
        """IDs of users notified by their mentions in the snapshot."""
        return list(self.user_mentions.keys())


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=True, eq=False, weakref_slot=False)
class PinnedMessage:
    """A message together with the timestamp at which it was pinned."""

    pinned_at: datetime.datetime = attrs.field(hash=False, eq=False, repr=False)
    message: Message = attrs.field(hash=False, eq=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=True, eq=False, weakref_slot=False)
class PartialMessage(snowflakes.Unique):
    """A message whose fields may be omitted or undefined."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    id: snowflakes.Snowflake = attrs.field(hash=True, repr=True)
    channel_id: snowflakes.Snowflake = attrs.field(hash=False, eq=False, repr=True)
    guild_id: snowflakes.Snowflake | None = attrs.field(hash=False, eq=False, repr=True)
    author: undefined.UndefinedOr[users_.User] = attrs.field(hash=False, eq=False, repr=True)
    actor: undefined.UndefinedNoneOr[users_.User] = attrs.field(hash=False, eq=False, repr=False)
    member: undefined.UndefinedNoneOr[guilds.Member] = attrs.field(hash=False, eq=False, repr=False)
    content: undefined.UndefinedNoneOr[str] = attrs.field(hash=False, eq=False, repr=False)
    timestamp: undefined.UndefinedOr[datetime.datetime] = attrs.field(hash=False, eq=False, repr=False)
    edited_timestamp: undefined.UndefinedNoneOr[datetime.datetime] = attrs.field(hash=False, eq=False, repr=False)
    is_tts: undefined.UndefinedOr[bool] = attrs.field(hash=False, eq=False, repr=False)
    user_mentions: undefined.UndefinedOr[typing.Mapping[snowflakes.Snowflake, users_.User]] = attrs.field(
        hash=False, eq=False, repr=False
    )
    role_mention_ids: undefined.UndefinedOr[typing.Sequence[snowflakes.Snowflake]] = attrs.field(
        hash=False, eq=False, repr=False
    )
    channel_mentions: undefined.UndefinedOr[typing.Mapping[snowflakes.Snowflake, channels_.PartialChannel]] = (
        attrs.field(hash=False, eq=False, repr=False)
    )
    mentions_everyone: undefined.UndefinedOr[bool] = attrs.field(hash=False, eq=False, repr=False)
    attachments: undefined.UndefinedOr[typing.Sequence[Attachment]] = attrs.field(hash=False, eq=False, repr=False)
    embeds: undefined.UndefinedOr[typing.Sequence[embeds_.Embed]] = attrs.field(hash=False, eq=False, repr=False)
    poll: undefined.UndefinedNoneOr[polls_.Poll] = attrs.field(hash=False, eq=False, repr=False)
    reactions: undefined.UndefinedOr[typing.Sequence[Reaction]] = attrs.field(hash=False, eq=False, repr=False)
    is_pinned: undefined.UndefinedOr[bool] = attrs.field(hash=False, eq=False, repr=False)
    webhook_id: undefined.UndefinedNoneOr[snowflakes.Snowflake] = attrs.field(hash=False, eq=False, repr=False)
    type: undefined.UndefinedOr[MessageType | int] = attrs.field(hash=False, eq=False, repr=False)
    activity: undefined.UndefinedNoneOr[MessageActivity] = attrs.field(hash=False, eq=False, repr=False)
    application: undefined.UndefinedNoneOr[MessageApplication] = attrs.field(hash=False, eq=False, repr=False)
    message_reference: undefined.UndefinedNoneOr[MessageReference] = attrs.field(hash=False, eq=False, repr=False)
    flags: undefined.UndefinedOr[MessageFlag] = attrs.field(hash=False, eq=False, repr=False)
    stickers: undefined.UndefinedOr[typing.Sequence[stickers_.PartialSticker]] = attrs.field(
        hash=False, eq=False, repr=False
    )
    nonce: undefined.UndefinedNoneOr[str] = attrs.field(hash=False, eq=False, repr=False)
    referenced_message: undefined.UndefinedNoneOr[PartialMessage] = attrs.field(hash=False, eq=False, repr=False)
    message_snapshots: typing.Sequence[MessageSnapshot] = attrs.field(hash=False, eq=False, repr=False)
    application_id: undefined.UndefinedNoneOr[snowflakes.Snowflake] = attrs.field(hash=False, eq=False, repr=False)
    components: undefined.UndefinedOr[typing.Sequence[component_models.TopLevelComponentTypesT]] = attrs.field(
        hash=False, eq=False, repr=False
    )
    interaction_metadata: base_interactions.PartialInteractionMetadata | None = attrs.field(
        hash=False, eq=False, repr=False
    )

    @property
    def channel_mention_ids(self) -> undefined.UndefinedOr[typing.Sequence[snowflakes.Snowflake]]:
        """IDs of channels mentioned in this message."""
        if isinstance(self.channel_mentions, undefined.UndefinedType):
            return undefined.UNDEFINED
        mentions = self.channel_mentions
        return list(mentions.keys())

    @property
    def user_mentions_ids(self) -> undefined.UndefinedOr[typing.Sequence[snowflakes.Snowflake]]:
        """IDs of users notified by their mentions in this message."""
        if isinstance(self.user_mentions, undefined.UndefinedType):
            return undefined.UNDEFINED
        mentions = self.user_mentions
        return list(mentions.keys())

    def get_member_mentions(self) -> undefined.UndefinedOr[typing.Mapping[snowflakes.Snowflake, guilds.Member]]:
        """Look up cached members notified by this message."""
        if isinstance(self.user_mentions, undefined.UndefinedType):
            return undefined.UNDEFINED

        if isinstance(self.app, traits.CacheAware) and self.guild_id is not None:
            app = self.app
            guild_id = self.guild_id
            mentions = self.user_mentions
            return _map_cache_maybe_discover(mentions, lambda user_id: app.cache.get_member(guild_id, user_id))

        return {}

    def get_role_mentions(self) -> undefined.UndefinedOr[typing.Mapping[snowflakes.Snowflake, guilds.Role]]:
        """Look up cached roles notified by this message."""
        if isinstance(self.role_mention_ids, undefined.UndefinedType):
            return undefined.UNDEFINED

        if isinstance(self.app, traits.CacheAware) and self.guild_id is not None:
            role_ids = self.role_mention_ids
            return _map_cache_maybe_discover(role_ids, self.app.cache.get_role)

        return {}

    def make_link(self, guild: snowflakes.SnowflakeishOr[guilds.PartialGuild] | None) -> str:
        """Build a jump link to this message."""
        guild_id_str = "@me" if guild is None else str(int(guild))
        return f"{urls.BASE_URL}/channels/{guild_id_str}/{self.channel_id}/{self.id}"

    async def fetch_channel(self) -> channels_.PartialChannel:
        """Fetch the channel this message belongs to."""
        return await self.app.rest.fetch_channel(self.channel_id)

    async def edit(
        self,
        content: undefined.UndefinedOr[object] = undefined.UNDEFINED,
        *,
        attachment: undefined.UndefinedNoneOr[files.Resourceish | Attachment] = undefined.UNDEFINED,
        attachments: undefined.UndefinedNoneOr[typing.Sequence[files.Resourceish | Attachment]] = undefined.UNDEFINED,
        component: undefined.UndefinedNoneOr[special_endpoints.ComponentBuilder] = undefined.UNDEFINED,
        components: undefined.UndefinedNoneOr[
            typing.Sequence[special_endpoints.ComponentBuilder]
        ] = undefined.UNDEFINED,
        embed: undefined.UndefinedNoneOr[embeds_.Embed] = undefined.UNDEFINED,
        embeds: undefined.UndefinedNoneOr[typing.Sequence[embeds_.Embed]] = undefined.UNDEFINED,
        mentions_everyone: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        mentions_reply: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        user_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[users_.PartialUser] | bool
        ] = undefined.UNDEFINED,
        role_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool
        ] = undefined.UNDEFINED,
        flags: undefined.UndefinedOr[MessageFlag] = undefined.UNDEFINED,
    ) -> Message:
        """Edit this message."""
        return await self.app.rest.edit_message(
            message=self.id,
            channel=self.channel_id,
            content=content,
            attachment=attachment,
            attachments=attachments,
            component=component,
            components=components,
            embed=embed,
            embeds=embeds,
            mentions_everyone=mentions_everyone,
            mentions_reply=mentions_reply,
            user_mentions=user_mentions,
            role_mentions=role_mentions,
            flags=flags,
        )

    async def respond(
        self,
        content: undefined.UndefinedOr[object] = undefined.UNDEFINED,
        *,
        attachment: undefined.UndefinedOr[files.Resourceish] = undefined.UNDEFINED,
        attachments: undefined.UndefinedOr[typing.Sequence[files.Resourceish]] = undefined.UNDEFINED,
        component: undefined.UndefinedOr[special_endpoints.ComponentBuilder] = undefined.UNDEFINED,
        components: undefined.UndefinedOr[typing.Sequence[special_endpoints.ComponentBuilder]] = undefined.UNDEFINED,
        embed: undefined.UndefinedOr[embeds_.Embed] = undefined.UNDEFINED,
        embeds: undefined.UndefinedOr[typing.Sequence[embeds_.Embed]] = undefined.UNDEFINED,
        poll: undefined.UndefinedOr[special_endpoints.PollBuilder] = undefined.UNDEFINED,
        sticker: undefined.UndefinedOr[snowflakes.SnowflakeishOr[stickers_.PartialSticker]] = undefined.UNDEFINED,
        stickers: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[stickers_.PartialSticker]
        ] = undefined.UNDEFINED,
        nonce: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        tts: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        reply: undefined.UndefinedType | snowflakes.SnowflakeishOr[PartialMessage] | bool = undefined.UNDEFINED,
        reply_must_exist: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        mentions_everyone: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        mentions_reply: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        user_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[users_.PartialUser] | bool
        ] = undefined.UNDEFINED,
        role_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool
        ] = undefined.UNDEFINED,
        flags: undefined.UndefinedType | int | MessageFlag = undefined.UNDEFINED,
    ) -> Message:
        """Send a message in this message's channel, optionally replying to it."""
        if reply is True:
            reply = self
        elif reply is False:
            reply = undefined.UNDEFINED

        return await self.app.rest.create_message(
            channel=self.channel_id,
            content=content,
            attachment=attachment,
            attachments=attachments,
            component=component,
            components=components,
            embed=embed,
            embeds=embeds,
            poll=poll,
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

    async def delete(self) -> None:
        """Delete this message."""
        await self.app.rest.delete_message(self.channel_id, self.id)

    @typing.overload
    async def add_reaction(self, emoji: str | emojis_.Emoji) -> None: ...

    @typing.overload
    async def add_reaction(self, emoji: str, emoji_id: snowflakes.SnowflakeishOr[emojis_.CustomEmoji]) -> None: ...

    async def add_reaction(
        self,
        emoji: str | emojis_.Emoji,
        emoji_id: undefined.UndefinedOr[snowflakes.SnowflakeishOr[emojis_.CustomEmoji]] = undefined.UNDEFINED,
    ) -> None:
        """Add a reaction to this message."""
        await self.app.rest.add_reaction(channel=self.channel_id, message=self.id, emoji=emoji, emoji_id=emoji_id)

    @typing.overload
    async def remove_reaction(
        self,
        emoji: str | emojis_.Emoji,
        *,
        user: undefined.UndefinedOr[snowflakes.SnowflakeishOr[users_.PartialUser]] = undefined.UNDEFINED,
    ) -> None: ...

    @typing.overload
    async def remove_reaction(
        self,
        emoji: str,
        emoji_id: snowflakes.SnowflakeishOr[emojis_.CustomEmoji],
        *,
        user: undefined.UndefinedOr[snowflakes.SnowflakeishOr[users_.PartialUser]] = undefined.UNDEFINED,
    ) -> None: ...

    async def remove_reaction(
        self,
        emoji: str | emojis_.Emoji,
        emoji_id: undefined.UndefinedOr[snowflakes.SnowflakeishOr[emojis_.CustomEmoji]] = undefined.UNDEFINED,
        *,
        user: undefined.UndefinedOr[snowflakes.SnowflakeishOr[users_.PartialUser]] = undefined.UNDEFINED,
    ) -> None:
        """Remove a reaction from this message."""
        if isinstance(user, undefined.UndefinedType):
            await self.app.rest.delete_my_reaction(
                channel=self.channel_id, message=self.id, emoji=emoji, emoji_id=emoji_id
            )
        else:
            await self.app.rest.delete_reaction(
                channel=self.channel_id, message=self.id, emoji=emoji, emoji_id=emoji_id, user=user
            )

    @typing.overload
    async def remove_all_reactions(self) -> None: ...

    @typing.overload
    async def remove_all_reactions(self, emoji: str | emojis_.Emoji) -> None: ...

    @typing.overload
    async def remove_all_reactions(
        self, emoji: str, emoji_id: snowflakes.SnowflakeishOr[emojis_.CustomEmoji]
    ) -> None: ...

    async def remove_all_reactions(
        self,
        emoji: undefined.UndefinedOr[str | emojis_.Emoji] = undefined.UNDEFINED,
        emoji_id: undefined.UndefinedOr[snowflakes.SnowflakeishOr[emojis_.CustomEmoji]] = undefined.UNDEFINED,
    ) -> None:
        """Remove all reactions or all reactions for one emoji."""
        if isinstance(emoji, undefined.UndefinedType):
            await self.app.rest.delete_all_reactions(channel=self.channel_id, message=self.id)
        else:
            await self.app.rest.delete_all_reactions_for_emoji(
                channel=self.channel_id, message=self.id, emoji=emoji, emoji_id=emoji_id
            )


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Message(PartialMessage):
    """A fully resolved Discord message."""

    author: users_.User = attrs.field(hash=False, eq=False, repr=True)
    actor: users_.User | None = attrs.field(hash=False, eq=False, repr=False)
    member: guilds.Member | None = attrs.field(hash=False, eq=False, repr=False)
    channel_type: channels_.ChannelType | int | None = attrs.field(hash=False, eq=False, repr=False)
    content: str | None = attrs.field(hash=False, eq=False, repr=False)
    timestamp: datetime.datetime = attrs.field(hash=False, eq=False, repr=False)
    edited_timestamp: datetime.datetime | None = attrs.field(hash=False, eq=False, repr=False)
    is_tts: bool = attrs.field(hash=False, eq=False, repr=False)
    attachments: typing.Sequence[Attachment] = attrs.field(hash=False, eq=False, repr=False)
    embeds: typing.Sequence[embeds_.Embed] = attrs.field(hash=False, eq=False, repr=False)
    poll: polls_.Poll | None = attrs.field(hash=False, eq=False, repr=False)
    reactions: typing.Sequence[Reaction] = attrs.field(hash=False, eq=False, repr=False)
    is_pinned: bool = attrs.field(hash=False, eq=False, repr=False)
    webhook_id: snowflakes.Snowflake | None = attrs.field(hash=False, eq=False, repr=False)
    type: MessageType | int = attrs.field(hash=False, eq=False, repr=False)
    activity: MessageActivity | None = attrs.field(hash=False, eq=False, repr=False)
    application: MessageApplication | None = attrs.field(hash=False, eq=False, repr=False)
    message_reference: MessageReference | None = attrs.field(hash=False, eq=False, repr=False)
    flags: MessageFlag = attrs.field(hash=False, eq=False, repr=True)
    stickers: typing.Sequence[stickers_.PartialSticker] = attrs.field(hash=False, eq=False, repr=False)
    nonce: str | None = attrs.field(hash=False, eq=False, repr=False)
    referenced_message: PartialMessage | None = attrs.field(hash=False, eq=False, repr=False)
    message_snapshots: typing.Sequence[MessageSnapshot] = attrs.field(hash=False, eq=False, repr=False)
    application_id: snowflakes.Snowflake | None = attrs.field(hash=False, eq=False, repr=False)
    components: typing.Sequence[component_models.TopLevelComponentTypesT] = attrs.field(
        hash=False, eq=False, repr=False
    )
    thread: channels_.GuildThreadChannel | None = attrs.field(hash=False, eq=False, repr=False)


@typing.final
class MessageSearchAuthorType(_StrEnum):
    """Author-type filter for guild message searches."""

    USER = "user"
    BOT = "bot"
    WEBHOOK = "webhook"
    NOT_USER = "-user"
    NOT_BOT = "-bot"
    NOT_WEBHOOK = "-webhook"


@typing.final
class MessageSearchHasType(_StrEnum):
    """Content-type filter for guild message searches."""

    IMAGE = "image"
    SOUND = "sound"
    VIDEO = "video"
    FILE = "file"
    STICKER = "sticker"
    EMBED = "embed"
    LINK = "link"
    POLL = "poll"
    SNAPSHOT = "snapshot"
    NOT_IMAGE = "-image"
    NOT_SOUND = "-sound"
    NOT_VIDEO = "-video"
    NOT_FILE = "-file"
    NOT_STICKER = "-sticker"
    NOT_EMBED = "-embed"
    NOT_LINK = "-link"
    NOT_POLL = "-poll"
    NOT_SNAPSHOT = "-snapshot"


@typing.final
class MessageSearchEmbedType(_StrEnum):
    """Embed-type filter for guild message searches."""

    IMAGE = "image"
    VIDEO = "video"
    GIF = "gif"
    SOUND = "sound"
    ARTICLE = "article"


@typing.final
class MessageSearchSortMode(_StrEnum):
    """Sorting algorithm for guild message searches."""

    TIMESTAMP = "timestamp"
    RELEVANCE = "relevance"


@typing.final
class MessageSearchSortOrder(_StrEnum):
    """Sort direction for guild message searches."""

    ASCENDING = "asc"
    DESCENDING = "desc"


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MessageSearchResult:
    """Result payload returned by a guild message search."""

    doing_deep_historical_index: bool = attrs.field(repr=True)
    documents_indexed: int | None = attrs.field(repr=False)
    total_results: int = attrs.field(repr=True)
    messages: typing.Sequence[Message] = attrs.field(repr=False)
    threads: typing.Sequence[channels_.GuildThreadChannel] = attrs.field(repr=False)
    members: typing.Sequence[channels_.ThreadMember] = attrs.field(repr=False)
