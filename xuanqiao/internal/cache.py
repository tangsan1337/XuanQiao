# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Cache view adapters and compact cached entity data records."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "BaseData",
    "Cache3DMappingView",
    "CacheMappingView",
    "EmptyCacheView",
    "GuildRecord",
    "InviteData",
    "KeyT",
    "KnownCustomEmojiData",
    "MemberData",
    "MemberPresenceData",
    "MessageData",
    "RefCell",
    "RichActivityData",
    "ValueT",
    "VoiceStateData",
    "copy_guild_channel",
    "unwrap_ref_cell",
)

import abc
import copy
import typing

import attrs
import typing_extensions

from xuanqiao import embeds as embeds_
from xuanqiao import emojis
from xuanqiao import guilds
from xuanqiao import invites
from xuanqiao import messages
from xuanqiao import presences
from xuanqiao import snowflakes
from xuanqiao import stickers as stickers_
from xuanqiao import undefined
from xuanqiao import voices
from xuanqiao.api import cache
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import collections

if typing.TYPE_CHECKING:
    import datetime
    from typing import Self

    from xuanqiao._typing_facade import applications
    from xuanqiao._typing_facade import base_interactions
    from xuanqiao._typing_facade import channels_
    from xuanqiao._typing_facade import components_
    from xuanqiao._typing_facade import polls_
    from xuanqiao._typing_facade import scheduled_events_
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users_

ChannelT = typing.TypeVar("ChannelT", bound="channels_.PermissibleGuildChannel")
KeyT = typing.TypeVar("KeyT", bound=typing.Hashable)
ValueT = typing.TypeVar("ValueT")
_DataT = typing.TypeVar("_DataT")


class CacheMappingView(cache.CacheView[KeyT, ValueT]):
    """Read-only cache view over a mapping, copying or building returned values."""

    __slots__: typing.Sequence[str] = ("_builder", "_data")

    _builder: typing.Callable[[object], ValueT] | None
    _data: typing.Mapping[KeyT, object]

    @typing.overload
    def __init__(self, items: typing.Mapping[KeyT, ValueT]) -> None: ...

    @typing.overload
    def __init__(self, items: typing.Mapping[KeyT, _DataT], *, builder: typing.Callable[[_DataT], ValueT]) -> None: ...

    def __init__(
        self,
        items: typing.Mapping[KeyT, ValueT] | typing.Mapping[KeyT, _DataT],
        *,
        builder: typing.Callable[[_DataT], ValueT] | None = None,
    ) -> None:
        self._builder = typing.cast("typing.Callable[[object], ValueT] | None", builder)
        self._data = items

    @staticmethod
    def _copy(value: ValueT) -> ValueT:
        return copy.copy(value)

    @typing_extensions.override
    def __contains__(self, key: object) -> bool:
        return key in self._data

    @typing_extensions.override
    def __getitem__(self, key: KeyT) -> ValueT:
        entry = self._data[key]
        if self._builder is not None:
            return self._builder(entry)
        return self._copy(typing.cast("ValueT", entry))

    @typing_extensions.override
    def __iter__(self) -> typing.Iterator[KeyT]:
        return iter(self._data)

    @typing_extensions.override
    def __len__(self) -> int:
        return len(self._data)

    @typing.overload
    def get_item_at(self, index: int, /) -> ValueT: ...

    @typing.overload
    def get_item_at(self, index: slice[int | None, int | None, int | None], /) -> typing.Sequence[ValueT]: ...

    @typing_extensions.override
    def get_item_at(
        self, index: slice[int | None, int | None, int | None] | int, /
    ) -> ValueT | typing.Sequence[ValueT]:
        return collections.get_index_or_slice(self, index)


class EmptyCacheView(cache.CacheView[KeyT, ValueT]):
    """Cache view that contains no entries."""

    __slots__: typing.Sequence[str] = ()

    @typing_extensions.override
    def __contains__(self, _: object) -> typing.Literal[False]:
        return False

    @typing_extensions.override
    def __getitem__(self, key: KeyT) -> typing.NoReturn:
        raise KeyError(key)

    @typing_extensions.override
    def __iter__(self) -> typing.Iterator[KeyT]:
        yield from ()

    @typing_extensions.override
    def __len__(self) -> typing.Literal[0]:
        return 0

    @typing_extensions.override
    def get_item_at(self, index: slice[int | None, int | None, int | None] | int) -> typing.NoReturn:
        raise IndexError(index)


