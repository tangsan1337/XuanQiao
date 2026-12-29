# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Invite, vanity URL and invite metadata models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "Invite",
    "InviteCode",
    "InviteFlags",
    "InviteGuild",
    "InviteRole",
    "InviteTargetUsersJobStatus",
    "InviteTargetUsersJobStatusCode",
    "InviteType",
    "InviteWithMetadata",
    "TargetType",
    "VanityURL",
)

import abc
import enum
import typing

import attrs

from xuanqiao import guilds
from xuanqiao import undefined
from xuanqiao import urls
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import applications
    from xuanqiao._typing_facade import channels
    from xuanqiao._typing_facade import colors_
    from xuanqiao._typing_facade import colours_
    from xuanqiao._typing_facade import emojis_
    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import scheduled_events_
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users


class _InviteIntEnum(enum.IntEnum):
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
class TargetType(_InviteIntEnum):
    """Target type of an invite."""

    STREAM = 1
    EMBEDDED_APPLICATION = 2


@typing.final
class InviteType(_InviteIntEnum):
    """Destination type of an invite."""

    GUILD = 0
    GROUP_DM = 1
    FRIEND = 2


@typing.final
class InviteFlags(enum.IntFlag):
    """Flags describing an invite."""

    NONE = 0
    IS_GUEST_INVITE = 1 << 0

    def __str__(self) -> str:
        return self.name or str(self.value)


@typing.final
class InviteTargetUsersJobStatusCode(_InviteIntEnum):
    """Processing status of an invite target users import job."""

    UNSPECIFIED = 0
    PROCESSING = 1
    COMPLETED = 2
    FAILED = 3


class InviteCode(abc.ABC):
    """Abstract invite or vanity URL with a string code."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def code(self) -> str:
        """Invite code."""

    def __str__(self) -> str:
        return f"https://discord.gg/{self.code}"


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class VanityURL(InviteCode):
    """A guild's vanity invite URL."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _code: str = attrs.field(alias="code", hash=True, repr=True)
    uses: int = attrs.field(eq=False, hash=False, repr=True)

    @property
    def code(self) -> str:
        return self._code

    @code.setter
    def code(self, value: str) -> None:
        self._code = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class InviteGuild(guilds.PartialGuild):
    """Partial guild information attached to an invite."""

    features: typing.Sequence[str | guilds.GuildFeature] = attrs.field(eq=False, hash=False, repr=False)
    splash_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    banner_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    description: str | None = attrs.field(eq=False, hash=False, repr=False)
    verification_level: guilds.GuildVerificationLevel | int = attrs.field(eq=False, hash=False, repr=False)
    vanity_url_code: str | None = attrs.field(eq=False, hash=False, repr=True)
    welcome_screen: guilds.WelcomeScreen | None = attrs.field(eq=False, hash=False, repr=False)
    nsfw_level: guilds.GuildNSFWLevel = attrs.field(eq=False, hash=False, repr=False)

    def make_splash_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Generate the guild splash URL, if set."""
        if self.splash_hash is None:
            return None

        return routes.CDN_GUILD_SPLASH.compile_to_file(
            urls.CDN_URL, guild_id=self.id, hash=self.splash_hash, size=size, file_format=file_format, lossless=lossless
        )

    def make_banner_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Generate the guild banner URL, if set."""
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


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class InviteRole(guilds.PartialRole):
    """Partial role assigned when accepting an invite."""

    color: colors_.Color = attrs.field(eq=False, hash=False, repr=True)
    colors: colors_.ColorGradient = attrs.field(eq=False, hash=False, repr=True)
    position: int = attrs.field(eq=False, hash=False, repr=True)
    icon_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    unicode_emoji: emojis_.UnicodeEmoji | None = attrs.field(eq=False, hash=False, repr=False)

    @property
    def colour(self) -> colours_.Colour:
        """British-English alias of :attr:`color`."""
        return self.color

    @property
    def colours(self) -> colours_.ColourGradient:
        """British-English alias of :attr:`colors`."""
        return self.colors

    def make_icon_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Generate the role icon URL, if set."""
        if self.icon_hash is None:
            return None

        return routes.CDN_ROLE_ICON.compile_to_file(
            urls.CDN_URL, role_id=self.id, hash=self.icon_hash, size=size, file_format=file_format, lossless=lossless
        )


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Invite(InviteCode):
    """Invite that adds a user to a guild or group DM."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _code: str = attrs.field(alias="code", hash=True, repr=True)
    type: InviteType | int = attrs.field(eq=False, hash=False, repr=True)
    guild: InviteGuild | None = attrs.field(eq=False, hash=False, repr=False)
    guild_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    channel: channels.PartialChannel | None = attrs.field(eq=False, hash=False, repr=False)
    channel_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    inviter: users.User | None = attrs.field(eq=False, hash=False, repr=False)
    target_type: TargetType | int | None = attrs.field(eq=False, hash=False, repr=False)
    target_user: users.User | None = attrs.field(eq=False, hash=False, repr=False)
    target_application: applications.InviteApplication | None = attrs.field(eq=False, hash=False, repr=False)
    guild_scheduled_event: scheduled_events_.ScheduledEvent | None = attrs.field(eq=False, hash=False, repr=False)
    flags: InviteFlags = attrs.field(eq=False, hash=False, repr=False)
    roles: typing.Sequence[InviteRole] = attrs.field(eq=False, hash=False, repr=False)
    role_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(eq=False, hash=False, repr=False)
    approximate_active_member_count: int | None = attrs.field(eq=False, hash=False, repr=False)
    approximate_member_count: int | None = attrs.field(eq=False, hash=False, repr=False)
    expires_at: datetime.datetime | None = attrs.field(eq=False, hash=False, repr=False)

    @property
    def code(self) -> str:
        return self._code

    @code.setter
    def code(self, value: str) -> None:
        self._code = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class InviteWithMetadata(Invite):
    """Invite enriched with usage and expiry metadata."""

    uses: int = attrs.field(eq=False, hash=False, repr=True)
    max_uses: int | None = attrs.field(eq=False, hash=False, repr=True)
    max_age: datetime.timedelta | None = attrs.field(eq=False, hash=False, repr=False)
    is_temporary: bool = attrs.field(eq=False, hash=False, repr=True)
    created_at: datetime.datetime = attrs.field(eq=False, hash=False, repr=False)
    expires_at: datetime.datetime | None

    @property
    def uses_left(self) -> int | None:
        """Number of uses remaining, or ``None`` when unlimited."""
        if self.max_uses:
            return self.max_uses - self.uses
        return None


@attrs.define(kw_only=True, weakref_slot=False)
class InviteTargetUsersJobStatus:
    """Status of an invite target-users import job."""

    status: InviteTargetUsersJobStatusCode | int = attrs.field(repr=True)
    total_users: int = attrs.field(repr=True)
    processed_users: int = attrs.field(repr=True)
    created_at: datetime.datetime = attrs.field(repr=True)
    completed_at: datetime.datetime | None = attrs.field(repr=True)
    error_message: str | None = attrs.field(repr=True)
