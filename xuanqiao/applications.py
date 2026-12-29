# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Applications, teams, connections and OAuth2 models."""

# mypy: disable-error-code="override"

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "ActivityInstance",
    "ActivityLocation",
    "ActivityLocationKind",
    "Application",
    "ApplicationContextType",
    "ApplicationEventWebhookStatus",
    "ApplicationEventWebhookType",
    "ApplicationFlags",
    "ApplicationIntegrationConfiguration",
    "ApplicationIntegrationType",
    "ApplicationRoleConnectionMetadataRecord",
    "ApplicationRoleConnectionMetadataRecordType",
    "AuthorizationApplication",
    "AuthorizationInformation",
    "ConnectionVisibility",
    "InviteApplication",
    "OAuth2AuthorizationToken",
    "OAuth2ImplicitToken",
    "OAuth2InstallParameters",
    "OAuth2Scope",
    "OwnApplicationRoleConnection",
    "OwnConnection",
    "OwnGuild",
    "PartialOAuth2Token",
    "Team",
    "TeamMember",
    "TeamMembershipState",
    "TokenType",
    "get_token_id",
)

import base64
import enum
import typing

import attrs
import typing_extensions

from xuanqiao import guilds
from xuanqiao import locales
from xuanqiao import snowflakes
from xuanqiao import undefined
from xuanqiao import urls
from xuanqiao import users
from xuanqiao.intents import FlagMethods
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import colors
    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import permissions_
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import webhooks


class _IntEnum(enum.IntEnum):
    """Integer enum that represents unknown values as pseudo-members."""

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
class ApplicationFlags(FlagMethods):
    """Known application flag bits."""

    VERIFIED_FOR_GUILD_PRESENCES = 1 << 12
    GUILD_PRESENCES_INTENT = 1 << 13
    VERIFIED_FOR_GUILD_MEMBERS_INTENT = 1 << 14
    GUILD_MEMBERS_INTENT = 1 << 15
    VERIFICATION_PENDING_GUILD_LIMIT = 1 << 16
    EMBEDDED = 1 << 17
    MESSAGE_CONTENT_INTENT = 1 << 18
    MESSAGE_CONTENT_INTENT_LIMITED = 1 << 19
    APPLICATION_COMMAND_BADGE = 1 << 23

    def __str__(self) -> str:
        return self.name or str(self.value)


@typing.final
class ApplicationEventWebhookStatus(_IntEnum):
    """Status of an application's event webhooks."""

    DISABLED = 1
    ENABLED = 2
    DISABLED_BY_DISCORD = 3


@typing.final
class ApplicationEventWebhookType(_StrEnum):
    """Event types an application webhook can receive."""

    APPLICATION_AUTHORIZED = "APPLICATION_AUTHORIZED"
    APPLICATION_DEAUTHORIZED = "APPLICATION_DEAUTHORIZED"
    ENTITLEMENT_CREATE = "ENTITLEMENT_CREATE"
    ENTITLEMENT_UPDATE = "ENTITLEMENT_UPDATE"
    ENTITLEMENT_DELETE = "ENTITLEMENT_DELETE"
    QUEST_USER_ENROLLMENT = "QUEST_USER_ENROLLMENT"
    LOBBY_MESSAGE_CREATE = "LOBBY_MESSAGE_CREATE"
    LOBBY_MESSAGE_UPDATE = "LOBBY_MESSAGE_UPDATE"
    LOBBY_MESSAGE_DELETE = "LOBBY_MESSAGE_DELETE"
    GAME_DIRECT_MESSAGE_CREATE = "GAME_DIRECT_MESSAGE_CREATE"
    GAME_DIRECT_MESSAGE_UPDATE = "GAME_DIRECT_MESSAGE_UPDATE"
    GAME_DIRECT_MESSAGE_DELETE = "GAME_DIRECT_MESSAGE_DELETE"