@attrs_extensions.with_copy
@attrs.define(repr=False, weakref_slot=False)
class GuildRecord:
    """Internal per-guild cache index and entity containers."""

    is_available: bool | None = attrs.field(default=None)
    guild: guilds.GatewayGuild | None = attrs.field(default=None)
    channels: typing.MutableSet[snowflakes.Snowflake] | None = attrs.field(default=None)
    threads: typing.MutableSet[snowflakes.Snowflake] | None = attrs.field(default=None)
    emojis: typing.MutableSet[snowflakes.Snowflake] | None = attrs.field(default=None)
    stickers: typing.MutableSet[snowflakes.Snowflake] | None = attrs.field(default=None)
    invites: typing.MutableSequence[str] | None = attrs.field(default=None)
    members: collections.ExtendedMutableMapping[snowflakes.Snowflake, RefCell[MemberData]] | None = attrs.field(
        default=None
    )
    presences: collections.ExtendedMutableMapping[snowflakes.Snowflake, MemberPresenceData] | None = attrs.field(
        default=None
    )
    roles: typing.MutableSet[snowflakes.Snowflake] | None = attrs.field(default=None)
    voice_states: collections.ExtendedMutableMapping[snowflakes.Snowflake, VoiceStateData] | None = attrs.field(
        default=None
    )

    def empty(self) -> bool:
        """Return whether this record holds no cached entities."""
        return not any(
            (
                self.channels,
                self.emojis,
                self.guild,
                self.invites,
                self.members,
                self.presences,
                self.roles,
                self.stickers,
                self.threads,
                self.voice_states,
            )
        )


