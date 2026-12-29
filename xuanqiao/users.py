# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""User, partial-user and profile-related Discord models."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("OwnUser", "PartialUser", "PremiumType", "PrimaryGuild", "User", "UserFlag")

import abc
import enum
import typing

import attrs
import typing_extensions

from xuanqiao import snowflakes
from xuanqiao import traits
from xuanqiao import undefined
from xuanqiao import urls
from xuanqiao.intents import FlagMethods
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import channels
    from xuanqiao._typing_facade import colors
    from xuanqiao._typing_facade import embeds_
    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import locales
    from xuanqiao._typing_facade import messages
    from xuanqiao._typing_facade import special_endpoints


@typing.final
class UserFlag(FlagMethods):
    """Known account flags shown as profile badges and status indicators."""

    NONE = 0
    DISCORD_EMPLOYEE = 1 << 0
    PARTNERED_SERVER_OWNER = 1 << 1
    HYPESQUAD_EVENTS = 1 << 2
    BUG_HUNTER_LEVEL_1 = 1 << 3
    HYPESQUAD_BRAVERY = 1 << 6
    HYPESQUAD_BRILLIANCE = 1 << 7
    HYPESQUAD_BALANCE = 1 << 8
    EARLY_SUPPORTER = 1 << 9
    TEAM_USER = 1 << 10
    BUG_HUNTER_LEVEL_2 = 1 << 14
    VERIFIED_BOT = 1 << 16
    EARLY_VERIFIED_DEVELOPER = 1 << 17
    DISCORD_CERTIFIED_MODERATOR = 1 << 18
    BOT_HTTP_INTERACTIONS = 1 << 19
    SPAMMER = 1 << 20
    ACTIVE_DEVELOPER = 1 << 22
    PROVISIONAL_ACCOUNT = 1 << 23
    QUARANTINED = 1 << 44
    COLLABORATOR = 1 << 50
    RESTRICTED_COLLABORATOR = 1 << 51

    def __str__(self) -> str:
        return self.name or str(self.value)


class _IntEnum(enum.IntEnum):
    """Integer enum tolerating unknown values as pseudo-members."""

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
class PremiumType(_IntEnum):
    """A user's Nitro subscription tier."""

    NONE = 0
    NITRO_CLASSIC = 1
    NITRO = 2
    NITRO_BASIC = 3


@attrs.define(kw_only=True, weakref_slot=False)
class AvatarDecoration:
    """An avatar decoration assigned to a user."""

    asset_hash: str = attrs.field(repr=True)
    sku_id: snowflakes.Snowflake = attrs.field(repr=True)
    expires_at: datetime.datetime | None = attrs.field(repr=True)

    def make_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF", "APNG"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL:
        """Build the media-proxy URL for this avatar decoration."""
        selected_format = file_format
        if not selected_format:
            selected_format = "APNG" if self.asset_hash.startswith("a_") else "PNG"

        return routes.CDN_AVATAR_DECORATION.compile_to_file(
            urls.MEDIA_PROXY_URL, hash=self.asset_hash, size=size, file_format=selected_format, lossless=lossless
        )


