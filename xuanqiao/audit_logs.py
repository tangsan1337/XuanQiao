# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Guild audit log, change and entry-info models."""

# mypy: disable-error-code="override"

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "AuditLog",
    "AuditLogChange",
    "AuditLogChangeKey",
    "AuditLogEntry",
    "AuditLogEventType",
    "BaseAuditLogEntryInfo",
    "ChannelOverwriteEntryInfo",
    "ChannelPositionUpdateEntryInfo",
    "MemberDisconnectEntryInfo",
    "MemberMoveEntryInfo",
    "MemberPruneEntryInfo",
    "MessageBulkDeleteEntryInfo",
    "MessageDeleteEntryInfo",
    "MessagePinEntryInfo",
    "RolePositionUpdateEntryInfo",
    "VoiceChannelStatusCreateEntryInfo",
    "VoiceChannelStatusDeleteEntryInfo",
)

import enum
import typing

import attrs

from xuanqiao import channels
from xuanqiao import snowflakes
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import collections

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import auto_mod
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import messages
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users_
    from xuanqiao._typing_facade import webhooks_

    _SliceType = slice[int | None, int | None, int | None]
else:
    _SliceType = slice


class _AuditLogChangeKeyMeta(enum.EnumMeta):
    """Pass through unknown change keys as raw strings."""

    @typing.overload
    def __call__(cls, value: object, names: None = None) -> AuditLogChangeKey: ...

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
    ) -> AuditLogChangeKey | type[enum.Enum]:
        try:
            if names is None:
                result = super().__call__(value, *args, **kwargs)  # type: ignore[call-overload]
            else:
                result = super().__call__(value, names, *args, **kwargs)  # type: ignore[call-overload]
        except ValueError:
            if names is not None or args or kwargs:
                raise
            return typing.cast("AuditLogChangeKey", value)
        return typing.cast("AuditLogChangeKey | type[enum.Enum]", result)


@typing.final
class AuditLogChangeKey(str, enum.Enum, metaclass=_AuditLogChangeKeyMeta):  # noqa: UP042
    """Known keys used in audit log change objects."""

    def __str__(self) -> str:
        return str(self.value)

    def __format__(self, format_spec: str) -> str:
        return str.__format__(str(self), format_spec)

    NAME = "name"
    DESCRIPTION = "description"
    ICON_HASH = "icon_hash"
    SPLASH_HASH = "splash_hash"
    DISCOVERY_SPLASH_HASH = "discovery_splash_hash"
    BANNER_HASH = "banner_hash"
    OWNER_ID = "owner_id"
    REGION = "region"
    PREFERRED_LOCALE = "preferred_locale"
    RTC_REGION = "rtc_region"
    AFK_CHANNEL_ID = "afk_channel_id"
    AFK_TIMEOUT = "afk_timeout"
    RULES_CHANNEL_ID = "rules_channel_id"
    PUBLIC_UPDATES_CHANNEL_ID = "public_updates_channel_id"
    MFA_LEVEL = "mfa_level"
    VERIFICATION_LEVEL = "verification_level"
    EXPLICIT_CONTENT_FILTER = "explicit_content_filter"
    DEFAULT_MESSAGE_NOTIFICATIONS = "default_message_notifications"
    VANITY_URL_CODE = "vanity_url_code"
    PRUNE_DELETE_DAYS = "prune_delete_days"
    WIDGET_ENABLED = "widget_enabled"
    WIDGET_CHANNEL_ID = "widget_channel_id"
    POSITION = "position"
    TOPIC = "topic"
    BITRATE = "bitrate"
    DEFAULT_AUTO_ARCHIVE_DURATION = "default_auto_archive_duration"
    PERMISSION_OVERWRITES = "permission_overwrites"
    NSFW = "nsfw"
    APPLICATION_ID = "application_id"
    ARCHIVED = "archived"
    AUTO_ARCHIVE_DURATION = "auto_archive_duration"
    PERMISSIONS = "permissions"
    USER_LIMIT = "user_limit"
    COLOR = "color"
    COLORS = "colors"
    COMMAND_ID = "command_id"
    HOIST = "hoist"
    MENTIONABLE = "mentionable"
    ALLOW = "allow"
    DENY = "deny"
    INVITE_CODE = "code"
    CHANNEL_ID = "channel_id"
    INVITER_ID = "inviter_id"
    MAX_USES = "max_uses"
    USES = "uses"
    MAX_AGE = "max_age"
    TEMPORARY = "temporary"
    DEAF = "deaf"
    MUTE = "mute"
    NICK = "nick"
    AVATAR_HASH = "avatar_hash"
    ID = "id"
    INVITABLE = "invitable"
    LOCKED = "locked"
    TYPE = "type"
    ENABLE_EMOTICONS = "enable_emoticons"
    EXPIRE_BEHAVIOR = "expire_behavior"
    EXPIRE_GRACE_PERIOD = "expire_grace_period"
    RATE_LIMIT_PER_USER = "rate_limit_per_user"
    SYSTEM_CHANNEL_ID = "system_channel_id"
    TAGS = "tags"
    FORMAT_TYPE = "format_type"
    ASSETS = "asset"
    AVAILABLE = "available"
    GUILD_ID = "guild_id"
    COMMUNICATION_DISABLED_UNTIL = "communication_disabled_until"
    ADD_ROLE_TO_MEMBER = "$add"
    REMOVE_ROLE_FROM_MEMBER = "$remove"
    COLOUR = "color"  # noqa: PIE796
    COLOURS = "colors"  # noqa: PIE796


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AuditLogChange:
    """A single field change recorded on an audit log entry."""

    new_value: object | None = attrs.field(repr=True)
    old_value: object | None = attrs.field(repr=True)
    key: AuditLogChangeKey | str = attrs.field(repr=True)


