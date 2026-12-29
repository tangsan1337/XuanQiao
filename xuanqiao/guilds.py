# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Guild, member, role, integration, onboarding and widget models."""

# mypy: disable-error-code="override"

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "BulkBanResponse",
    "GatewayGuild",
    "Guild",
    "GuildBan",
    "GuildExplicitContentFilterLevel",
    "GuildFeature",
    "GuildIncidents",
    "GuildMFALevel",
    "GuildMemberFlags",
    "GuildMessageNotificationsLevel",
    "GuildNSFWLevel",
    "GuildPremiumTier",
    "GuildPreview",
    "GuildSystemChannelFlag",
    "GuildVerificationLevel",
    "GuildWidget",
    "GuildWidgetChannel",
    "GuildWidgetMember",
    "GuildWidgetSnapshot",
    "GuildWidgetStyle",
    "Integration",
    "IntegrationAccount",
    "IntegrationApplication",
    "IntegrationExpireBehaviour",
    "IntegrationType",
    "Member",
    "PartialApplication",
    "PartialGuild",
    "PartialIntegration",
    "PartialRole",
    "RESTGuild",
    "Role",
    "WelcomeChannel",
    "WelcomeScreen",
)

import enum
import typing

import attrs
import typing_extensions

from xuanqiao import channels as channels_
from xuanqiao import snowflakes
from xuanqiao import stickers
from xuanqiao import traits
from xuanqiao import undefined
from xuanqiao import urls
from xuanqiao import users
from xuanqiao.intents import FlagMethods
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes
from xuanqiao.internal import time

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import colors_
    from xuanqiao._typing_facade import colours_
    from xuanqiao._typing_facade import emojis_
    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import locales
    from xuanqiao._typing_facade import permissions_
    from xuanqiao._typing_facade import presences_
    from xuanqiao._typing_facade import soundboard_
    from xuanqiao._typing_facade import voices_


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
            if names is None:
                result = super().__call__(value, *args, **kwargs)  # type: ignore[call-overload]
            else:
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
class GuildExplicitContentFilterLevel(_IntEnum):
    """Guild explicit-content filtering level."""

    DISABLED = 0
    MEMBERS_WITHOUT_ROLES = 1
    ALL_MEMBERS = 2


@typing.final
class GuildOnboardingMode(_IntEnum):
    """Guild onboarding constraint mode."""

    ONBOARDING_DEFAULT = 0
    ONBOARDING_ADVANCED = 1


@typing.final
class GuildOnboardingPromptType(_IntEnum):
    """Guild onboarding prompt input type."""

    MULTIPLE_CHOICE = 0
    DROPDOWN = 1


@typing.final
class GuildFeature(_StrEnum):
    """Guild feature flags returned by Discord."""

    ANIMATED_ICON = "ANIMATED_ICON"
    BANNER = "BANNER"
    COMMERCE = "COMMERCE"
    COMMUNITY = "COMMUNITY"
    DISCOVERABLE = "DISCOVERABLE"
    FEATURABLE = "FEATURABLE"
    INVITE_SPLASH = "INVITE_SPLASH"
    MORE_EMOJI = "MORE_EMOJI"
    NEWS = "NEWS"
    PARTNERED = "PARTNERED"
    RELAY_ENABLED = "RELAY_ENABLED"
    VANITY_URL = "VANITY_URL"
    VERIFIED = "VERIFIED"
    VIP_REGIONS = "VIP_REGIONS"
    WELCOME_SCREEN_ENABLED = "WELCOME_SCREEN_ENABLED"
    MEMBER_VERIFICATION_GATE_ENABLED = "MEMBER_VERIFICATION_GATE_ENABLED"
    PREVIEW_ENABLED = "PREVIEW_ENABLED"
    TICKETED_EVENTS_ENABLED = "TICKETED_EVENTS_ENABLED"
    MONETIZATION_ENABLED = "MONETIZATION_ENABLED"
    MORE_STICKERS = "MORE_STICKERS"
    CREATOR_MONETIZABLE = "CREATOR_MONETIZABLE_PROVISIONAL"
    CREATOR_STORE_PAGE = "CREATOR_STORE_PAGE"
    ROLE_SUBSCRIPTIONS_ENABLED = "ROLE_SUBSCRIPTIONS_ENABLED"
    ROLE_SUBSCRIPTIONS_AVAILABLE_FOR_PURCHASE = "ROLE_SUBSCRIPTIONS_AVAILABLE_FOR_PURCHASE"
    INVITES_DISABLED = "INVITES_DISABLED"
    RAID_ALERTS_DISABLED = "RAID_ALERTS_DISABLED"
    ENHANCED_ROLE_COLORS = "ENHANCED_ROLE_COLORS"
    PRUNE_REQUIRES_ADMIN = "PRUNE_REQUIRES_ADMIN"
    ANIMATED_BANNER = "ANIMATED_BANNER"
    AUTO_MODERATION = "AUTO_MODERATION"
    DEVELOPER_SUPPORT_SERVER = "DEVELOPER_SUPPORT_SERVER"
    GUESTS_ENABLED = "GUESTS_ENABLED"
    GUILD_TAGS = "GUILD_TAGS"
    ROLE_ICONS = "ROLE_ICONS"


@typing.final
class GuildMessageNotificationsLevel(_IntEnum):
    """Default notification level for guild messages."""

    ALL_MESSAGES = 0
    ONLY_MENTIONS = 1


@typing.final
class GuildMFALevel(_IntEnum):
    """Guild multi-factor authentication requirement."""

    NONE = 0
    ELEVATED = 1


@typing.final
class GuildPremiumTier(_IntEnum):
    """Guild Nitro boost tier."""

    NONE = 0
    TIER_1 = 1
    TIER_2 = 2
    TIER_3 = 3


@typing.final
class GuildSystemChannelFlag(FlagMethods):
    """Features suppressed in a guild's system channel."""

    NONE = 0
    SUPPRESS_USER_JOIN = 1 << 0
    SUPPRESS_PREMIUM_SUBSCRIPTION = 1 << 1
    SUPPRESS_GUILD_REMINDER = 1 << 2
    SUPPRESS_USER_JOIN_REPLIES = 1 << 3

    def __str__(self) -> str:
        return self.name or str(self.value)