@attrs.define(kw_only=True, weakref_slot=False)
class PrimaryGuild:
    """A user's primary guild identity and badge."""

    identity_guild_id: snowflakes.Snowflake | None = attrs.field(repr=True)
    identity_enabled: bool | None = attrs.field(repr=True)
    tag: str | None = attrs.field(repr=True)
    badge_hash: str | None = attrs.field(repr=True)

    def make_url(
        self,
        *,
        file_format: undefined.UndefinedOr[typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"]] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL:
        """Build the badge URL for this primary guild."""
        selected_format = file_format or "PNG"
        if self.identity_guild_id is None or self.badge_hash is None:
            msg = "Missing identity guild ID and/or badge hash."
            raise ValueError(msg)

        return routes.CDN_PRIMARY_GUILD_BADGE.compile_to_file(
            urls.CDN_URL,
            guild_id=self.identity_guild_id,
            hash=self.badge_hash,
            size=size,
            file_format=selected_format,
            lossless=lossless,
        )


class PartialUser(snowflakes.Unique, abc.ABC):
    """Interface for user objects whose fields may be omitted."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def app(self) -> traits.RESTAware:
        """Client application that models may use for procedures."""

    @property
    @abc.abstractmethod
    def avatar_decoration(self) -> undefined.UndefinedNoneOr[AvatarDecoration]:
        """Avatar decoration for the user, if available."""

    @property
    @abc.abstractmethod
    def avatar_hash(self) -> undefined.UndefinedNoneOr[str]:
        """Avatar hash for the user, if available."""

    @property
    @abc.abstractmethod
    def banner_hash(self) -> undefined.UndefinedNoneOr[str]:
        """Banner hash for the user, if available."""

    @property
    @abc.abstractmethod
    def accent_color(self) -> undefined.UndefinedNoneOr[colors.Color]:
        """Custom banner color for the user, if available."""

    @property
    def accent_colour(self) -> undefined.UndefinedNoneOr[colors.Color]:
        """British-English alias of :attr:`accent_color`."""
        return self.accent_color

    @property
    @abc.abstractmethod
    def discriminator(self) -> undefined.UndefinedOr[str]:
        """Discriminator for the user, if available."""

    @property
    @abc.abstractmethod
    def username(self) -> undefined.UndefinedOr[str]:
        """Username for the user, if available."""

    @property
    @abc.abstractmethod
    def global_name(self) -> undefined.UndefinedNoneOr[str]:
        """Global display name for the user, if available."""

    @property
    def display_name(self) -> undefined.UndefinedNoneOr[str]:
        """Return the user's global name when set, otherwise their username."""
        return self.global_name or self.username

    @property
    @abc.abstractmethod
    def is_bot(self) -> undefined.UndefinedOr[bool]:
        """Whether this user is a bot account."""

    @property
    @abc.abstractmethod
    def is_system(self) -> undefined.UndefinedOr[bool]:
        """Whether this user is a system account."""

    @property
    @abc.abstractmethod
    def flags(self) -> undefined.UndefinedOr[UserFlag]:
        """Account flags set for the user."""

    @property
    @abc.abstractmethod
    def mention(self) -> str:
        """Raw mention string for the user."""

    @property
    @abc.abstractmethod
    def primary_guild(self) -> undefined.UndefinedNoneOr[PrimaryGuild]:
        """The user's primary guild identity."""

    async def fetch_dm_channel(self) -> channels.DMChannel:
        """Fetch the direct-message channel for this user."""
        return await self.app.rest.create_dm_channel(self.id)

    async def fetch_self(self) -> User:
        """Fetch the latest user object for this user's ID."""
        return await self.app.rest.fetch_user(user=self.id)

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
        nonce: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        tts: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        reply: undefined.UndefinedOr[snowflakes.SnowflakeishOr[messages.PartialMessage]] = undefined.UNDEFINED,
        reply_must_exist: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        mentions_everyone: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        mentions_reply: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        user_mentions: undefined.UndefinedOr[snowflakes.SnowflakeishSequence[PartialUser] | bool] = undefined.UNDEFINED,
        role_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool
        ] = undefined.UNDEFINED,
        flags: undefined.UndefinedType | int | messages.MessageFlag = undefined.UNDEFINED,
    ) -> messages.Message:
        """Send a direct message to this user."""
        channel_id = None
        if isinstance(self.app, traits.CacheAware):
            channel_id = self.app.cache.get_dm_channel_id(self.id)

        if channel_id is None:
            channel_id = (await self.fetch_dm_channel()).id

        return await self.app.rest.create_message(
            channel=channel_id,
            content=content,
            attachment=attachment,
            attachments=attachments,
            component=component,
            components=components,
            embed=embed,
            embeds=embeds,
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


class User(PartialUser, abc.ABC):
    """Interface for fully resolved user objects."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        """Client application that models may use for procedures."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def accent_color(self) -> colors.Color | None:
        """Custom banner color for the user, if set."""

    @property
    @typing_extensions.override
    def accent_colour(self) -> colors.Color | None:
        """British-English alias of :attr:`accent_color`."""
        return self.accent_color

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def avatar_decoration(self) -> AvatarDecoration | None:
        """Avatar decoration for the user, if set."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def avatar_hash(self) -> str | None:
        """Avatar hash for the user, if set."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def banner_hash(self) -> str | None:
        """Banner hash for the user, if set."""

    @property
    def default_avatar_url(self) -> files.URL:
        """Build the default avatar URL for this user."""
        if self.discriminator == "0":
            return routes.CDN_DEFAULT_USER_AVATAR.compile_to_file(
                urls.CDN_URL, style=(self.id >> 22) % 6, file_format="PNG"
            )

        return routes.CDN_DEFAULT_USER_AVATAR.compile_to_file(
            urls.CDN_URL, style=int(self.discriminator) % 5, file_format="PNG"
        )

    @property
    def display_avatar_decoration(self) -> AvatarDecoration | None:
        """Avatar decoration shown for the user."""
        return self.avatar_decoration

    @property
    def display_avatar_url(self) -> files.URL:
        """Avatar URL, falling back to the default avatar."""
        return self.make_avatar_url() or self.default_avatar_url

    @property
    def display_banner_url(self) -> files.URL | None:
        """Banner URL shown for the user, if set."""
        return self.make_banner_url()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def discriminator(self) -> str:
        """Legacy four-digit discriminator for the user."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def flags(self) -> UserFlag:
        """Account flags set for the user."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def is_bot(self) -> bool:
        """Whether this user is a bot account."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def is_system(self) -> bool:
        """Whether this user is a system account."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def mention(self) -> str:
        """Raw mention string for the user."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def username(self) -> str:
        """Username for the user."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def global_name(self) -> str | None:
        """Global display name for the user, if set."""

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def primary_guild(self) -> PrimaryGuild | None:
        """The user's primary guild identity."""

    def make_avatar_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the custom avatar URL for this user, if set."""
        if self.avatar_hash is None:
            return None

        selected_format = file_format
        if not selected_format:
            selected_format = "GIF" if self.avatar_hash.startswith("a_") else "PNG"

        return routes.CDN_USER_AVATAR.compile_to_file(
            urls.CDN_URL,
            user_id=self.id,
            hash=self.avatar_hash,
            size=size,
            file_format=selected_format,
            lossless=lossless,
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
        """Build the custom banner URL for this user, if set."""
        if self.banner_hash is None:
            return None

        selected_format = file_format
        if not selected_format:
            selected_format = "GIF" if self.banner_hash.startswith("a_") else "PNG"

        return routes.CDN_USER_BANNER.compile_to_file(
            urls.CDN_URL,
            user_id=self.id,
            hash=self.banner_hash,
            size=size,
            file_format=selected_format,
            lossless=lossless,
        )


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialUserImpl(PartialUser):
    """Concrete partial user whose fields may be undefined."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    _app: traits.RESTAware = attrs.field(
        alias="app", repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _discriminator: undefined.UndefinedOr[str] = attrs.field(alias="discriminator", eq=False, hash=False, repr=True)
    _username: undefined.UndefinedOr[str] = attrs.field(alias="username", eq=False, hash=False, repr=True)
    _global_name: undefined.UndefinedNoneOr[str] = attrs.field(alias="global_name", eq=False, hash=False, repr=True)
    _avatar_decoration: undefined.UndefinedNoneOr[AvatarDecoration] = attrs.field(
        alias="avatar_decoration", eq=False, hash=False, repr=False
    )
    _avatar_hash: undefined.UndefinedNoneOr[str] = attrs.field(alias="avatar_hash", eq=False, hash=False, repr=False)
    _banner_hash: undefined.UndefinedNoneOr[str] = attrs.field(alias="banner_hash", eq=False, hash=False, repr=False)
    _accent_color: undefined.UndefinedNoneOr[colors.Color] = attrs.field(
        alias="accent_color", eq=False, hash=False, repr=False
    )
    _is_bot: undefined.UndefinedOr[bool] = attrs.field(alias="is_bot", eq=False, hash=False, repr=True)
    _is_system: undefined.UndefinedOr[bool] = attrs.field(alias="is_system", eq=False, hash=False, repr=True)
    _flags: undefined.UndefinedOr[UserFlag] = attrs.field(alias="flags", eq=False, hash=False, repr=True)
    _primary_guild: undefined.UndefinedNoneOr[PrimaryGuild] = attrs.field(
        alias="primary_guild", eq=False, hash=False, repr=True
    )

    @property
    @typing_extensions.override
    def mention(self) -> str:
        """Raw mention string for the user."""
        return f"<@{self.id}>"

    @typing_extensions.override
    def __str__(self) -> str:
        username = self.username
        discriminator = self.discriminator
        if isinstance(username, undefined.UndefinedType) or isinstance(discriminator, undefined.UndefinedType):
            return f"Partial user ID {self.id}"
        if discriminator == "0":
            return username
        return f"{username}#{discriminator}"

    @property
    def username(self) -> undefined.UndefinedOr[str]:
        return self._username

    @username.setter
    def username(self, value: undefined.UndefinedOr[str]) -> None:
        self._username = value

    @property
    def primary_guild(self) -> undefined.UndefinedNoneOr[PrimaryGuild]:
        return self._primary_guild

    @primary_guild.setter
    def primary_guild(self, value: undefined.UndefinedNoneOr[PrimaryGuild]) -> None:
        self._primary_guild = value

    @property
    def is_system(self) -> undefined.UndefinedOr[bool]:
        return self._is_system

    @is_system.setter
    def is_system(self, value: undefined.UndefinedOr[bool]) -> None:
        self._is_system = value

    @property
    def is_bot(self) -> undefined.UndefinedOr[bool]:
        return self._is_bot

    @is_bot.setter
    def is_bot(self, value: undefined.UndefinedOr[bool]) -> None:
        self._is_bot = value

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value

    @property
    def global_name(self) -> undefined.UndefinedNoneOr[str]:
        return self._global_name

    @global_name.setter
    def global_name(self, value: undefined.UndefinedNoneOr[str]) -> None:
        self._global_name = value

    @property
    def flags(self) -> undefined.UndefinedOr[UserFlag]:
        return self._flags

    @flags.setter
    def flags(self, value: undefined.UndefinedOr[UserFlag]) -> None:
        self._flags = value

    @property
    def discriminator(self) -> undefined.UndefinedOr[str]:
        return self._discriminator

    @discriminator.setter
    def discriminator(self, value: undefined.UndefinedOr[str]) -> None:
        self._discriminator = value

    @property
    def banner_hash(self) -> undefined.UndefinedNoneOr[str]:
        return self._banner_hash

    @banner_hash.setter
    def banner_hash(self, value: undefined.UndefinedNoneOr[str]) -> None:
        self._banner_hash = value

    @property
    def avatar_hash(self) -> undefined.UndefinedNoneOr[str]:
        return self._avatar_hash

    @avatar_hash.setter
    def avatar_hash(self, value: undefined.UndefinedNoneOr[str]) -> None:
        self._avatar_hash = value

    @property
    def avatar_decoration(self) -> undefined.UndefinedNoneOr[AvatarDecoration]:
        return self._avatar_decoration

    @avatar_decoration.setter
    def avatar_decoration(self, value: undefined.UndefinedNoneOr[AvatarDecoration]) -> None:
        self._avatar_decoration = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value

    @property
    def accent_color(self) -> undefined.UndefinedNoneOr[colors.Color]:
        return self._accent_color

    @accent_color.setter
    def accent_color(self, value: undefined.UndefinedNoneOr[colors.Color]) -> None:
        self._accent_color = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class UserImpl(PartialUserImpl, User):
    """Concrete implementation of a fully resolved user."""

    @property
    def discriminator(self) -> str:
        return typing.cast("str", self._discriminator)

    @discriminator.setter
    def discriminator(self, value: undefined.UndefinedOr[str]) -> None:
        self._discriminator = value

    @property
    def username(self) -> str:
        return typing.cast("str", self._username)

    @username.setter
    def username(self, value: undefined.UndefinedOr[str]) -> None:
        self._username = value

    @property
    def global_name(self) -> str | None:
        return typing.cast("str | None", self._global_name)

    @global_name.setter
    def global_name(self, value: undefined.UndefinedNoneOr[str]) -> None:
        self._global_name = value

    @property
    def avatar_decoration(self) -> AvatarDecoration | None:
        return typing.cast("AvatarDecoration | None", self._avatar_decoration)

    @avatar_decoration.setter
    def avatar_decoration(self, value: undefined.UndefinedNoneOr[AvatarDecoration]) -> None:
        self._avatar_decoration = value

    @property
    def avatar_hash(self) -> str | None:
        return typing.cast("str | None", self._avatar_hash)

    @avatar_hash.setter
    def avatar_hash(self, value: undefined.UndefinedNoneOr[str]) -> None:
        self._avatar_hash = value

    @property
    def banner_hash(self) -> str | None:
        return typing.cast("str | None", self._banner_hash)

    @banner_hash.setter
    def banner_hash(self, value: undefined.UndefinedNoneOr[str]) -> None:
        self._banner_hash = value

    @property
    def accent_color(self) -> colors.Color | None:
        return typing.cast("colors.Color | None", self._accent_color)

    @accent_color.setter
    def accent_color(self, value: undefined.UndefinedNoneOr[colors.Color]) -> None:
        self._accent_color = value

    @property
    def is_bot(self) -> bool:
        return typing.cast("bool", self._is_bot)

    @is_bot.setter
    def is_bot(self, value: undefined.UndefinedOr[bool]) -> None:
        self._is_bot = value

    @property
    def is_system(self) -> bool:
        return typing.cast("bool", self._is_system)

    @is_system.setter
    def is_system(self, value: undefined.UndefinedOr[bool]) -> None:
        self._is_system = value

    @property
    def flags(self) -> UserFlag:
        return typing.cast("UserFlag", self._flags)

    @flags.setter
    def flags(self, value: undefined.UndefinedOr[UserFlag]) -> None:
        self._flags = value

    @property
    def primary_guild(self) -> PrimaryGuild | None:
        return typing.cast("PrimaryGuild | None", self._primary_guild)

    @primary_guild.setter
    def primary_guild(self, value: undefined.UndefinedNoneOr[PrimaryGuild]) -> None:
        self._primary_guild = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class OwnUser(UserImpl):
    """A user with extended OAuth2 and account settings fields."""

    is_mfa_enabled: bool = attrs.field(eq=False, hash=False, repr=False)
    locale: str | locales.Locale | None = attrs.field(eq=False, hash=False, repr=False)
    is_verified: bool | None = attrs.field(eq=False, hash=False, repr=False)
    email: str | None = attrs.field(eq=False, hash=False, repr=False)
    premium_type: PremiumType | int | None = attrs.field(eq=False, hash=False, repr=False)

    @typing_extensions.override
    async def fetch_self(self) -> OwnUser:
        """Fetch the latest account object for the current user."""
        return await self.app.rest.fetch_my_user()

    @typing_extensions.override
    async def fetch_dm_channel(self) -> typing.NoReturn:
        """Raise because a user cannot open a DM channel with themselves."""
        msg = "Unable to fetch your own DM channel"
        raise TypeError(msg)

    @typing_extensions.override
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
        nonce: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        tts: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        reply: undefined.UndefinedOr[snowflakes.SnowflakeishOr[messages.PartialMessage]] = undefined.UNDEFINED,
        reply_must_exist: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        mentions_everyone: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        mentions_reply: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        user_mentions: undefined.UndefinedOr[snowflakes.SnowflakeishSequence[PartialUser] | bool] = undefined.UNDEFINED,
        role_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool
        ] = undefined.UNDEFINED,
        flags: undefined.UndefinedType | int | messages.MessageFlag = undefined.UNDEFINED,
    ) -> typing.NoReturn:
        """Raise because a user cannot send a direct message to themselves."""
        msg = "Unable to send a DM to yourself"
        raise TypeError(msg)