class BaseData(abc.ABC, typing.Generic[ValueT]):
    """Base converter between cache records and public model entities."""

    __slots__: typing.Sequence[str] = ()

    @abc.abstractmethod
    def build_entity(self, app: traits.RESTAware, /) -> ValueT:
        """Construct a public entity from this cached representation."""

    @classmethod
    @abc.abstractmethod
    def build_from_entity(cls, entity: ValueT, /) -> Self:
        """Create a cache record from a public entity."""


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=False, weakref_slot=False)
class InviteData(BaseData[invites.InviteWithMetadata]):
    """Cached invite fields and entity conversion."""

    code: str = attrs.field()
    type: invites.InviteType | int = attrs.field()
    guild_id: snowflakes.Snowflake | None = attrs.field()
    channel_id: snowflakes.Snowflake | None = attrs.field()
    inviter: RefCell[users_.User] | None = attrs.field()
    target_type: invites.TargetType | int | None = attrs.field()
    target_user: RefCell[users_.User] | None = attrs.field()
    target_application: applications.InviteApplication | None = attrs.field()
    guild_scheduled_event: scheduled_events_.ScheduledEvent | None = attrs.field()
    flags: invites.InviteFlags = attrs.field()
    roles: tuple[invites.InviteRole, ...] = attrs.field()
    role_ids: tuple[snowflakes.Snowflake, ...] = attrs.field()
    uses: int = attrs.field()
    max_uses: int | None = attrs.field()
    max_age: datetime.timedelta | None = attrs.field()
    is_temporary: bool = attrs.field()
    created_at: datetime.datetime = attrs.field()

    @typing_extensions.override
    def build_entity(self, app: traits.RESTAware, /) -> invites.InviteWithMetadata:
        return invites.InviteWithMetadata(
            code=self.code,
            type=self.type,
            guild_id=self.guild_id,
            channel_id=self.channel_id,
            target_type=self.target_type,
            target_application=self.target_application,
            guild_scheduled_event=copy.copy(self.guild_scheduled_event) if self.guild_scheduled_event else None,
            flags=self.flags,
            roles=tuple(map(copy.copy, self.roles)),
            role_ids=self.role_ids,
            uses=self.uses,
            max_uses=self.max_uses,
            max_age=self.max_age,
            is_temporary=self.is_temporary,
            created_at=self.created_at,
            approximate_member_count=None,
            approximate_active_member_count=None,
            channel=None,
            guild=None,
            app=app,
            inviter=self.inviter.copy() if self.inviter else None,
            target_user=self.target_user.copy() if self.target_user else None,
            expires_at=self.created_at + self.max_age if self.max_age else None,
        )

    @classmethod
    @typing_extensions.override
    def build_from_entity(
        cls,
        invite: invites.InviteWithMetadata,
        /,
        *,
        inviter: RefCell[users_.User] | None = None,
        target_user: RefCell[users_.User] | None = None,
    ) -> InviteData:
        if not inviter and invite.inviter:
            inviter = RefCell(copy.copy(invite.inviter))
        if not target_user and invite.target_user:
            target_user = RefCell(copy.copy(invite.target_user))
        return cls(
            code=invite.code,
            type=invite.type,
            guild_id=invite.guild_id,
            channel_id=invite.channel_id,
            target_type=invite.target_type,
            target_application=invite.target_application,
            guild_scheduled_event=copy.copy(invite.guild_scheduled_event) if invite.guild_scheduled_event else None,
            flags=invite.flags,
            roles=tuple(map(copy.copy, invite.roles)),
            role_ids=tuple(invite.role_ids),
            uses=invite.uses,
            max_uses=invite.max_uses,
            max_age=invite.max_age,
            is_temporary=invite.is_temporary,
            created_at=invite.created_at,
            inviter=inviter,
            target_user=target_user,
        )


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=False, weakref_slot=False)
class MemberData(BaseData[guilds.Member]):
    """Cached member fields and entity conversion."""

    user: RefCell[users_.User] = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    nickname: str | None = attrs.field()
    guild_avatar_decoration: users_.AvatarDecoration | None = attrs.field()
    guild_avatar_hash: str | None = attrs.field()
    guild_banner_hash: str | None = attrs.field()
    role_ids: tuple[snowflakes.Snowflake, ...] = attrs.field()
    joined_at: datetime.datetime | None = attrs.field()
    premium_since: datetime.datetime | None = attrs.field()
    is_deaf: undefined.UndefinedOr[bool] = attrs.field()
    is_mute: undefined.UndefinedOr[bool] = attrs.field()
    is_pending: undefined.UndefinedOr[bool] = attrs.field()
    raw_communication_disabled_until: datetime.datetime | None = attrs.field()
    guild_flags: guilds.GuildMemberFlags | int = attrs.field()
    has_been_deleted: bool = attrs.field(default=False, init=False)

    @classmethod
    @typing_extensions.override
    def build_from_entity(cls, member: guilds.Member, /, *, user: RefCell[users_.User] | None = None) -> MemberData:
        return cls(
            guild_id=member.guild_id,
            nickname=member.nickname,
            joined_at=member.joined_at,
            premium_since=member.premium_since,
            guild_avatar_decoration=member.guild_avatar_decoration,
            guild_avatar_hash=member.guild_avatar_hash,
            guild_banner_hash=member.guild_banner_hash,
            is_deaf=member.is_deaf,
            is_mute=member.is_mute,
            is_pending=member.is_pending,
            user=user or RefCell(copy.copy(member.user)),
            raw_communication_disabled_until=member.raw_communication_disabled_until,
            guild_flags=member.guild_flags,
            role_ids=tuple(member.role_ids),
        )

    def matches_entity(self, member: guilds.Member, *, user: RefCell[users_.User] | None = None) -> bool:
        """Return whether this cached record already holds the given member's state."""
        if user is not None and self.user is not user:
            return False
        return (
            self.guild_id == member.guild_id
            and self.nickname == member.nickname
            and self.joined_at == member.joined_at
            and self.premium_since == member.premium_since
            and self.guild_avatar_decoration == member.guild_avatar_decoration
            and self.guild_avatar_hash == member.guild_avatar_hash
            and self.guild_banner_hash == member.guild_banner_hash
            and self.is_deaf == member.is_deaf
            and self.is_mute == member.is_mute
            and self.is_pending == member.is_pending
            and self.raw_communication_disabled_until == member.raw_communication_disabled_until
            and self.guild_flags == member.guild_flags
            and self.role_ids == tuple(member.role_ids)
        )

    @typing_extensions.override
    def build_entity(self, _: traits.RESTAware, /) -> guilds.Member:
        return guilds.Member(
            guild_id=self.guild_id,
            nickname=self.nickname,
            role_ids=self.role_ids,
            joined_at=self.joined_at,
            guild_avatar_decoration=self.guild_avatar_decoration,
            guild_avatar_hash=self.guild_avatar_hash,
            guild_banner_hash=self.guild_banner_hash,
            premium_since=self.premium_since,
            is_deaf=self.is_deaf,
            is_mute=self.is_mute,
            is_pending=self.is_pending,
            raw_communication_disabled_until=self.raw_communication_disabled_until,
            user=self.user.copy(),
            guild_flags=self.guild_flags,
        )


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=False, weakref_slot=False)
class KnownCustomEmojiData(BaseData[emojis.KnownCustomEmoji]):
    """Cached custom emoji fields and entity conversion."""

    id: snowflakes.Snowflake = attrs.field()
    name: str = attrs.field()
    is_animated: bool = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    role_ids: tuple[snowflakes.Snowflake, ...] = attrs.field()
    user: RefCell[users_.User] | None = attrs.field()
    is_colons_required: bool = attrs.field()
    is_managed: bool = attrs.field()
    is_available: bool = attrs.field()

    @classmethod
    @typing_extensions.override
    def build_from_entity(
        cls, emoji: emojis.KnownCustomEmoji, /, *, user: RefCell[users_.User] | None = None
    ) -> KnownCustomEmojiData:
        if not user and emoji.user:
            user = RefCell(copy.copy(emoji.user))
        assert emoji.guild_id is not None
        return cls(
            id=emoji.id,
            name=emoji.name,
            is_animated=emoji.is_animated,
            guild_id=emoji.guild_id,
            is_colons_required=emoji.is_colons_required,
            is_managed=emoji.is_managed,
            is_available=emoji.is_available,
            user=user,
            role_ids=tuple(emoji.role_ids),
        )

    @typing_extensions.override
    def build_entity(self, app: traits.RESTAware, /) -> emojis.KnownCustomEmoji:
        return emojis.KnownCustomEmoji(
            id=self.id,
            name=self.name,
            is_animated=self.is_animated,
            guild_id=self.guild_id,
            role_ids=self.role_ids,
            is_colons_required=self.is_colons_required,
            is_managed=self.is_managed,
            is_available=self.is_available,
            app=app,
            user=self.user.copy() if self.user else None,
        )


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=False, weakref_slot=False)
class GuildStickerData(BaseData[stickers_.GuildSticker]):
    """Cached guild sticker fields and entity conversion."""

    id: snowflakes.Snowflake = attrs.field()
    name: str = attrs.field()
    description: str | None = attrs.field()
    tag: str = attrs.field()
    format_type: stickers_.StickerFormatType | int = attrs.field()
    is_available: bool = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    user: RefCell[users_.User] | None = attrs.field()

    @classmethod
    @typing_extensions.override
    def build_from_entity(
        cls, sticker: stickers_.GuildSticker, /, *, user: RefCell[users_.User] | None = None
    ) -> GuildStickerData:
        if not user and sticker.user:
            user = RefCell(copy.copy(sticker.user))
        return cls(
            id=sticker.id,
            name=sticker.name,
            description=sticker.description,
            guild_id=sticker.guild_id,
            tag=sticker.tag,
            is_available=sticker.is_available,
            format_type=sticker.format_type,
            user=user,
        )

    @typing_extensions.override
    def build_entity(self, app: traits.RESTAware, /) -> stickers_.GuildSticker:
        del app
        return stickers_.GuildSticker(
            id=self.id,
            name=self.name,
            description=self.description,
            guild_id=self.guild_id,
            tag=self.tag,
            is_available=self.is_available,
            format_type=self.format_type,
            user=self.user.copy() if self.user else None,
        )


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=False, weakref_slot=False)
class RichActivityData(BaseData[presences.RichActivity]):
    """Cached rich activity fields and entity conversion."""

    name: str = attrs.field()
    url: str | None = attrs.field()
    type: presences.ActivityType | int = attrs.field()
    created_at: datetime.datetime = attrs.field()
    timestamps: presences.ActivityTimestamps | None = attrs.field()
    application_id: snowflakes.Snowflake | None = attrs.field()
    details: str | None = attrs.field()
    state: str | None = attrs.field()
    emoji: RefCell[emojis.CustomEmoji] | str | None = attrs.field()
    party: presences.ActivityParty | None = attrs.field()
    assets: presences.ActivityAssets | None = attrs.field()
    secrets: presences.ActivitySecret | None = attrs.field()
    is_instance: bool | None = attrs.field()
    flags: presences.ActivityFlag | None = attrs.field()
    buttons: tuple[str, ...] = attrs.field()

    @classmethod
    @typing_extensions.override
    def build_from_entity(
        cls, activity: presences.RichActivity, /, *, emoji: RefCell[emojis.CustomEmoji] | str | None = None
    ) -> RichActivityData:
        if emoji:
            pass
        elif isinstance(activity.emoji, emojis.CustomEmoji):
            emoji = RefCell(copy.copy(activity.emoji))
        elif activity.emoji:
            emoji = activity.emoji.name
        timestamps = copy.copy(activity.timestamps) if activity.timestamps is not None else None
        party = copy.copy(activity.party) if activity.party is not None else None
        assets = copy.copy(activity.assets) if activity.assets is not None else None
        secrets = copy.copy(activity.secrets) if activity.secrets is not None else None
        return cls(
            name=activity.name,
            url=activity.url,
            type=activity.type,
            created_at=activity.created_at,
            application_id=activity.application_id,
            details=activity.details,
            state=activity.state,
            is_instance=activity.is_instance,
            flags=activity.flags,
            emoji=emoji,
            timestamps=timestamps,
            party=party,
            assets=assets,
            secrets=secrets,
            buttons=tuple(activity.buttons),
        )

    @typing_extensions.override
    def build_entity(self, _: traits.RESTAware, /) -> presences.RichActivity:
        emoji: emojis.Emoji | None = None
        if isinstance(self.emoji, RefCell):
            emoji = self.emoji.copy()
        elif self.emoji is not None:
            emoji = emojis.UnicodeEmoji(self.emoji)
        return presences.RichActivity(
            name=self.name,
            url=self.url,
            type=self.type,
            created_at=self.created_at,
            application_id=self.application_id,
            details=self.details,
            is_instance=self.is_instance,
            flags=self.flags,
            state=self.state,
            timestamps=copy.copy(self.timestamps) if self.timestamps is not None else None,
            party=copy.copy(self.party) if self.party is not None else None,
            assets=copy.copy(self.assets) if self.assets is not None else None,
            secrets=copy.copy(self.secrets) if self.secrets is not None else None,
            emoji=emoji,
            buttons=self.buttons,
        )


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=False, weakref_slot=False)
class MemberPresenceData(BaseData[presences.MemberPresence]):
    """Cached member presence fields and entity conversion."""

    user_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    visible_status: presences.Status | str = attrs.field()
    activities: tuple[RichActivityData, ...] = attrs.field()
    client_status: presences.ClientStatus = attrs.field()

    @classmethod
    @typing_extensions.override
    def build_from_entity(cls, presence: presences.MemberPresence, /) -> MemberPresenceData:
        return cls(
            user_id=presence.user_id,
            guild_id=presence.guild_id,
            visible_status=presence.visible_status,
            activities=tuple(RichActivityData.build_from_entity(activity) for activity in presence.activities),
            client_status=copy.copy(presence.client_status),
        )

    @typing_extensions.override
    def build_entity(self, app: traits.RESTAware, /) -> presences.MemberPresence:
        return presences.MemberPresence(
            user_id=self.user_id,
            guild_id=self.guild_id,
            visible_status=self.visible_status,
            app=app,
            activities=[activity.build_entity(app) for activity in self.activities],
            client_status=copy.copy(self.client_status),
        )