@typing.final
class OAuth2Scope(_StrEnum):
    """OAuth2 scopes supported by Discord."""

    ACTIVITIES_READ = "activities.read"
    ACTIVITIES_WRITE = "activities.write"
    APPLICATIONS_BUILDS_READ = "applications.builds.read"
    APPLICATIONS_BUILDS_UPLOAD = "applications.builds.upload"
    APPLICATIONS_COMMANDS = "applications.commands"
    APPLICATIONS_COMMANDS_UPDATE = "applications.commands.update"
    APPLICATIONS_COMMANDS_PERMISSION_UPDATE = "applications.commands.permissions.update"
    APPLICATIONS_ENTITLEMENTS = "applications.entitlements"
    APPLICATIONS_STORE_UPDATE = "applications.store.update"
    BOT = "bot"
    CONNECTIONS = "connections"
    DM_CHANNELS_READ = "dm_channels.read"
    EMAIL = "email"
    GROUP_DM_JOIN = "gdm.join"
    GUILDS = "guilds"
    GUILDS_JOIN = "guilds.join"
    IDENTIFY = "identify"
    IDENTIFY_PREMIUM = "identify.premium"
    RELATIONSHIPS_READ = "relationships.read"
    RPC = "rpc"
    RPC_ACTIVITIES_WRITE = "rpc.activities.write"
    RPC_MESSAGES_READ = "messages.read"
    RPC_NOTIFICATIONS_READ = "rpc.notifications.read"
    RPC_VOICE_READ = "rpc.voice.read"
    RPC_VOICE_WRITE = "rpc.voice.write"
    VOICE = "voice"
    WEBHOOK_INCOMING = "webhook.incoming"
    GUILDS_MEMBERS_READ = "guilds.members.read"
    ROLE_CONNECTIONS_WRITE = "role_connections.write"


@typing.final
class ConnectionVisibility(_IntEnum):
    """Who can see a linked third-party connection."""

    NONE = 0
    EVERYONE = 1


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class OwnConnection:
    """A third-party account connected to the current user."""

    id: str = attrs.field(hash=True, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=True)
    type: str = attrs.field(eq=False, hash=False, repr=True)
    is_revoked: bool = attrs.field(eq=False, hash=False, repr=False)
    integrations: typing.Sequence[guilds.PartialIntegration] = attrs.field(eq=False, hash=False, repr=False)
    is_verified: bool = attrs.field(eq=False, hash=False, repr=False)
    is_friend_sync_enabled: bool = attrs.field(eq=False, hash=False, repr=False)
    is_activity_visible: bool = attrs.field(eq=False, hash=False, repr=False)
    visibility: ConnectionVisibility | int = attrs.field(eq=False, hash=False, repr=True)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class OwnGuild(guilds.PartialGuild):
    """A partial guild returned for the current user."""

    features: typing.Sequence[str | guilds.GuildFeature] = attrs.field(eq=False, hash=False, repr=False)
    is_owner: bool = attrs.field(eq=False, hash=False, repr=True)
    my_permissions: permissions_.Permissions = attrs.field(eq=False, hash=False, repr=False)
    approximate_member_count: int = attrs.field(eq=False, hash=False, repr=True)
    approximate_active_member_count: int = attrs.field(eq=False, hash=False, repr=True)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class OwnApplicationRoleConnection:
    """Role connection metadata for the current user."""

    platform_name: str | None = attrs.field(eq=True, hash=True, repr=True)
    platform_username: str | None = attrs.field(eq=True, hash=True, repr=True)
    metadata: typing.Mapping[str, str] = attrs.field(eq=False, hash=False, repr=False)


@typing.final
class TeamMembershipState(_IntEnum):
    """State of a team member's invitation."""

    INVITED = 1
    ACCEPTED = 2


@attrs_extensions.with_copy
@attrs.define(eq=False, kw_only=True, weakref_slot=False)
class TeamMember(users.User):
    """A user belonging to a developer team."""

    membership_state: TeamMembershipState | int = attrs.field(repr=False)
    permissions: typing.Sequence[str] = attrs.field(repr=False)
    role: str | None = attrs.field(repr=False, default=None)
    team_id: snowflakes.Snowflake = attrs.field(repr=True)
    user: users.User = attrs.field(repr=True)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.user.app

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
    def banner_hash(self) -> str | None:
        return self.user.banner_hash

    @property
    @typing_extensions.override
    def accent_color(self) -> colors.Color | None:
        return self.user.accent_color

    @property
    @typing_extensions.override
    def discriminator(self) -> str:
        return self.user.discriminator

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

    @property
    @typing_extensions.override
    def username(self) -> str:
        return self.user.username

    @property
    @typing_extensions.override
    def global_name(self) -> str | None:
        return self.user.global_name

    @property
    @typing_extensions.override
    def primary_guild(self) -> users.PrimaryGuild | None:
        return self.user.primary_guild

    @typing_extensions.override
    def __str__(self) -> str:
        return str(self.user)

    @typing_extensions.override
    def __hash__(self) -> int:
        return hash(self.user)

    @typing_extensions.override
    def __eq__(self, other: object) -> bool:
        return self.user == other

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


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Team(snowflakes.Unique):
    """A Discord developer team and its members."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    name: str = attrs.field(hash=False, eq=False, repr=True)
    icon_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    members: typing.Mapping[snowflakes.Snowflake, TeamMember] = attrs.field(eq=False, hash=False, repr=False)
    owner_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)

    @typing_extensions.override
    def __str__(self) -> str:
        return f"Team {self.name} ({self.id})"

    def make_icon_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the team icon URL, if an icon is set."""
        if self.icon_hash is None:
            return None

        return routes.CDN_TEAM_ICON.compile_to_file(
            urls.CDN_URL, team_id=self.id, hash=self.icon_hash, size=size, file_format=file_format, lossless=lossless
        )

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class InviteApplication(guilds.PartialApplication):
    """Application information embedded in an invite."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    cover_image_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    public_key: bytes = attrs.field(eq=False, hash=False, repr=False)

    def make_cover_image_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the rich presence cover image URL, if set."""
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