class _AuditLogEventIntEnum(enum.IntEnum):
    """Int enum preserving unknown values as pseudo-members."""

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
class AuditLogEventType(_AuditLogEventIntEnum):
    """Kind of event recorded in an audit log entry."""

    GUILD_UPDATE = 1
    CHANNEL_CREATE = 10
    CHANNEL_UPDATE = 11
    CHANNEL_DELETE = 12
    CHANNEL_OVERWRITE_CREATE = 13
    CHANNEL_OVERWRITE_UPDATE = 14
    CHANNEL_OVERWRITE_DELETE = 15
    CHANNEL_POSITION_UPDATE = 16
    MEMBER_KICK = 20
    MEMBER_PRUNE = 21
    MEMBER_BAN_ADD = 22
    MEMBER_BAN_REMOVE = 23
    MEMBER_UPDATE = 24
    MEMBER_ROLE_UPDATE = 25
    MEMBER_MOVE = 26
    MEMBER_DISCONNECT = 27
    BOT_ADD = 28
    ROLE_CREATE = 30
    ROLE_UPDATE = 31
    ROLE_DELETE = 32
    ROLE_POSITION_UPDATE = 33
    INVITE_CREATE = 40
    INVITE_UPDATE = 41
    INVITE_DELETE = 42
    WEBHOOK_CREATE = 50
    WEBHOOK_UPDATE = 51
    WEBHOOK_DELETE = 52
    EMOJI_CREATE = 60
    EMOJI_UPDATE = 61
    EMOJI_DELETE = 62
    MESSAGE_DELETE = 72
    MESSAGE_BULK_DELETE = 73
    MESSAGE_PIN = 74
    MESSAGE_UNPIN = 75
    INTEGRATION_CREATE = 80
    INTEGRATION_UPDATE = 81
    INTEGRATION_DELETE = 82
    STAGE_INSTANCE_CREATE = 83
    STAGE_INSTANCE_UPDATE = 84
    STAGE_INSTANCE_DELETE = 85
    STICKER_CREATE = 90
    STICKER_UPDATE = 91
    STICKER_DELETE = 92
    GUILD_SCHEDULED_EVENT_CREATE = 100
    GUILD_SCHEDULED_EVENT_UPDATE = 101
    GUILD_SCHEDULED_EVENT_DELETE = 102
    THREAD_CREATE = 110
    THREAD_UPDATE = 111
    THREAD_DELETE = 112
    APPLICATION_COMMAND_PERMISSION_UPDATE = 121
    SOUNDBOARD_SOUND_CREATE = 130
    SOUNDBOARD_SOUND_UPDATE = 131
    SOUNDBOARD_SOUND_DELETE = 132
    AUTO_MODERATION_RULE_CREATE = 140
    AUTO_MODERATION_RULE_UPDATE = 141
    AUTO_MODERATION_RULE_DELETE = 142
    AUTO_MODERATION_BLOCK_MESSAGE = 143
    AUTO_MODERATION_FLAG_TO_CHANNEL = 144
    AUTO_MODERATION_USER_COMMUNICATION_DISABLED = 145
    CREATOR_MONETIZATION_REQUEST_CREATED = 150
    CREATOR_MONETIZATION_TERMS_ACCEPTED = 151
    ONBOARDING_PROMPT_CREATE = 163
    ONBOARDING_PROMPT_UPDATE = 164
    ONBOARDING_PROMPT_DELETE = 165
    ONBOARDING_CREATE = 166
    ONBOARDING_UPDATE = 167
    HOME_SETTINGS_CREATE = 190
    HOME_SETTINGS_UPDATE = 191
    VOICE_CHANNEL_STATUS_CREATE = 192
    VOICE_CHANNEL_STATUS_DELETE = 193