def _copy_embed(embed: embeds_.Embed) -> embeds_.Embed:
    if type(embed) is embeds_.Embed:
        return embed.copy_received()
    fields = embed.fields
    components = embed.components
    return embeds_.Embed.from_received_embed(
        title=embed.title,
        description=embed.description,
        url=embed.url,
        color=embed.color,
        timestamp=embed.timestamp,
        image=copy.copy(embed.image) if embed.image else None,
        thumbnail=copy.copy(embed.thumbnail) if embed.thumbnail else None,
        video=copy.copy(embed.video) if embed.video else None,
        author=copy.copy(embed.author) if embed.author else None,
        provider=copy.copy(embed.provider) if embed.provider else None,
        footer=copy.copy(embed.footer) if embed.footer else None,
        fields=[copy.copy(field) for field in fields],
        flags=embed.flags,
        embed_type=embed.type,
        components=[copy.copy(component) for component in components] or None,
    )


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=False, weakref_slot=False)
class MessageData(BaseData[messages.Message]):
    """Cached message fields and incremental update support."""

    id: snowflakes.Snowflake = attrs.field()
    channel_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake | None = attrs.field()
    channel_type: channels_.ChannelType | int | None = attrs.field()
    author: RefCell[users_.User] = attrs.field()
    actor: RefCell[users_.User] | None = attrs.field()
    member: RefCell[MemberData] | None = attrs.field()
    content: str | None = attrs.field()
    timestamp: datetime.datetime = attrs.field()
    edited_timestamp: datetime.datetime | None = attrs.field()
    is_tts: bool = attrs.field()
    user_mentions: undefined.UndefinedOr[typing.Mapping[snowflakes.Snowflake, RefCell[users_.User]]] = attrs.field()
    role_mention_ids: undefined.UndefinedOr[tuple[snowflakes.Snowflake, ...]] = attrs.field()
    channel_mentions: undefined.UndefinedOr[typing.Mapping[snowflakes.Snowflake, channels_.PartialChannel]] = (
        attrs.field()
    )
    mentions_everyone: undefined.UndefinedOr[bool] = attrs.field()
    attachments: tuple[messages.Attachment, ...] = attrs.field()
    embeds: tuple[embeds_.Embed, ...] = attrs.field()
    reactions: tuple[messages.Reaction, ...] = attrs.field()
    poll: polls_.Poll | None = attrs.field()
    is_pinned: bool = attrs.field()
    webhook_id: snowflakes.Snowflake | None = attrs.field()
    type: messages.MessageType | int = attrs.field()
    activity: messages.MessageActivity | None = attrs.field()
    application: messages.MessageApplication | None = attrs.field()
    message_reference: messages.MessageReference | None = attrs.field()
    flags: messages.MessageFlag = attrs.field()
    stickers: tuple[stickers_.PartialSticker, ...] = attrs.field()
    nonce: str | None = attrs.field()
    referenced_message: RefCell[MessageData] | None = attrs.field()
    message_snapshots: tuple[messages.MessageSnapshot, ...] = attrs.field()
    application_id: snowflakes.Snowflake | None = attrs.field()
    components: tuple[components_.TopLevelComponentTypesT, ...] = attrs.field()
    thread: channels_.GuildThreadChannel | None = attrs.field()
    interaction_metadata: base_interactions.PartialInteractionMetadata | None = attrs.field()

    @classmethod
    @typing_extensions.override
    def build_from_entity(
        cls,
        message: messages.Message,
        /,
        *,
        author: RefCell[users_.User] | None = None,
        actor: RefCell[users_.User] | None = None,
        member: RefCell[MemberData] | None = None,
        user_mentions: undefined.UndefinedOr[
            typing.Mapping[snowflakes.Snowflake, RefCell[users_.User]]
        ] = undefined.UNDEFINED,
        referenced_message: RefCell[MessageData] | None = None,
    ) -> MessageData:
        if not actor and message.actor:
            actor = RefCell(copy.copy(message.actor))
        if not member and message.member:
            member = RefCell(MemberData.build_from_entity(message.member))
        if user_mentions is undefined.UNDEFINED and not isinstance(message.user_mentions, undefined.UndefinedType):
            raw_user_mentions = message.user_mentions
            user_mentions = (
                {user_id: RefCell(copy.copy(user)) for user_id, user in raw_user_mentions.items()}
                if raw_user_mentions
                else {}
            )
        raw_channel_mentions = message.channel_mentions
        if isinstance(raw_channel_mentions, undefined.UndefinedType):
            channel_mentions: undefined.UndefinedOr[typing.Mapping[snowflakes.Snowflake, channels_.PartialChannel]] = (
                undefined.UNDEFINED
            )
        elif raw_channel_mentions:
            channel_mentions = {channel_id: copy.copy(channel) for channel_id, channel in raw_channel_mentions.items()}
        else:
            channel_mentions = {}
        raw_role_mention_ids = message.role_mention_ids
        if isinstance(raw_role_mention_ids, undefined.UndefinedType):
            role_mention_ids: undefined.UndefinedOr[tuple[snowflakes.Snowflake, ...]] = undefined.UNDEFINED
        elif raw_role_mention_ids:
            role_mention_ids = tuple(raw_role_mention_ids)
        else:
            role_mention_ids = ()
        return cls(
            id=message.id,
            channel_id=message.channel_id,
            guild_id=message.guild_id,
            channel_type=message.channel_type,
            author=author or RefCell(copy.copy(message.author)),
            actor=actor,
            member=member,
            content=message.content,
            timestamp=message.timestamp,
            edited_timestamp=message.edited_timestamp,
            is_tts=message.is_tts,
            user_mentions=user_mentions,
            channel_mentions=channel_mentions,
            role_mention_ids=role_mention_ids,
            mentions_everyone=message.mentions_everyone,
            attachments=tuple(map(copy.copy, message.attachments)) if message.attachments else (),
            embeds=tuple(map(_copy_embed, message.embeds)) if message.embeds else (),
            poll=message.poll,
            reactions=tuple(map(copy.copy, message.reactions)) if message.reactions else (),
            is_pinned=message.is_pinned,
            webhook_id=message.webhook_id,
            type=message.type,
            activity=copy.copy(message.activity) if message.activity else None,
            application=copy.copy(message.application) if message.application else None,
            message_reference=copy.copy(message.message_reference) if message.message_reference else None,
            flags=message.flags,
            stickers=tuple(map(copy.copy, message.stickers)) if message.stickers else (),
            nonce=message.nonce,
            referenced_message=referenced_message,
            message_snapshots=tuple(map(copy.copy, message.message_snapshots)) if message.message_snapshots else (),
            application_id=message.application_id,
            components=tuple(message.components),
            thread=message.thread,
            interaction_metadata=message.interaction_metadata,
        )

    @typing_extensions.override
    def build_entity(self, app: traits.RESTAware, /) -> messages.Message:
        channel_mentions: undefined.UndefinedOr[typing.Mapping[snowflakes.Snowflake, channels_.PartialChannel]] = (
            {channel_id: copy.copy(channel) for channel_id, channel in self.channel_mentions.items()}
            if not isinstance(self.channel_mentions, undefined.UndefinedType)
            else undefined.UNDEFINED
        )
        user_mentions: undefined.UndefinedOr[typing.Mapping[snowflakes.Snowflake, users_.User]] = (
            {user_id: user.copy() for user_id, user in self.user_mentions.items()}
            if not isinstance(self.user_mentions, undefined.UndefinedType)
            else undefined.UNDEFINED
        )
        return messages.Message(
            id=self.id,
            app=app,
            channel_id=self.channel_id,
            guild_id=self.guild_id,
            channel_type=self.channel_type,
            author=self.author.copy(),
            actor=self.actor.copy() if self.actor else None,
            member=self.member.object.build_entity(app) if self.member else None,
            content=self.content,
            timestamp=self.timestamp,
            edited_timestamp=self.edited_timestamp,
            is_tts=self.is_tts,
            user_mentions=user_mentions,
            channel_mentions=channel_mentions,
            role_mention_ids=copy.copy(self.role_mention_ids),
            mentions_everyone=self.mentions_everyone,
            attachments=tuple(map(copy.copy, self.attachments)),
            embeds=tuple(map(_copy_embed, self.embeds)),
            poll=self.poll,
            reactions=tuple(map(copy.copy, self.reactions)),
            is_pinned=self.is_pinned,
            webhook_id=self.webhook_id,
            type=self.type,
            activity=copy.copy(self.activity) if self.activity else None,
            application=copy.copy(self.application) if self.application else None,
            message_reference=copy.copy(self.message_reference) if self.message_reference else None,
            flags=self.flags,
            stickers=tuple(map(copy.copy, self.stickers)),
            nonce=self.nonce,
            referenced_message=self.referenced_message.object.build_entity(app) if self.referenced_message else None,
            message_snapshots=self.message_snapshots,
            application_id=self.application_id,
            components=self.components,
            thread=self.thread,
            interaction_metadata=self.interaction_metadata,
        )

    def update(
        self,
        message: messages.PartialMessage,
        /,
        *,
        user_mentions: undefined.UndefinedOr[
            typing.Mapping[snowflakes.Snowflake, RefCell[users_.User]]
        ] = undefined.UNDEFINED,
    ) -> None:
        """Apply defined fields from a partial message update."""
        if not isinstance(message.content, undefined.UndefinedType):
            self.content = message.content
        if not isinstance(message.edited_timestamp, undefined.UndefinedType):
            self.edited_timestamp = message.edited_timestamp
        if not isinstance(message.is_pinned, undefined.UndefinedType):
            self.is_pinned = message.is_pinned
        if not isinstance(message.attachments, undefined.UndefinedType):
            self.attachments = tuple(map(copy.copy, message.attachments))
        if not isinstance(message.embeds, undefined.UndefinedType):
            self.embeds = tuple(map(_copy_embed, message.embeds))
        if not isinstance(message.components, undefined.UndefinedType):
            self.components = tuple(message.components)
        if not isinstance(user_mentions, undefined.UndefinedType):
            self.user_mentions = user_mentions
        elif not isinstance(message.user_mentions, undefined.UndefinedType):
            self.user_mentions = {user_id: RefCell(copy.copy(user)) for user_id, user in message.user_mentions.items()}
        if not isinstance(message.role_mention_ids, undefined.UndefinedType):
            self.role_mention_ids = tuple(message.role_mention_ids)
        if not isinstance(message.channel_mentions, undefined.UndefinedType):
            self.channel_mentions = {
                channel_id: copy.copy(channel) for channel_id, channel in message.channel_mentions.items()
            }
        if not isinstance(message.mentions_everyone, undefined.UndefinedType):
            self.mentions_everyone = message.mentions_everyone


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=False, weakref_slot=False)
class VoiceStateData(BaseData[voices.VoiceState]):
    """Cached voice state fields and entity conversion."""

    channel_id: snowflakes.Snowflake | None = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    user_id: snowflakes.Snowflake = attrs.field()
    is_guild_deafened: bool = attrs.field()
    is_guild_muted: bool = attrs.field()
    is_self_deafened: bool = attrs.field()
    is_self_muted: bool = attrs.field()
    is_streaming: bool = attrs.field()
    is_suppressed: bool = attrs.field()
    is_video_enabled: bool = attrs.field()
    member: RefCell[MemberData] | None = attrs.field()
    session_id: str = attrs.field()
    requested_to_speak_at: datetime.datetime | None = attrs.field()

    @typing_extensions.override
    def build_entity(self, app: traits.RESTAware, /) -> voices.VoiceState:
        member = self.member.object.build_entity(app) if self.member else None
        return voices.VoiceState(
            app=app,
            channel_id=self.channel_id,
            guild_id=self.guild_id,
            is_guild_deafened=self.is_guild_deafened,
            is_guild_muted=self.is_guild_muted,
            is_self_deafened=self.is_self_deafened,
            is_self_muted=self.is_self_muted,
            is_streaming=self.is_streaming,
            is_suppressed=self.is_suppressed,
            is_video_enabled=self.is_video_enabled,
            user_id=self.user_id,
            session_id=self.session_id,
            member=member,
            requested_to_speak_at=self.requested_to_speak_at,
        )

    @classmethod
    @typing_extensions.override
    def build_from_entity(
        cls, voice_state: voices.VoiceState, /, *, member: RefCell[MemberData] | None = None
    ) -> VoiceStateData:
        return cls(
            channel_id=voice_state.channel_id,
            guild_id=voice_state.guild_id,
            user_id=voice_state.user_id,
            is_self_deafened=voice_state.is_self_deafened,
            is_self_muted=voice_state.is_self_muted,
            is_guild_deafened=voice_state.is_guild_deafened,
            is_guild_muted=voice_state.is_guild_muted,
            is_streaming=voice_state.is_streaming,
            is_suppressed=voice_state.is_suppressed,
            is_video_enabled=voice_state.is_video_enabled,
            member=member,
            session_id=voice_state.session_id,
            requested_to_speak_at=voice_state.requested_to_speak_at,
        )