@typing.final
class ActivityLocationKind(_StrEnum):
    """Where an activity instance is running."""

    GUILD_CHANNEL = "gc"
    PRIVATE_CHANNEL = "pc"


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ActivityLocation:
    """Location hosting an activity instance."""

    id: str = attrs.field(hash=True, repr=True)
    kind: ActivityLocationKind | str = attrs.field(eq=False, hash=False, repr=True)
    channel_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    guild_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ActivityInstance:
    """A live embedded application activity instance."""

    application_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    instance_id: str = attrs.field(hash=True, repr=True)
    launch_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    location: ActivityLocation = attrs.field(eq=False, hash=False, repr=True)
    users: typing.Sequence[snowflakes.Snowflake] = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ApplicationInstallParameters:
    """OAuth2 parameters used to install an application."""

    scopes: typing.Sequence[str] = attrs.field(eq=True, repr=False, hash=True)
    permissions: permissions_.Permissions = attrs.field(eq=True, repr=False, hash=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Application(guilds.PartialApplication):
    """A resolved Discord application."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    is_bot_public: bool = attrs.field(eq=False, hash=False, repr=True)
    is_bot_code_grant_required: bool = attrs.field(eq=False, hash=False, repr=False)
    owner: users.User = attrs.field(eq=False, hash=False, repr=True)
    rpc_origins: typing.Sequence[str] | None = attrs.field(eq=False, hash=False, repr=False)
    flags: ApplicationFlags = attrs.field(eq=False, hash=False, repr=False)
    public_key: bytes = attrs.field(eq=False, hash=False, repr=False)
    team: Team | None = attrs.field(eq=False, hash=False, repr=False)
    guild_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    guild: guilds.PartialGuild | None = attrs.field(eq=False, hash=False, repr=False)
    cover_image_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    terms_of_service_url: str | None = attrs.field(eq=False, hash=False, repr=False)
    privacy_policy_url: str | None = attrs.field(eq=False, hash=False, repr=False)
    role_connections_verification_url: str | None = attrs.field(eq=False, hash=False, repr=False)
    custom_install_url: str | None = attrs.field(eq=False, hash=False, repr=False)
    tags: typing.Sequence[str] = attrs.field(eq=False, hash=False, repr=False)
    install_parameters: ApplicationInstallParameters | None = attrs.field(eq=False, hash=False, repr=False)
    approximate_guild_count: int = attrs.field(eq=False, hash=False, repr=False)
    approximate_user_install_count: int = attrs.field(eq=False, hash=False, repr=False)
    integration_types_config: typing.Mapping[ApplicationIntegrationType, ApplicationIntegrationConfiguration] = (
        attrs.field(eq=False, hash=False, repr=False)
    )
    event_webhooks_url: str | None = attrs.field(eq=False, hash=False, repr=False)
    event_webhooks_status: ApplicationEventWebhookStatus | int = attrs.field(eq=False, hash=False, repr=False)
    event_webhooks_types: typing.Sequence[ApplicationEventWebhookType | str] = attrs.field(
        eq=False, hash=False, repr=False
    )

    def make_cover_image_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the rich presence cover image URL, if set."""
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


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class AuthorizationApplication(guilds.PartialApplication):
    """Application attached to OAuth2 authorization information."""

    public_key: bytes = attrs.field(eq=False, hash=False, repr=False)
    is_bot_public: bool | None = attrs.field(eq=False, hash=False, repr=True)
    is_bot_code_grant_required: bool | None = attrs.field(eq=False, hash=False, repr=False)
    terms_of_service_url: str | None = attrs.field(eq=False, hash=False, repr=False)
    privacy_policy_url: str | None = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AuthorizationInformation:
    """Data returned by the current-authorization information endpoint."""

    application: AuthorizationApplication = attrs.field(hash=False, repr=True)
    expires_at: datetime.datetime = attrs.field(hash=False, repr=True)
    scopes: typing.Sequence[OAuth2Scope | str] = attrs.field(hash=False, repr=True)
    user: users.User | None = attrs.field(hash=False, repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialOAuth2Token:
    """OAuth2 token fields shared by client-credentials tokens."""

    access_token: str = attrs.field(hash=True, repr=False)
    token_type: TokenType | str = attrs.field(eq=False, hash=False, repr=True)
    expires_in: datetime.timedelta = attrs.field(eq=False, hash=False, repr=True)
    scopes: typing.Sequence[OAuth2Scope | str] = attrs.field(eq=False, hash=False, repr=True)

    @typing_extensions.override
    def __str__(self) -> str:
        return self.access_token


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class OAuth2AuthorizationToken(PartialOAuth2Token):
    """Token returned by the OAuth2 authorization-code grant flow."""

    refresh_token: str = attrs.field(eq=False, hash=False, repr=False)
    webhook: webhooks.IncomingWebhook | None = attrs.field(eq=False, hash=False, repr=True)
    guild: guilds.RESTGuild | None = attrs.field(eq=False, hash=False, repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class OAuth2ImplicitToken(PartialOAuth2Token):
    """Token returned by the OAuth2 implicit grant flow."""

    state: str | None = attrs.field(eq=False, hash=False, repr=False)


@typing.final
class TokenType(_StrEnum):
    """Authorization header token prefixes."""

    BOT = "Bot"
    BASIC = "Basic"
    BEARER = "Bearer"


@typing.final
class ApplicationRoleConnectionMetadataRecordType(_IntEnum):
    """Comparison operators for role connection metadata."""

    INTEGER_LESS_THAN_OR_EQUAL = 1
    INTEGER_GREATER_THAN_OR_EQUAL = 2
    INTEGER_EQUAL = 3
    INTEGER_NOT_EQUAL = 4
    DATETIME_LESS_THAN_OR_EQUAL = 5
    DATETIME_GREATER_THAN_OR_EQUAL = 6
    BOOLEAN_EQUAL = 7
    BOOLEAN_NOT_EQUAL = 8


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ApplicationRoleConnectionMetadataRecord:
    """A metadata field definition for application role connections."""

    type: ApplicationRoleConnectionMetadataRecordType | int = attrs.field(eq=False, hash=False, repr=False)
    key: str = attrs.field(eq=True, hash=True, repr=False)
    name: str = attrs.field(eq=False, hash=False, repr=True)
    description: str = attrs.field(eq=False, hash=False, repr=True)
    name_localizations: typing.Mapping[locales.Locale | str, str] = attrs.field(
        eq=False,
        hash=False,
        repr=False,
        factory=typing.cast("typing.Callable[[], dict[locales.Locale | str, str]]", dict),
    )
    description_localizations: typing.Mapping[locales.Locale | str, str] = attrs.field(
        eq=False,
        hash=False,
        repr=False,
        factory=typing.cast("typing.Callable[[], dict[locales.Locale | str, str]]", dict),
    )


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ApplicationIntegrationConfiguration:
    """Install configuration for one application integration type."""

    oauth2_install_parameters: OAuth2InstallParameters | None = attrs.field(eq=False, hash=False, repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class OAuth2InstallParameters:
    """Scopes and permissions requested during application installation."""

    scopes: typing.Sequence[OAuth2Scope] = attrs.field(eq=False, hash=False, repr=True)
    permissions: permissions_.Permissions = attrs.field(eq=False, hash=False, repr=True)


@typing.final
class ApplicationIntegrationType(_IntEnum):
    """Contexts in which an application can be installed."""

    GUILD_INSTALL = 0
    USER_INSTALL = 1


@typing.final
class ApplicationContextType(_IntEnum):
    """Contexts in which an application command can run."""

    GUILD = 0
    BOT_DM = 1
    PRIVATE_CHANNEL = 2


def get_token_id(token: str) -> snowflakes.Snowflake:
    """Extract the bot user ID encoded in the first segment of a token."""
    try:
        segment = token.split(".", 1)[0]
        segment += "=" * (len(segment) % 4)
        return snowflakes.Snowflake(base64.b64decode(segment))
    except (TypeError, ValueError, IndexError) as exc:
        msg = "Unexpected token format"
        raise ValueError(msg) from exc