@typing.final
class GuildVerificationLevel(_IntEnum):
    """Guild verification requirement."""

    NONE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    VERY_HIGH = 4


@typing.final
class GuildNSFWLevel(_IntEnum):
    """Guild NSFW classification."""

    DEFAULT = 0
    EXPLICIT = 1
    SAFE = 2
    AGE_RESTRICTED = 3


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildWidget:
    """Guild widget settings."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    channel_id: snowflakes.Snowflake | None = attrs.field(repr=True)
    is_enabled: bool = attrs.field(repr=True)

    async def fetch_channel(self) -> channels_.GuildChannel | None:
        """Fetch the widget channel if configured."""
        if not self.channel_id:
            return None
        widget_channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(widget_channel, channels_.GuildChannel)
        return widget_channel


@typing.final
class GuildWidgetStyle(_StrEnum):
    """Styles available for guild widget images."""

    SHIELD = "shield"
    BANNER1 = "banner1"
    BANNER2 = "banner2"
    BANNER3 = "banner3"
    BANNER4 = "banner4"


@attrs_extensions.with_copy
@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class GuildWidgetChannel:
    """Voice or stage channel exposed by the public guild widget."""

    id: snowflakes.Snowflake = attrs.field()
    name: str = attrs.field()
    position: int = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class GuildWidgetMember:
    """Online member exposed by the public guild widget."""

    id: snowflakes.Snowflake = attrs.field()
    username: str = attrs.field()
    discriminator: str = attrs.field()
    avatar_hash: str | None = attrs.field()
    status: presences_.Status = attrs.field()
    avatar_url: str = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class GuildWidgetSnapshot:
    """Public unauthenticated guild widget snapshot."""

    id: snowflakes.Snowflake = attrs.field()
    name: str = attrs.field()
    instant_invite: str | None = attrs.field()
    channels: typing.Sequence[GuildWidgetChannel] = attrs.field()
    members: typing.Sequence[GuildWidgetMember] = attrs.field()
    presence_count: int = attrs.field()


@typing.final
class GuildMemberFlags(FlagMethods):
    """Flags set on a guild member."""

    NONE = 0
    DID_REJOIN = 1 << 0
    COMPLETED_ONBOARDING = 1 << 1
    BYPASSES_VERIFICATION = 1 << 2
    STARTED_ONBOARDING = 1 << 3
    IS_GUEST = 1 << 4
    STARTED_HOME_ACTIONS = 1 << 5
    COMPLETED_HOME_ACTIONS = 1 << 6
    AUTOMOD_QUARANTINED_USERNAME = 1 << 7
    DM_SETTINGS_UPSELL_ACKNOWLEDGED = 1 << 9
    AUTOMOD_QUARANTINED_GUILD_TAG = 1 << 10

    def __str__(self) -> str:
        return self.name or str(self.value)


@attrs.define(kw_only=True, weakref_slot=False)
class GuildIncidents:
    """Active incident mitigation state of a guild."""

    invites_disabled_until: datetime.datetime | None = attrs.field(repr=True)
    dms_disabled_until: datetime.datetime | None = attrs.field(repr=True)
    dm_spam_detected_at: datetime.datetime | None = attrs.field(repr=True)
    raid_detected_at: datetime.datetime | None = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(eq=False, kw_only=True, weakref_slot=False)
class Member(users.User):
    """A guild member wrapping a user and member-specific state."""

    guild_id: snowflakes.Snowflake = attrs.field(repr=True)
    is_deaf: undefined.UndefinedOr[bool] = attrs.field(repr=False)
    is_mute: undefined.UndefinedOr[bool] = attrs.field(repr=False)
    is_pending: undefined.UndefinedOr[bool] = attrs.field(repr=False)
    joined_at: datetime.datetime | None = attrs.field(repr=True)
    nickname: str | None = attrs.field(repr=True)
    premium_since: datetime.datetime | None = attrs.field(repr=False)
    raw_communication_disabled_until: datetime.datetime | None = attrs.field(repr=False)
    role_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(repr=False)
    user: users.User = attrs.field(repr=True)
    guild_avatar_decoration: users.AvatarDecoration | None = attrs.field(eq=False, hash=False, repr=False)
    guild_avatar_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    guild_banner_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    guild_flags: GuildMemberFlags | int = attrs.field(eq=False, hash=False, repr=False)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.user.app

    @property
    @typing_extensions.override
    def primary_guild(self) -> users.PrimaryGuild | None:
        return self.user.primary_guild

    @property
    @typing_extensions.override
    def avatar_decoration(self) -> users.AvatarDecoration | None:
        return self.user.avatar_decoration

    @property
    @typing_extensions.override
    def avatar_hash(self) -> str | None:
        return self.user.avatar_hash

    @property
    @typing_extensions.override
    def default_avatar_url(self) -> files.URL:
        return self.user.default_avatar_url

    @property
    @typing_extensions.override
    def display_avatar_decoration(self) -> users.AvatarDecoration | None:
        return self.guild_avatar_decoration or self.user.display_avatar_decoration

    @property
    @typing_extensions.override
    def display_avatar_url(self) -> files.URL:
        return self.make_guild_avatar_url() or self.user.display_avatar_url

    @property
    @typing_extensions.override
    def banner_hash(self) -> str | None:
        return self.user.banner_hash

    @property
    @typing_extensions.override
    def display_banner_url(self) -> files.URL | None:
        return self.make_guild_banner_url() or self.user.display_banner_url

    @property
    @typing_extensions.override
    def accent_color(self) -> colors_.Color | None:
        return self.user.accent_color

    @property
    @typing_extensions.override
    def discriminator(self) -> str:
        return self.user.discriminator

    @property
    @typing_extensions.override
    def display_name(self) -> str:
        """Nickname, global name or username, in that order."""
        return self.nickname or self.global_name or self.username

    @property
    @typing_extensions.override
    def flags(self) -> users.UserFlag:
        return self.user.flags

    @property
    @typing_extensions.override
    def id(self) -> snowflakes.Snowflake:
        return self.user.id

    @property
    @typing_extensions.override
    def is_bot(self) -> bool:
        return self.user.is_bot

    @property
    @typing_extensions.override
    def is_system(self) -> bool:
        return self.user.is_system

    @property
    @typing_extensions.override
    def mention(self) -> str:
        return self.user.mention

    def communication_disabled_until(self) -> datetime.datetime | None:
        """Return the active timeout expiry, or ``None`` when not timed out."""
        until = self.raw_communication_disabled_until
        if until is not None and until > time.utc_datetime():
            return until
        return None

    def get_guild(self) -> Guild | None:
        """Return the guild from cache, if available."""
        app = self.user.app
        if not isinstance(app, traits.CacheAware):
            return None
        return app.cache.get_guild(self.guild_id)

    def get_presence(self) -> presences_.MemberPresence | None:
        """Return this member's cached presence, if available."""
        app = self.user.app
        if not isinstance(app, traits.CacheAware):
            return None
        return app.cache.get_presence(self.guild_id, self.user.id)

    def get_roles(self) -> typing.Sequence[Role]:
        """Return this member's cached roles."""
        app = self.user.app
        if not isinstance(app, traits.CacheAware):
            return []
        return [role for role_id in self.role_ids if (role := app.cache.get_role(role_id))]

    def get_top_role(self) -> Role | None:
        """Return the highest cached role of this member."""
        roles = sorted(self.get_roles(), key=lambda role: role.position, reverse=True)
        try:
            return next(iter(roles))
        except StopIteration:
            return None

    @property
    @typing_extensions.override
    def username(self) -> str:
        return self.user.username

    @property
    @typing_extensions.override
    def global_name(self) -> str | None:
        return self.user.global_name

    @typing_extensions.override
    def make_avatar_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        return self.user.make_avatar_url(file_format=file_format, size=size, lossless=lossless)

    def make_guild_avatar_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the guild-specific avatar URL, if set."""
        if self.guild_avatar_hash is None:
            return None
        selected_format = file_format
        if not selected_format:
            selected_format = "GIF" if self.guild_avatar_hash.startswith("a_") else "PNG"
        return routes.CDN_MEMBER_AVATAR.compile_to_file(
            urls.CDN_URL,
            guild_id=self.guild_id,
            user_id=self.id,
            hash=self.guild_avatar_hash,
            size=size,
            file_format=selected_format,
            lossless=lossless,
        )

    @typing_extensions.override
    def make_banner_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        return self.user.make_banner_url(file_format=file_format, size=size, lossless=lossless)

    def make_guild_banner_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the guild-specific banner URL, if set."""
        if self.guild_banner_hash is None:
            return None
        selected_format = file_format
        if not selected_format:
            selected_format = "GIF" if self.guild_banner_hash.startswith("a_") else "PNG"
        return routes.CDN_MEMBER_BANNER.compile_to_file(
            urls.CDN_URL,
            guild_id=self.guild_id,
            user_id=self.id,
            hash=self.guild_banner_hash,
            size=size,
            file_format=selected_format,
            lossless=lossless,
        )

    @typing_extensions.override
    async def fetch_self(self) -> Member:
        """Fetch an up-to-date representation of this member."""
        return await self.user.app.rest.fetch_member(self.guild_id, self.user.id)

    @typing_extensions.override
    async def fetch_dm_channel(self) -> channels_.DMChannel:
        return await self.user.fetch_dm_channel()

    async def fetch_roles(self) -> typing.Sequence[Role]:
        """Fetch this member's roles from the API."""
        fetched_roles = await self.app.rest.fetch_roles(self.guild_id)
        return [role for role in fetched_roles if role.id in self.role_ids]

    async def ban(
        self,
        *,
        delete_message_seconds: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> None:
        """Ban this member from the guild."""
        await self.user.app.rest.ban_user(
            self.guild_id, self.user.id, delete_message_seconds=delete_message_seconds, reason=reason
        )

    async def unban(self, *, reason: undefined.UndefinedOr[str] = undefined.UNDEFINED) -> None:
        """Unban this member's user from the guild."""
        await self.user.app.rest.unban_user(self.guild_id, self.user.id, reason=reason)

    async def kick(self, *, reason: undefined.UndefinedOr[str] = undefined.UNDEFINED) -> None:
        """Kick this member from the guild."""
        await self.user.app.rest.kick_user(self.guild_id, self.user.id, reason=reason)

    async def add_role(
        self, role: snowflakes.SnowflakeishOr[PartialRole], *, reason: undefined.UndefinedOr[str] = undefined.UNDEFINED
    ) -> None:
        """Add a role to this member."""
        await self.user.app.rest.add_role_to_member(self.guild_id, self.user.id, role, reason=reason)

    async def remove_role(
        self, role: snowflakes.SnowflakeishOr[PartialRole], *, reason: undefined.UndefinedOr[str] = undefined.UNDEFINED
    ) -> None:
        """Remove a role from this member."""
        await self.user.app.rest.remove_role_from_member(self.guild_id, self.user.id, role, reason=reason)

    async def edit(
        self,
        *,
        nickname: undefined.UndefinedNoneOr[str] = undefined.UNDEFINED,
        roles: undefined.UndefinedOr[snowflakes.SnowflakeishSequence[PartialRole]] = undefined.UNDEFINED,
        mute: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        deaf: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        voice_channel: undefined.UndefinedNoneOr[
            snowflakes.SnowflakeishOr[channels_.GuildVoiceChannel]
        ] = undefined.UNDEFINED,
        communication_disabled_until: undefined.UndefinedNoneOr[datetime.datetime] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> Member:
        """Edit this member's guild-specific properties."""
        return await self.user.app.rest.edit_member(
            self.guild_id,
            self.user.id,
            nickname=nickname,
            roles=roles,
            mute=mute,
            deaf=deaf,
            voice_channel=voice_channel,
            communication_disabled_until=communication_disabled_until,
            reason=reason,
        )

    @typing_extensions.override
    def __str__(self) -> str:
        return str(self.user)

    @typing_extensions.override
    def __hash__(self) -> int:
        return hash(self.user)

    @typing_extensions.override
    def __eq__(self, other: object) -> bool:
        return self.user == other


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialRole(snowflakes.Unique):
    """Common role fields and operations."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=True)

    @property
    def mention(self) -> str:
        """Role mention string."""
        return f"<@&{self.id}>"

    @typing_extensions.override
    def __str__(self) -> str:
        return self.name

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Role(PartialRole):
    """A fully specified guild role."""

    color: colors_.Color = attrs.field(eq=False, hash=False, repr=True)
    colors: colors_.ColorGradient = attrs.field(eq=False, hash=False, repr=True)
    guild_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    is_hoisted: bool = attrs.field(eq=False, hash=False, repr=True)
    icon_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    unicode_emoji: emojis_.UnicodeEmoji | None = attrs.field(eq=False, hash=False, repr=False)
    is_managed: bool = attrs.field(eq=False, hash=False, repr=False)
    is_mentionable: bool = attrs.field(eq=False, hash=False, repr=False)
    permissions: permissions_.Permissions = attrs.field(eq=False, hash=False, repr=False)
    position: int = attrs.field(eq=False, hash=False, repr=True)
    bot_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    integration_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    is_premium_subscriber_role: bool = attrs.field(eq=False, hash=False, repr=True)
    subscription_listing_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    is_available_for_purchase: bool = attrs.field(eq=False, hash=False, repr=True)
    is_guild_linked_role: bool = attrs.field(eq=False, hash=False, repr=True)

    @property
    def colour(self) -> colours_.Colour:
        """British-English alias of :attr:`color`."""
        return self.color

    @property
    def colours(self) -> colours_.ColourGradient:
        """British-English alias of :attr:`colors`."""
        return self.colors

    @property
    @typing_extensions.override
    def mention(self) -> str:
        """Role mention, or ``@everyone`` for the default role."""
        if self.guild_id == self.id:
            return "@everyone"
        return super().mention

    def make_icon_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the role icon URL, if set."""
        if self.icon_hash is None:
            return None
        return routes.CDN_ROLE_ICON.compile_to_file(
            urls.CDN_URL, role_id=self.id, hash=self.icon_hash, size=size, file_format=file_format, lossless=lossless
        )


@typing.final
class IntegrationType(_StrEnum):
    """Third-party integration kind."""

    TWITCH = "twitch"
    YOUTUBE = "youtube"
    DISCORD_BOT = "discord"
    GUILD_SUBSCRIPTION = "guild_subscription"


@typing.final
class IntegrationExpireBehaviour(_IntEnum):
    """Action taken when a subscription integration expires."""

    REMOVE_ROLE = 0
    KICK = 1


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class IntegrationAccount:
    """Third-party account linked to an integration."""

    id: str = attrs.field(hash=True, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=True)

    @typing_extensions.override
    def __str__(self) -> str:
        return self.name


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialApplication(snowflakes.Unique):
    """Partial application data embedded in guild responses."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=True)
    description: str | None = attrs.field(eq=False, hash=False, repr=False)
    icon_hash: str | None = attrs.field(eq=False, hash=False, repr=False)

    @typing_extensions.override
    def __str__(self) -> str:
        return self.name

    def make_icon_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the application icon URL, if set."""
        if self.icon_hash is None:
            return None
        return routes.CDN_APPLICATION_ICON.compile_to_file(
            urls.CDN_URL,
            application_id=self.id,
            hash=self.icon_hash,
            size=size,
            file_format=file_format,
            lossless=lossless,
        )

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class IntegrationApplication(PartialApplication):
    """Application linked to a Discord integration."""

    bot: users.User | None = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialIntegration(snowflakes.Unique):
    """Partial integration data embedded in audit logs."""

    account: IntegrationAccount = attrs.field(eq=False, hash=False, repr=False)
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=True)
    type: IntegrationType | str = attrs.field(eq=False, hash=False, repr=True)

    @typing_extensions.override
    def __str__(self) -> str:
        return self.name

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Integration(PartialIntegration):
    """A guild integration."""

    guild_id: snowflakes.Snowflake = attrs.field()
    expire_behavior: IntegrationExpireBehaviour | int | None = attrs.field(eq=False, hash=False, repr=False)
    expire_grace_period: datetime.timedelta | None = attrs.field(eq=False, hash=False, repr=False)
    is_enabled: bool = attrs.field(eq=False, hash=False, repr=True)
    is_syncing: bool | None = attrs.field(eq=False, hash=False, repr=False)
    is_emojis_enabled: bool | None = attrs.field(eq=False, hash=False, repr=False)
    is_revoked: bool | None = attrs.field(eq=False, hash=False, repr=False)
    last_synced_at: datetime.datetime | None = attrs.field(eq=False, hash=False, repr=False)
    role_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    user: users.User | None = attrs.field(eq=False, hash=False, repr=False)
    subscriber_count: int | None = attrs.field(eq=False, hash=False, repr=False)
    application: IntegrationApplication | None = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(weakref_slot=False)
class WelcomeChannel:
    """Channel displayed on a guild welcome screen."""

    channel_id: snowflakes.Snowflake = attrs.field(hash=False, repr=True)
    description: str = attrs.field(hash=False, repr=False)
    emoji_name: str | emojis_.UnicodeEmoji | None = attrs.field(default=None, kw_only=True, hash=False, repr=True)
    emoji_id: snowflakes.Snowflake | None = attrs.field(default=None, kw_only=True, hash=False, repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class WelcomeScreen:
    """Guild welcome screen."""

    description: str | None = attrs.field(hash=False, repr=True)
    channels: typing.Sequence[WelcomeChannel] = attrs.field(hash=False, repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildOnboarding:
    """Guild onboarding configuration."""

    guild_id: snowflakes.Snowflake = attrs.field(hash=True, repr=True)
    default_channel_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(hash=False, repr=True)
    enabled: bool = attrs.field(hash=False, repr=True)
    mode: GuildOnboardingMode = attrs.field(hash=False, repr=True)
    prompts: typing.Sequence[GuildOnboardingPrompt] = attrs.field(hash=False, repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildOnboardingPromptOption(snowflakes.Unique):
    """Selectable option on an onboarding prompt."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    channel_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(hash=False, repr=True)
    role_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(hash=False, repr=True)
    title: str = attrs.field(hash=False, repr=True)
    description: str | None = attrs.field(hash=False, repr=True)
    emoji: emojis_.Emoji = attrs.field(hash=False, repr=False)

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildOnboardingPrompt(snowflakes.Unique):
    """Question displayed during guild onboarding."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    type: GuildOnboardingPromptType = attrs.field(hash=False, repr=True)
    options: typing.Sequence[GuildOnboardingPromptOption] = attrs.field(hash=False, repr=True)
    title: str = attrs.field(hash=False, repr=True)
    single_select: bool = attrs.field(hash=False, repr=True)
    required: bool = attrs.field(hash=False, repr=True)
    in_onboarding: bool = attrs.field(hash=False, repr=True)

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildBan:
    """A guild ban entry."""

    reason: str | None = attrs.field(repr=True)
    user: users.User = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class BulkBanResponse:
    """Result of a bulk ban request."""

    banned_users: typing.Sequence[snowflakes.Snowflake] = attrs.field(repr=True)
    failed_users: typing.Sequence[snowflakes.Snowflake] = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialGuild(snowflakes.Unique):
    """Base guild model with common fields and guild-level operations."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    icon_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    name: str = attrs.field(eq=False, hash=False, repr=True)

    @typing_extensions.override
    def __str__(self) -> str:
        return self.name

    @property
    def shard_id(self) -> int | None:
        """Gateway shard responsible for this guild, if sharding is configured."""
        if not isinstance(self.app, traits.ShardAware):
            return None
        shard_count = self.app.shard_count
        assert isinstance(shard_count, int)
        return snowflakes.calculate_shard_id(shard_count, self.id)

    def make_icon_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the guild icon URL, if set."""
        if self.icon_hash is None:
            return None
        selected_format = file_format
        if not selected_format:
            selected_format = "GIF" if self.icon_hash.startswith("a_") else "PNG"
        return routes.CDN_GUILD_ICON.compile_to_file(
            urls.CDN_URL,
            guild_id=self.id,
            hash=self.icon_hash,
            size=size,
            file_format=selected_format,
            lossless=lossless,
        )

    async def ban(
        self,
        user: snowflakes.SnowflakeishOr[users.PartialUser],
        *,
        delete_message_seconds: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> None:
        """Ban a user from the guild."""
        await self.app.rest.ban_user(self.id, user, delete_message_seconds=delete_message_seconds, reason=reason)

    async def unban(
        self,
        user: snowflakes.SnowflakeishOr[users.PartialUser],
        *,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> None:
        """Unban a user from the guild."""
        await self.app.rest.unban_user(self.id, user, reason=reason)

    async def kick(
        self,
        user: snowflakes.SnowflakeishOr[users.PartialUser],
        *,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> None:
        """Kick a user from the guild."""
        await self.app.rest.kick_user(self.id, user, reason=reason)

    async def edit(
        self,
        *,
        name: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        verification_level: undefined.UndefinedOr[GuildVerificationLevel] = undefined.UNDEFINED,
        default_message_notifications: undefined.UndefinedOr[GuildMessageNotificationsLevel] = undefined.UNDEFINED,
        explicit_content_filter_level: undefined.UndefinedOr[GuildExplicitContentFilterLevel] = undefined.UNDEFINED,
        afk_channel: undefined.UndefinedOr[
            snowflakes.SnowflakeishOr[channels_.GuildVoiceChannel]
        ] = undefined.UNDEFINED,
        afk_timeout: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        icon: undefined.UndefinedNoneOr[files.Resourceish] = undefined.UNDEFINED,
        owner: undefined.UndefinedOr[snowflakes.SnowflakeishOr[users.PartialUser]] = undefined.UNDEFINED,
        splash: undefined.UndefinedNoneOr[files.Resourceish] = undefined.UNDEFINED,
        banner: undefined.UndefinedNoneOr[files.Resourceish] = undefined.UNDEFINED,
        system_channel: undefined.UndefinedNoneOr[
            snowflakes.SnowflakeishOr[channels_.GuildTextChannel]
        ] = undefined.UNDEFINED,
        rules_channel: undefined.UndefinedNoneOr[
            snowflakes.SnowflakeishOr[channels_.GuildTextChannel]
        ] = undefined.UNDEFINED,
        public_updates_channel: undefined.UndefinedNoneOr[
            snowflakes.SnowflakeishOr[channels_.GuildTextChannel]
        ] = undefined.UNDEFINED,
        preferred_locale: undefined.UndefinedOr[str | locales.Locale] = undefined.UNDEFINED,
        features: undefined.UndefinedOr[typing.Sequence[GuildFeature]] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> RESTGuild:
        """Edit this guild."""
        return await self.app.rest.edit_guild(
            self.id,
            name=name,
            verification_level=verification_level,
            default_message_notifications=default_message_notifications,
            explicit_content_filter_level=explicit_content_filter_level,
            afk_channel=afk_channel,
            afk_timeout=afk_timeout,
            icon=icon,
            owner=owner,
            splash=splash,
            banner=banner,
            system_channel=system_channel,
            rules_channel=rules_channel,
            public_updates_channel=public_updates_channel,
            preferred_locale=preferred_locale,
            features=features,
            reason=reason,
        )

    async def set_incident_actions(
        self,
        *,
        invites_disabled_until: datetime.datetime | None = None,
        dms_disabled_until: datetime.datetime | None = None,
    ) -> GuildIncidents:
        """Set incident mitigations for this guild."""
        return await self.app.rest.set_guild_incident_actions(
            self.id, invites_disabled_until=invites_disabled_until, dms_disabled_until=dms_disabled_until
        )

    async def fetch_emojis(self) -> typing.Sequence[emojis_.KnownCustomEmoji]:
        """Fetch all emojis of this guild."""
        return await self.app.rest.fetch_guild_emojis(self.id)

    async def fetch_emoji(self, emoji: snowflakes.SnowflakeishOr[emojis_.CustomEmoji]) -> emojis_.KnownCustomEmoji:
        """Fetch one emoji from this guild."""
        return await self.app.rest.fetch_emoji(self.id, emoji)

    async def fetch_stickers(self) -> typing.Sequence[stickers.GuildSticker]:
        """Fetch all stickers of this guild."""
        return await self.app.rest.fetch_guild_stickers(self.id)

    async def fetch_sticker(self, sticker: snowflakes.SnowflakeishOr[stickers.PartialSticker]) -> stickers.GuildSticker:
        """Fetch one sticker from this guild."""
        return await self.app.rest.fetch_guild_sticker(self.id, sticker)

    async def create_sticker(
        self,
        name: str,
        tag: str,
        image: files.Resourceish,
        *,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> stickers.GuildSticker:
        """Create a guild sticker."""
        return await self.app.rest.create_sticker(self.id, name, tag, image, description=description, reason=reason)

    async def edit_sticker(
        self,
        sticker: snowflakes.SnowflakeishOr[stickers.PartialSticker],
        *,
        name: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        tag: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> stickers.GuildSticker:
        """Edit a guild sticker."""
        return await self.app.rest.edit_sticker(
            self.id, sticker, name=name, description=description, tag=tag, reason=reason
        )

    async def delete_sticker(
        self,
        sticker: snowflakes.SnowflakeishOr[stickers.PartialSticker],
        *,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> None:
        """Delete a guild sticker."""
        return await self.app.rest.delete_sticker(self.id, sticker, reason=reason)

    async def create_category(
        self,
        name: str,
        *,
        position: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        permission_overwrites: undefined.UndefinedOr[
            typing.Sequence[channels_.PermissionOverwrite]
        ] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> channels_.GuildCategory:
        """Create a guild category."""
        return await self.app.rest.create_guild_category(
            self.id, name, position=position, permission_overwrites=permission_overwrites, reason=reason
        )

    async def create_text_channel(
        self,
        name: str,
        *,
        position: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        topic: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        nsfw: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        rate_limit_per_user: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        permission_overwrites: undefined.UndefinedOr[
            typing.Sequence[channels_.PermissionOverwrite]
        ] = undefined.UNDEFINED,
        category: undefined.UndefinedOr[snowflakes.SnowflakeishOr[channels_.GuildCategory]] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> channels_.GuildTextChannel:
        """Create a guild text channel."""
        return await self.app.rest.create_guild_text_channel(
            self.id,
            name,
            position=position,
            topic=topic,
            nsfw=nsfw,
            rate_limit_per_user=rate_limit_per_user,
            permission_overwrites=permission_overwrites,
            category=category,
            reason=reason,
        )

    async def create_news_channel(
        self,
        name: str,
        *,
        position: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        topic: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        nsfw: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        rate_limit_per_user: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        permission_overwrites: undefined.UndefinedOr[
            typing.Sequence[channels_.PermissionOverwrite]
        ] = undefined.UNDEFINED,
        category: undefined.UndefinedOr[snowflakes.SnowflakeishOr[channels_.GuildCategory]] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> channels_.GuildNewsChannel:
        """Create a guild news channel."""
        return await self.app.rest.create_guild_news_channel(
            self.id,
            name,
            position=position,
            topic=topic,
            nsfw=nsfw,
            rate_limit_per_user=rate_limit_per_user,
            permission_overwrites=permission_overwrites,
            category=category,
            reason=reason,
        )

    async def create_forum_channel(
        self,
        name: str,
        *,
        position: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        category: undefined.UndefinedOr[snowflakes.SnowflakeishOr[channels_.GuildCategory]] = undefined.UNDEFINED,
        permission_overwrites: undefined.UndefinedOr[
            typing.Sequence[channels_.PermissionOverwrite]
        ] = undefined.UNDEFINED,
        topic: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        nsfw: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        rate_limit_per_user: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        default_auto_archive_duration: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        default_thread_rate_limit_per_user: undefined.UndefinedOr[time.Intervalish] = undefined.UNDEFINED,
        default_forum_layout: undefined.UndefinedOr[channels_.ForumLayoutType | int] = undefined.UNDEFINED,
        default_sort_order: undefined.UndefinedOr[channels_.ForumSortOrderType | int] = undefined.UNDEFINED,
        available_tags: undefined.UndefinedOr[typing.Sequence[channels_.ForumTag]] = undefined.UNDEFINED,
        default_reaction_emoji: str
        | emojis_.Emoji
        | undefined.UndefinedType
        | snowflakes.Snowflake = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> channels_.GuildForumChannel:
        """Create a guild forum channel."""
        return await self.app.rest.create_guild_forum_channel(
            self.id,
            name,
            position=position,
            topic=topic,
            nsfw=nsfw,
            rate_limit_per_user=rate_limit_per_user,
            permission_overwrites=permission_overwrites,
            category=category,
            reason=reason,
            default_auto_archive_duration=default_auto_archive_duration,
            default_thread_rate_limit_per_user=default_thread_rate_limit_per_user,
            default_forum_layout=default_forum_layout,
            default_sort_order=default_sort_order,
            available_tags=available_tags,
            default_reaction_emoji=default_reaction_emoji,
        )

    async def create_voice_channel(
        self,
        name: str,
        *,
        position: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        user_limit: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        bitrate: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        video_quality_mode: undefined.UndefinedOr[channels_.VideoQualityMode | int] = undefined.UNDEFINED,
        permission_overwrites: undefined.UndefinedOr[
            typing.Sequence[channels_.PermissionOverwrite]
        ] = undefined.UNDEFINED,
        region: undefined.UndefinedOr[voices_.VoiceRegion | str] = undefined.UNDEFINED,
        category: undefined.UndefinedOr[snowflakes.SnowflakeishOr[channels_.GuildCategory]] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> channels_.GuildVoiceChannel:
        """Create a guild voice channel."""
        return await self.app.rest.create_guild_voice_channel(
            self.id,
            name,
            position=position,
            user_limit=user_limit,
            bitrate=bitrate,
            video_quality_mode=video_quality_mode,
            permission_overwrites=permission_overwrites,
            region=region,
            category=category,
            reason=reason,
        )

    async def create_stage_channel(
        self,
        name: str,
        *,
        position: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        user_limit: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        bitrate: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        permission_overwrites: undefined.UndefinedOr[
            typing.Sequence[channels_.PermissionOverwrite]
        ] = undefined.UNDEFINED,
        region: undefined.UndefinedOr[voices_.VoiceRegion | str] = undefined.UNDEFINED,
        category: undefined.UndefinedOr[snowflakes.SnowflakeishOr[channels_.GuildCategory]] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> channels_.GuildStageChannel:
        """Create a guild stage channel."""
        return await self.app.rest.create_guild_stage_channel(
            self.id,
            name,
            position=position,
            user_limit=user_limit,
            bitrate=bitrate,
            permission_overwrites=permission_overwrites,
            region=region,
            category=category,
            reason=reason,
        )

    async def delete_channel(
        self, channel: snowflakes.SnowflakeishOr[channels_.GuildChannel]
    ) -> channels_.GuildChannel:
        """Delete a guild channel."""
        deleted_channel = await self.app.rest.delete_channel(channel)
        assert isinstance(deleted_channel, channels_.GuildChannel)
        return deleted_channel

    async def fetch_self(self) -> RESTGuild:
        """Fetch the full guild object."""
        return await self.app.rest.fetch_guild(self.id)

    async def fetch_roles(self) -> typing.Sequence[Role]:
        """Fetch all roles of this guild."""
        return await self.app.rest.fetch_roles(self.id)

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildPreview(PartialGuild):
    """Preview information for a discoverable guild."""

    features: typing.Sequence[str | GuildFeature] = attrs.field(eq=False, hash=False, repr=False)
    splash_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    discovery_splash_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    emojis: typing.Mapping[snowflakes.Snowflake, emojis_.KnownCustomEmoji] = attrs.field(
        eq=False, hash=False, repr=False
    )
    approximate_active_member_count: int = attrs.field(eq=False, hash=False, repr=True)
    approximate_member_count: int = attrs.field(eq=False, hash=False, repr=True)
    description: str | None = attrs.field(eq=False, hash=False, repr=False)

    def make_discovery_splash_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the discovery splash URL, if set."""
        if self.discovery_splash_hash is None:
            return None
        return routes.CDN_GUILD_DISCOVERY_SPLASH.compile_to_file(
            urls.CDN_URL,
            guild_id=self.id,
            hash=self.discovery_splash_hash,
            size=size,
            file_format=file_format,
            lossless=lossless,
        )

    def make_splash_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the invite splash URL, if set."""
        if self.splash_hash is None:
            return None
        return routes.CDN_GUILD_SPLASH.compile_to_file(
            urls.CDN_URL, guild_id=self.id, hash=self.splash_hash, size=size, file_format=file_format, lossless=lossless
        )


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Guild(PartialGuild):
    """A fully resolved guild model."""

    features: typing.Sequence[str | GuildFeature] = attrs.field(eq=False, hash=False, repr=False)
    incidents: GuildIncidents = attrs.field(eq=False, hash=False, repr=False)
    application_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    afk_channel_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    afk_timeout: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    banner_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    default_message_notifications: GuildMessageNotificationsLevel | int = attrs.field(eq=False, hash=False, repr=False)
    description: str | None = attrs.field(eq=False, hash=False, repr=False)
    discovery_splash_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    explicit_content_filter: GuildExplicitContentFilterLevel | int = attrs.field(eq=False, hash=False, repr=False)
    is_widget_enabled: bool | None = attrs.field(eq=False, hash=False, repr=False)
    max_video_channel_users: int | None = attrs.field(eq=False, hash=False, repr=False)
    mfa_level: GuildMFALevel | int = attrs.field(eq=False, hash=False, repr=False)
    owner_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    preferred_locale: str | locales.Locale = attrs.field(eq=False, hash=False, repr=False)
    premium_subscription_count: int | None = attrs.field(eq=False, hash=False, repr=False)
    premium_tier: GuildPremiumTier | int = attrs.field(eq=False, hash=False, repr=False)
    public_updates_channel_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    rules_channel_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    splash_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    system_channel_flags: GuildSystemChannelFlag = attrs.field(eq=False, hash=False, repr=False)
    system_channel_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    vanity_url_code: str | None = attrs.field(eq=False, hash=False, repr=False)
    verification_level: GuildVerificationLevel | int = attrs.field(eq=False, hash=False, repr=False)
    widget_channel_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    nsfw_level: GuildNSFWLevel = attrs.field(eq=False, hash=False, repr=False)

    @property
    def invites_disabled(self) -> bool:
        """Whether invites are temporarily or permanently disabled."""
        return self.incidents.invites_disabled_until is not None or GuildFeature.INVITES_DISABLED in self.features

    def get_members(self) -> typing.Mapping[snowflakes.Snowflake, Member]:
        if not isinstance(self.app, traits.CacheAware):
            return {}
        return self.app.cache.get_members_view_for_guild(self.id)

    def get_presences(self) -> typing.Mapping[snowflakes.Snowflake, presences_.MemberPresence]:
        if not isinstance(self.app, traits.CacheAware):
            return {}
        return self.app.cache.get_presences_view_for_guild(self.id)

    def get_channels(self) -> typing.Mapping[snowflakes.Snowflake, channels_.PermissibleGuildChannel]:
        if not isinstance(self.app, traits.CacheAware):
            return {}
        return self.app.cache.get_guild_channels_view_for_guild(self.id)

    def get_voice_states(self) -> typing.Mapping[snowflakes.Snowflake, voices_.VoiceState]:
        if not isinstance(self.app, traits.CacheAware):
            return {}
        return self.app.cache.get_voice_states_view_for_guild(self.id)

    def get_emojis(self) -> typing.Mapping[snowflakes.Snowflake, emojis_.KnownCustomEmoji]:
        if not isinstance(self.app, traits.CacheAware):
            return {}
        return self.app.cache.get_emojis_view_for_guild(self.id)

    def get_stickers(self) -> typing.Mapping[snowflakes.Snowflake, stickers.GuildSticker]:
        if not isinstance(self.app, traits.CacheAware):
            return {}
        return self.app.cache.get_stickers_view_for_guild(self.id)

    def get_roles(self) -> typing.Mapping[snowflakes.Snowflake, Role]:
        if not isinstance(self.app, traits.CacheAware):
            return {}
        return self.app.cache.get_roles_view_for_guild(self.id)

    def make_banner_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the guild banner URL, if set."""
        if self.banner_hash is None:
            return None
        selected_format = file_format
        if not selected_format:
            selected_format = "GIF" if self.banner_hash.startswith("a_") else "PNG"
        return routes.CDN_GUILD_BANNER.compile_to_file(
            urls.CDN_URL,
            guild_id=self.id,
            hash=self.banner_hash,
            size=size,
            file_format=selected_format,
            lossless=lossless,
        )

    def make_discovery_splash_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the discovery splash URL, if set."""
        if self.discovery_splash_hash is None:
            return None
        return routes.CDN_GUILD_DISCOVERY_SPLASH.compile_to_file(
            urls.CDN_URL,
            guild_id=self.id,
            hash=self.discovery_splash_hash,
            size=size,
            file_format=file_format,
            lossless=lossless,
        )

    def make_splash_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the invite splash URL, if set."""
        if self.splash_hash is None:
            return None
        return routes.CDN_GUILD_SPLASH.compile_to_file(
            urls.CDN_URL, guild_id=self.id, hash=self.splash_hash, size=size, file_format=file_format, lossless=lossless
        )

    def get_channel(
        self, channel: snowflakes.SnowflakeishOr[channels_.PartialChannel]
    ) -> channels_.PermissibleGuildChannel | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        channel_ = self.app.cache.get_guild_channel(channel)
        if channel_ and channel_.guild_id == self.id:
            return channel_
        return None

    def get_member(self, user: snowflakes.SnowflakeishOr[users.PartialUser]) -> Member | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_member(self.id, user)

    def get_my_member(self) -> Member | None:
        if not isinstance(self.app, traits.ShardAware):
            return None
        me = self.app.get_me()
        if me is None:
            return None
        return self.get_member(me.id)

    def get_presence(self, user: snowflakes.SnowflakeishOr[users.PartialUser]) -> presences_.MemberPresence | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_presence(self.id, user)

    def get_voice_state(self, user: snowflakes.SnowflakeishOr[users.PartialUser]) -> voices_.VoiceState | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        return self.app.cache.get_voice_state(self.id, user)

    def get_emoji(self, emoji: snowflakes.SnowflakeishOr[emojis_.CustomEmoji]) -> emojis_.KnownCustomEmoji | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        emoji_ = self.app.cache.get_emoji(emoji)
        if emoji_ and emoji_.guild_id == self.id:
            return emoji_
        return None

    def get_sticker(self, sticker: snowflakes.SnowflakeishOr[stickers.GuildSticker]) -> stickers.GuildSticker | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        sticker_ = self.app.cache.get_sticker(sticker)
        if sticker_ and sticker_.guild_id == self.id:
            return sticker_
        return None

    def get_role(self, role: snowflakes.SnowflakeishOr[PartialRole]) -> Role | None:
        if not isinstance(self.app, traits.CacheAware):
            return None
        role_ = self.app.cache.get_role(role)
        if role_ and role_.guild_id == self.id:
            return role_
        return None

    async def fetch_owner(self) -> Member:
        """Fetch the guild owner as a member."""
        return await self.app.rest.fetch_member(self.id, self.owner_id)

    async def fetch_widget_channel(self) -> channels_.GuildChannel | None:
        if not self.widget_channel_id:
            return None
        widget_channel = await self.app.rest.fetch_channel(self.widget_channel_id)
        assert isinstance(widget_channel, channels_.GuildChannel)
        return widget_channel

    async def fetch_afk_channel(self) -> channels_.GuildVoiceChannel | None:
        if not self.afk_channel_id:
            return None
        afk_channel = await self.app.rest.fetch_channel(self.afk_channel_id)
        assert isinstance(afk_channel, channels_.GuildVoiceChannel)
        return afk_channel

    async def fetch_system_channel(self) -> channels_.GuildTextChannel | None:
        if not self.system_channel_id:
            return None
        system_channel = await self.app.rest.fetch_channel(self.system_channel_id)
        assert isinstance(system_channel, channels_.GuildTextChannel)
        return system_channel

    async def fetch_rules_channel(self) -> channels_.GuildTextChannel | None:
        if not self.rules_channel_id:
            return None
        rules_channel = await self.app.rest.fetch_channel(self.rules_channel_id)
        assert isinstance(rules_channel, channels_.GuildTextChannel)
        return rules_channel

    async def fetch_public_updates_channel(self) -> channels_.GuildTextChannel | None:
        if not self.public_updates_channel_id:
            return None
        updates_channel = await self.app.rest.fetch_channel(self.public_updates_channel_id)
        assert isinstance(updates_channel, channels_.GuildTextChannel)
        return updates_channel


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class RESTGuild(Guild):
    """Guild returned by REST endpoints with embedded collections."""

    emojis: typing.Mapping[snowflakes.Snowflake, emojis_.KnownCustomEmoji] = attrs.field(
        eq=False, hash=False, repr=False
    )
    stickers: typing.Mapping[snowflakes.Snowflake, stickers.GuildSticker] = attrs.field(
        eq=False, hash=False, repr=False
    )
    roles: typing.Mapping[snowflakes.Snowflake, Role] = attrs.field(eq=False, hash=False, repr=False)
    approximate_active_member_count: int | None = attrs.field(eq=False, hash=False, repr=False)
    approximate_member_count: int | None = attrs.field(eq=False, hash=False, repr=False)
    max_presences: int | None = attrs.field(eq=False, hash=False, repr=False)
    max_members: int = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GatewayGuild(Guild):
    """Guild received through the gateway."""

    is_large: bool | None = attrs.field(eq=False, hash=False, repr=False)
    joined_at: datetime.datetime | None = attrs.field(eq=False, hash=False, repr=False)
    member_count: int | None = attrs.field(eq=False, hash=False, repr=False)
    soundboard_sounds: typing.Sequence[soundboard_.SoundboardSound] = attrs.field(
        eq=False, hash=False, repr=False, factory=tuple
    )