@attrs_extensions.with_copy
@attrs.define(repr=True, weakref_slot=True)
class Cell(typing.Generic[ValueT]):
    """Simple mutable reference cell."""

    object: ValueT = attrs.field(repr=True)

    def copy(self) -> ValueT:
        """Return a shallow copy of the contained object."""
        return copy.copy(self.object)


@attrs_extensions.with_copy
@attrs.define(repr=False, weakref_slot=False)
class RefCell(typing.Generic[ValueT]):
    """Reference-counted cell used by cache records."""

    object: ValueT = attrs.field(repr=True)
    ref_count: int = attrs.field(default=0, kw_only=True)

    def copy(self) -> ValueT:
        """Return a shallow copy of the contained object."""
        return copy.copy(self.object)


def unwrap_ref_cell(cell: RefCell[ValueT]) -> ValueT:
    """Return a shallow copy of the value inside a :class:`RefCell`."""
    return cell.copy()


def copy_guild_channel(channel: ChannelT) -> ChannelT:
    """Shallow-copy a guild channel and its permission overwrite mapping."""
    channel = copy.copy(channel)
    channel.permission_overwrites = {
        sf: copy.copy(overwrite) for sf, overwrite in channel.permission_overwrites.items()
    }
    return channel


class Cache3DMappingView(CacheMappingView[snowflakes.Snowflake, cache.CacheView[KeyT, ValueT]]):
    """Nested cache view preserving inner cache views without copying them."""

    __slots__: typing.Sequence[str] = ()

    @staticmethod
    @typing_extensions.override
    def _copy(value: cache.CacheView[KeyT, ValueT]) -> cache.CacheView[KeyT, ValueT]:
        return value