@attrs.define(kw_only=True, weakref_slot=False)
class BaseAuditLogEntryInfo:
    """Base class for extra audit log entry options."""

    app: traits.RESTAware = attrs.field(repr=False, eq=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True})


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ChannelOverwriteEntryInfo(BaseAuditLogEntryInfo, snowflakes.Unique):
    """Options for channel permission overwrite entries."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    type: channels.PermissionOverwriteType | int = attrs.field(repr=True)
    role_name: str | None = attrs.field(repr=True)

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ChannelPositionUpdateEntryInfo(BaseAuditLogEntryInfo):
    """Options for channel position update entries."""

    count: int = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MessagePinEntryInfo(BaseAuditLogEntryInfo):
    """Options for message pin/unpin entries."""

    channel_id: snowflakes.Snowflake = attrs.field(repr=True)
    message_id: snowflakes.Snowflake = attrs.field(repr=True)

    async def fetch_channel(self) -> channels.TextableChannel:
        """Fetch the channel containing the pinned message."""
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels.TextableChannel)
        return channel

    async def fetch_message(self) -> messages.Message:
        """Fetch the message that was pinned or unpinned."""
        return await self.app.rest.fetch_message(self.channel_id, self.message_id)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MemberPruneEntryInfo(BaseAuditLogEntryInfo):
    """Options for guild member prune entries."""

    delete_member_days: datetime.timedelta = attrs.field(repr=True)
    members_removed: int = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MessageBulkDeleteEntryInfo(BaseAuditLogEntryInfo):
    """Options for bulk message deletion entries."""

    count: int = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MessageDeleteEntryInfo(MessageBulkDeleteEntryInfo):
    """Options for single or bulk message deletion entries."""

    channel_id: snowflakes.Snowflake = attrs.field(repr=True)

    async def fetch_channel(self) -> channels.TextableGuildChannel:
        """Fetch the channel where messages were deleted."""
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels.TextableGuildChannel)
        return channel


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MemberDisconnectEntryInfo(BaseAuditLogEntryInfo):
    """Options for voice member disconnect entries."""

    count: int = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class MemberMoveEntryInfo(MemberDisconnectEntryInfo):
    """Options for voice member move entries."""

    channel_id: snowflakes.Snowflake = attrs.field(repr=True)

    async def fetch_channel(self) -> channels.GuildVoiceChannel:
        """Fetch the voice channel members were moved to."""
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels.GuildVoiceChannel)
        return channel


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class RolePositionUpdateEntryInfo(BaseAuditLogEntryInfo):
    """Options for role position update entries."""

    count: int = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class VoiceChannelStatusDeleteEntryInfo(BaseAuditLogEntryInfo):
    """Options for voice channel status deletion entries."""

    channel_id: snowflakes.Snowflake = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class VoiceChannelStatusCreateEntryInfo(VoiceChannelStatusDeleteEntryInfo):
    """Options for voice channel status creation entries."""

    status: str = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class AuditLogEntry(snowflakes.Unique):
    """One entry in a guild audit log."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    guild_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    target_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    changes: typing.Sequence[AuditLogChange] = attrs.field(eq=False, hash=False, repr=False)
    user_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    action_type: AuditLogEventType | int = attrs.field(eq=False, hash=False, repr=True)
    options: BaseAuditLogEntryInfo | None = attrs.field(eq=False, hash=False, repr=False)
    reason: str | None = attrs.field(eq=False, hash=False, repr=False)

    async def fetch_user(self) -> users_.User | None:
        """Fetch the user who performed this action, if available."""
        if self.user_id is None:
            return None
        return await self.app.rest.fetch_user(self.user_id)

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=False, weakref_slot=False)
class AuditLog(typing.Sequence[AuditLogEntry]):
    """A page of guild audit log entries and related entities."""

    auto_mod_rules: typing.Mapping[snowflakes.Snowflake, auto_mod.AutoModRule] = attrs.field(repr=False)
    entries: typing.Mapping[snowflakes.Snowflake, AuditLogEntry] = attrs.field(repr=False)
    integrations: typing.Mapping[snowflakes.Snowflake, guilds.PartialIntegration] = attrs.field(repr=False)
    threads: typing.Mapping[snowflakes.Snowflake, channels.GuildThreadChannel] = attrs.field(repr=False)
    users: typing.Mapping[snowflakes.Snowflake, users_.User] = attrs.field(repr=False)
    webhooks: typing.Mapping[snowflakes.Snowflake, webhooks_.PartialWebhook] = attrs.field(repr=False)

    @typing.overload
    def __getitem__(self, index: int, /) -> AuditLogEntry: ...

    @typing.overload
    def __getitem__(self, slice_: _SliceType, /) -> typing.Sequence[AuditLogEntry]: ...

    def __getitem__(self, index_or_slice: int | _SliceType, /) -> AuditLogEntry | typing.Sequence[AuditLogEntry]:
        return collections.get_index_or_slice(self.entries, index_or_slice)

    def __iter__(self) -> typing.Iterator[AuditLogEntry]:
        return iter(self.entries.values())

    def __len__(self) -> int:
        return len(self.entries)
