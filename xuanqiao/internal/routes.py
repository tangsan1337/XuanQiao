# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""REST and CDN route templates, compilation and route constants."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("CDNRoute", "CompiledRoute", "Route")

import math
import re
import typing
import urllib.parse

import attrs
import typing_extensions

from xuanqiao import files
from xuanqiao import undefined
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import data_binding

HASH_SEPARATOR: typing.Final[str] = ";"
PARAM_REGEX: typing.Final[typing.Pattern[str]] = re.compile(r"{(\w+)}")
MAJOR_PARAM_COMBOS: typing.Mapping[frozenset[str], typing.Callable[[typing.Mapping[str, str]], str]] = {
    frozenset(("channel",)): lambda data: data["channel"],
    frozenset(("guild",)): lambda data: data["guild"],
    frozenset(("webhook", "token")): lambda data: data["webhook"] + ":" + data["token"],
    frozenset(("webhook",)): lambda data: data["webhook"],
}


@typing.final
@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, weakref_slot=False)
class CompiledRoute:
    """A concrete route produced from a :class:`Route` template."""

    major_param_hash: str = attrs.field()
    route: Route = attrs.field()
    compiled_path: str = attrs.field()

    @property
    def method(self) -> str:
        """HTTP method of the route."""
        return self.route.method

    def create_url(self, base_url: str) -> str:
        """Join the base URL and compiled path."""
        return base_url + self.compiled_path

    def create_real_bucket_hash(self, initial_bucket_hash: str, authentication_hash: str) -> str:
        """Combine an initial bucket hash, auth hash and major parameter hash."""
        return f"{initial_bucket_hash}{HASH_SEPARATOR}{authentication_hash}{HASH_SEPARATOR}{self.major_param_hash}"

    @typing_extensions.override
    def __str__(self) -> str:
        return f"{self.method} {self.compiled_path}"


@typing.final
@attrs_extensions.with_copy
@attrs.define(hash=False, eq=False, weakref_slot=False)
class Route:
    """Templated API endpoint with optional rate-limit bucket parameters."""

    method: str = attrs.field()
    path_template: str = attrs.field()
    major_params: frozenset[str] | None = attrs.field(repr=False, init=False, default=None)
    ratelimit_hash: int | None = attrs.field(repr=False, default=None)
    has_ratelimits: bool = attrs.field(repr=False, default=True)

    def __attrs_post_init__(self) -> None:
        names = PARAM_REGEX.findall(self.path_template)
        for combo in MAJOR_PARAM_COMBOS:
            if combo.issubset(names):
                self.major_params = combo
                break

    def compile(self, **kwargs: data_binding.Stringish) -> CompiledRoute:
        """Interpolate parameters and compile a concrete route."""
        values = data_binding.StringMapBuilder()
        for key, value in kwargs.items():
            values.put(key, value)

        major_hash = MAJOR_PARAM_COMBOS[self.major_params](values) if self.major_params is not None else "-"

        return CompiledRoute(
            route=self, compiled_path=self.path_template.format_map(values), major_param_hash=major_hash
        )

    @typing_extensions.override
    def __hash__(self) -> int:
        return self.ratelimit_hash or hash((self.method, self.path_template))

    @typing_extensions.override
    def __str__(self) -> str:
        return self.method + " " + self.path_template


def _normalize_formats(values: typing.AbstractSet[str]) -> frozenset[str]:
    return frozenset(value.upper() for value in values)


def _validate_formats(
    instance: CDNRoute, _: attrs.Attribute[typing.AbstractSet[str]], value: typing.AbstractSet[str]
) -> None:
    if not value:
        msg = f"{instance.path_template} must have at least one valid format set"
        raise ValueError(msg)


@typing.final
@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, weakref_slot=False)
class CDNRoute:
    """CDN asset route template that compiles format and size options."""

    path_template: str = attrs.field()
    valid_formats: typing.AbstractSet[str] = attrs.field(
        converter=_normalize_formats, validator=_validate_formats, eq=False, hash=False, repr=False
    )

    def compile(
        self,
        base_url: str,
        *,
        file_format: str,
        lossless: bool = True,
        size: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        **kwargs: object,
    ) -> str:
        """Compile this CDN route into a full asset URL."""
        normalized_format = file_format.upper()
        if normalized_format not in self.valid_formats:
            msg = f"{normalized_format} is not a valid format for this asset. Valid formats are: " + ", ".join(
                self.valid_formats
            )
            raise TypeError(msg)

        if (
            "hash" in kwargs
            and not str(kwargs["hash"]).startswith("a_")
            and normalized_format in {AWEBP, AAVIF, GIF, APNG}
        ):
            msg = f"This asset is not animated, so it cannot be retrieved as {normalized_format}."
            raise TypeError(msg)

        query = data_binding.StringMapBuilder()
        if normalized_format in {WEBP, AWEBP}:
            query.put("lossless", lossless)

        if not isinstance(size, undefined.UndefinedType):
            size_value = size
            if size_value < 0:
                msg = "size must be positive"
                raise ValueError(msg)

            exponent = math.log2(size_value)
            if not (exponent.is_integer() and 4 <= exponent <= 12):
                msg = "size must be an integer power of 2 between 16 and 4096 inclusive"
                raise ValueError(msg)

            query.put("size", size_value)

        if normalized_format in {AWEBP, AAVIF}:
            query.put("animated", True)
        elif normalized_format == PNG and APNG in self.valid_formats:
            query.put("passthrough", False)

        quoted_values = {key: urllib.parse.quote(str(value)) for key, value in kwargs.items()}
        extension = CDN_FORMAT_TRANSFORM.get(normalized_format, normalized_format).lower()
        url = base_url + self.path_template.format(**quoted_values) + f".{extension}"
        if query:
            url += "?" + urllib.parse.urlencode(query)
        return url

    def compile_to_file(
        self,
        base_url: str,
        *,
        file_format: str,
        lossless: bool = True,
        size: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        **kwargs: object,
    ) -> files.URL:
        """Compile the route and wrap the result in a :class:`files.URL`."""
        return files.URL(self.compile(base_url, file_format=file_format, size=size, lossless=lossless, **kwargs))


GET: typing.Final[str] = "GET"
POST: typing.Final[str] = "POST"
PATCH: typing.Final[str] = "PATCH"
DELETE: typing.Final[str] = "DELETE"
PUT: typing.Final[str] = "PUT"

_JOINED_REACTIONS_HASH: typing.Final[int] = hash("PUT/DELETE REACTIONS")

# Channels
GET_CHANNEL: typing.Final[Route] = Route(GET, "/channels/{channel}")
PATCH_CHANNEL: typing.Final[Route] = Route(PATCH, "/channels/{channel}")
DELETE_CHANNEL: typing.Final[Route] = Route(DELETE, "/channels/{channel}")

POST_MESSAGE_THREADS: typing.Final[Route] = Route(POST, "/channels/{channel}/messages/{message}/threads")
POST_CHANNEL_THREADS: typing.Final[Route] = Route(POST, "/channels/{channel}/threads")
PUT_MY_THREAD_MEMBER: typing.Final[Route] = Route(PUT, "/channels/{channel}/thread-members/@me")
PUT_THREAD_MEMBER: typing.Final[Route] = Route(PUT, "/channels/{channel}/thread-members/{user}")
DELETE_MY_THREAD_MEMBER: typing.Final[Route] = Route(DELETE, "/channels/{channel}/thread-members/@me")
DELETE_THREAD_MEMBER: typing.Final[Route] = Route(DELETE, "/channels/{channel}/thread-members/{user}")
GET_THREAD_MEMBER: typing.Final[Route] = Route(GET, "/channels/{channel}/thread-members/{user}")
GET_THREAD_MEMBERS: typing.Final[Route] = Route(GET, "/channels/{channel}/thread-members")
GET_ACTIVE_THREADS: typing.Final[Route] = Route(GET, "/guilds/{guild}/threads/active")
GET_PUBLIC_ARCHIVED_THREADS: typing.Final[Route] = Route(GET, "/channels/{channel}/threads/archived/public")
GET_PRIVATE_ARCHIVED_THREADS: typing.Final[Route] = Route(GET, "/channels/{channel}/threads/archived/private")
GET_JOINED_PRIVATE_ARCHIVED_THREADS: typing.Final[Route] = Route(
    GET, "/channels/{channel}/users/@me/threads/archived/private"
)

POST_CHANNEL_FOLLOWERS: typing.Final[Route] = Route(POST, "/channels/{channel}/followers")

GET_CHANNEL_INVITES: typing.Final[Route] = Route(GET, "/channels/{channel}/invites")
POST_CHANNEL_INVITES: typing.Final[Route] = Route(POST, "/channels/{channel}/invites")

GET_CHANNEL_MESSAGE: typing.Final[Route] = Route(GET, "/channels/{channel}/messages/{message}")
PATCH_CHANNEL_MESSAGE: typing.Final[Route] = Route(PATCH, "/channels/{channel}/messages/{message}")
DELETE_CHANNEL_MESSAGE: typing.Final[Route] = Route(DELETE, "/channels/{channel}/messages/{message}")

POST_CHANNEL_CROSSPOST: typing.Final[Route] = Route(POST, "/channels/{channel}/messages/{message}/crosspost")

GET_CHANNEL_MESSAGES: typing.Final[Route] = Route(GET, "/channels/{channel}/messages")
POST_CHANNEL_MESSAGES: typing.Final[Route] = Route(POST, "/channels/{channel}/messages")

POST_DELETE_CHANNEL_MESSAGES_BULK: typing.Final[Route] = Route(POST, "/channels/{channel}/messages/bulk-delete")

PUT_CHANNEL_PERMISSIONS: typing.Final[Route] = Route(PUT, "/channels/{channel}/permissions/{overwrite}")
DELETE_CHANNEL_PERMISSIONS: typing.Final[Route] = Route(DELETE, "/channels/{channel}/permissions/{overwrite}")
GET_CHANNEL_MEMBER_PERMISSIONS: typing.Final[Route] = Route(GET, "/channels/{channel}/permissions/member/{user}")
GET_CHANNEL_ROLE_PERMISSIONS: typing.Final[Route] = Route(GET, "/channels/{channel}/permissions/role/{role}")

GET_CHANNEL_PINS: typing.Final[Route] = Route(GET, "/channels/{channel}/messages/pins")
PUT_CHANNEL_PINS: typing.Final[Route] = Route(PUT, "/channels/{channel}/messages/pins/{message}")
DELETE_CHANNEL_PIN: typing.Final[Route] = Route(DELETE, "/channels/{channel}/messages/pins/{message}")

PUT_CHANNEL_RECIPIENT: typing.Final[Route] = Route(PUT, "/channels/{channel}/recipients/{user}")
DELETE_CHANNEL_RECIPIENT: typing.Final[Route] = Route(DELETE, "/channels/{channel}/recipients/{user}")

POST_CHANNEL_TYPING: typing.Final[Route] = Route(POST, "/channels/{channel}/typing")
PUT_CHANNEL_VOICE_STATUS: typing.Final[Route] = Route(PUT, "/channels/{channel}/voice-status")

POST_CHANNEL_WEBHOOKS: typing.Final[Route] = Route(POST, "/channels/{channel}/webhooks")
GET_CHANNEL_WEBHOOKS: typing.Final[Route] = Route(GET, "/channels/{channel}/webhooks")

# Stage instances
POST_STAGE_INSTANCE: typing.Final[Route] = Route(POST, "/stage-instances")
GET_STAGE_INSTANCE: typing.Final[Route] = Route(GET, "/stage-instances/{channel}")
PATCH_STAGE_INSTANCE: typing.Final[Route] = Route(PATCH, "/stage-instances/{channel}")
DELETE_STAGE_INSTANCE: typing.Final[Route] = Route(DELETE, "/stage-instances/{channel}")

# Polls
GET_POLL_ANSWER: typing.Final[Route] = Route(GET, "/channels/{channel}/polls/{message}/answers/{answer}")
POST_EXPIRE_POLL: typing.Final[Route] = Route(POST, "/channels/{channel}/polls/{message}/expire")

# Reactions
GET_REACTIONS: typing.Final[Route] = Route(GET, "/channels/{channel}/messages/{message}/reactions/{emoji}")
DELETE_ALL_REACTIONS: typing.Final[Route] = Route(
    DELETE, "/channels/{channel}/messages/{message}/reactions", ratelimit_hash=_JOINED_REACTIONS_HASH
)
DELETE_REACTION_EMOJI: typing.Final[Route] = Route(
    DELETE, "/channels/{channel}/messages/{message}/reactions/{emoji}", ratelimit_hash=_JOINED_REACTIONS_HASH
)
DELETE_REACTION_USER: typing.Final[Route] = Route(
    DELETE, "/channels/{channel}/messages/{message}/reactions/{emoji}/{user}", ratelimit_hash=_JOINED_REACTIONS_HASH
)

# Guilds
GET_GUILD: typing.Final[Route] = Route(GET, "/guilds/{guild}")
PATCH_GUILD: typing.Final[Route] = Route(PATCH, "/guilds/{guild}")
DELETE_GUILD: typing.Final[Route] = Route(DELETE, "/guilds/{guild}")

GET_GUILD_AUDIT_LOGS: typing.Final[Route] = Route(GET, "/guilds/{guild}/audit-logs")

PUT_GUILD_INCIDENT_ACTIONS: typing.Final[Route] = Route(PUT, "/guilds/{guild}/incident-actions")

GET_GUILD_BAN: typing.Final[Route] = Route(GET, "/guilds/{guild}/bans/{user}")
PUT_GUILD_BAN: typing.Final[Route] = Route(PUT, "/guilds/{guild}/bans/{user}")
DELETE_GUILD_BAN: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/bans/{user}")

GET_GUILD_BANS: typing.Final[Route] = Route(GET, "/guilds/{guild}/bans")

POST_GUILD_BULK_BAN: typing.Final[Route] = Route(POST, "/guilds/{guild}/bulk-ban")

GET_GUILD_CHANNELS: typing.Final[Route] = Route(GET, "/guilds/{guild}/channels")
POST_GUILD_CHANNELS: typing.Final[Route] = Route(POST, "/guilds/{guild}/channels")
PATCH_GUILD_CHANNELS: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/channels")

GET_GUILD_WIDGET: typing.Final[Route] = Route(GET, "/guilds/{guild}/widget")
PATCH_GUILD_WIDGET: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/widget")
GET_GUILD_WIDGET_JSON: typing.Final[Route] = Route(GET, "/guilds/{guild}/widget.json")
GET_GUILD_WIDGET_IMAGE: typing.Final[Route] = Route(GET, "/guilds/{guild}/widget.png")

GET_GUILD_WELCOME_SCREEN: typing.Final[Route] = Route(GET, "/guilds/{guild}/welcome-screen")
PATCH_GUILD_WELCOME_SCREEN: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/welcome-screen")

GET_GUILD_ONBOARDING: typing.Final[Route] = Route(GET, "/guilds/{guild}/onboarding")
PUT_GUILD_ONBOARDING: typing.Final[Route] = Route(PUT, "/guilds/{guild}/onboarding")

GET_GUILD_MEMBER_VERIFICATION: typing.Final[Route] = Route(GET, "/guilds/{guild}/member-verification")
PATCH_GUILD_MEMBER_VERIFICATION: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/member-verification")

GET_GUILD_EMOJI: typing.Final[Route] = Route(GET, "/guilds/{guild}/emojis/{emoji}")
PATCH_GUILD_EMOJI: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/emojis/{emoji}")
DELETE_GUILD_EMOJI: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/emojis/{emoji}")

GET_GUILD_EMOJIS: typing.Final[Route] = Route(GET, "/guilds/{guild}/emojis")
POST_GUILD_EMOJIS: typing.Final[Route] = Route(POST, "/guilds/{guild}/emojis")

GET_APPLICATION_EMOJI: typing.Final[Route] = Route(GET, "/applications/{application}/emojis/{emoji}")
PATCH_APPLICATION_EMOJI: typing.Final[Route] = Route(PATCH, "/applications/{application}/emojis/{emoji}")
DELETE_APPLICATION_EMOJI: typing.Final[Route] = Route(DELETE, "/applications/{application}/emojis/{emoji}")

GET_APPLICATION_EMOJIS: typing.Final[Route] = Route(GET, "/applications/{application}/emojis")
POST_APPLICATION_EMOJIS: typing.Final[Route] = Route(POST, "/applications/{application}/emojis")


GET_GUILD_SCHEDULED_EVENT: typing.Final[Route] = Route(GET, "/guilds/{guild}/scheduled-events/{scheduled_event}")
GET_GUILD_SCHEDULED_EVENTS: typing.Final[Route] = Route(GET, "/guilds/{guild}/scheduled-events")
GET_GUILD_SCHEDULED_EVENT_USERS: typing.Final[Route] = Route(
    GET, "/guilds/{guild}/scheduled-events/{scheduled_event}/users"
)
POST_GUILD_SCHEDULED_EVENT: typing.Final[Route] = Route(POST, "/guilds/{guild}/scheduled-events")
PATCH_GUILD_SCHEDULED_EVENT: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/scheduled-events/{scheduled_event}")
DELETE_GUILD_SCHEDULED_EVENT: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/scheduled-events/{scheduled_event}")

GET_GUILD_STICKER: typing.Final[Route] = Route(GET, "/guilds/{guild}/stickers/{sticker}")
PATCH_GUILD_STICKER: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/stickers/{sticker}")
DELETE_GUILD_STICKER: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/stickers/{sticker}")

GET_GUILD_STICKERS: typing.Final[Route] = Route(GET, "/guilds/{guild}/stickers")
POST_GUILD_STICKERS: typing.Final[Route] = Route(POST, "/guilds/{guild}/stickers")

GET_SOUNDBOARD_DEFAULT_SOUNDS: typing.Final[Route] = Route(GET, "/soundboard-default-sounds")
GET_GUILD_SOUNDBOARD_SOUNDS: typing.Final[Route] = Route(GET, "/guilds/{guild}/soundboard-sounds")
GET_GUILD_SOUNDBOARD_SOUND: typing.Final[Route] = Route(GET, "/guilds/{guild}/soundboard-sounds/{sound}")
POST_GUILD_SOUNDBOARD_SOUNDS: typing.Final[Route] = Route(POST, "/guilds/{guild}/soundboard-sounds")
PATCH_GUILD_SOUNDBOARD_SOUND: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/soundboard-sounds/{sound}")
DELETE_GUILD_SOUNDBOARD_SOUND: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/soundboard-sounds/{sound}")
POST_CHANNEL_SEND_SOUNDBOARD_SOUND: typing.Final[Route] = Route(POST, "/channels/{channel}/send-soundboard-sound")

GET_GUILD_INTEGRATIONS: typing.Final[Route] = Route(GET, "/guilds/{guild}/integrations")
DELETE_GUILD_INTEGRATION: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/integrations/{integration}")

GET_GUILD_INVITES: typing.Final[Route] = Route(GET, "/guilds/{guild}/invites")

GET_GUILD_MEMBER: typing.Final[Route] = Route(GET, "/guilds/{guild}/members/{user}")
PATCH_GUILD_MEMBER: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/members/{user}")
PATCH_MY_GUILD_MEMBER: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/members/@me")
PUT_GUILD_MEMBER: typing.Final[Route] = Route(PUT, "/guilds/{guild}/members/{user}")

GET_GUILD_MEMBERS: typing.Final[Route] = Route(GET, "/guilds/{guild}/members")
DELETE_GUILD_MEMBER: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/members/{user}")

GET_GUILD_MEMBERS_SEARCH: typing.Final[Route] = Route(GET, "/guilds/{guild}/members/search")
GET_GUILD_MESSAGES_SEARCH: typing.Final[Route] = Route(GET, "/guilds/{guild}/messages/search")

PUT_GUILD_MEMBER_ROLE: typing.Final[Route] = Route(PUT, "/guilds/{guild}/members/{user}/roles/{role}")
DELETE_GUILD_MEMBER_ROLE: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/members/{user}/roles/{role}")

GET_GUILD_PREVIEW: typing.Final[Route] = Route(GET, "/guilds/{guild}/preview")

GET_GUILD_PRUNE: typing.Final[Route] = Route(GET, "/guilds/{guild}/prune")
POST_GUILD_PRUNE: typing.Final[Route] = Route(POST, "/guilds/{guild}/prune")

GET_GUILD_ROLE: typing.Final[Route] = Route(GET, "/guilds/{guild}/roles/{role}")
GET_GUILD_MEMBER_PERMISSIONS: typing.Final[Route] = Route(GET, "/guilds/{guild}/permissions/member/{user}")
GET_GUILD_ROLE_PERMISSIONS: typing.Final[Route] = Route(GET, "/guilds/{guild}/permissions/role/{role}")
GET_GUILD_ROLE_MEMBER_COUNTS: typing.Final[Route] = Route(GET, "/guilds/{guild}/roles/member-counts")
PATCH_GUILD_ROLE: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/roles/{role}")
DELETE_GUILD_ROLE: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/roles/{role}")

GET_GUILD_ROLES: typing.Final[Route] = Route(GET, "/guilds/{guild}/roles")
POST_GUILD_ROLES: typing.Final[Route] = Route(POST, "/guilds/{guild}/roles")
PATCH_GUILD_ROLES: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/roles")

GET_GUILD_VANITY_URL: typing.Final[Route] = Route(GET, "/guilds/{guild}/vanity-url")

GET_GUILD_VOICE_STATE: typing.Final[Route] = Route(GET, "/guilds/{guild}/voice-states/{user}")
GET_MY_GUILD_VOICE_STATE: typing.Final[Route] = Route(GET, "/guilds/{guild}/voice-states/@me")

PATCH_GUILD_VOICE_STATE: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/voice-states/{user}")
PATCH_MY_GUILD_VOICE_STATE: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/voice-states/@me")

GET_GUILD_VOICE_REGIONS: typing.Final[Route] = Route(GET, "/guilds/{guild}/regions")

GET_GUILD_WEBHOOKS: typing.Final[Route] = Route(GET, "/guilds/{guild}/webhooks")

GET_GUILD_AUTO_MODERATION_RULES: typing.Final[Route] = Route(GET, "/guilds/{guild}/auto-moderation/rules")
GET_GUILD_AUTO_MODERATION_RULE: typing.Final[Route] = Route(GET, "/guilds/{guild}/auto-moderation/rules/{rule}")
POST_GUILD_AUTO_MODERATION_RULE: typing.Final[Route] = Route(POST, "/guilds/{guild}/auto-moderation/rules")
PATCH_GUILD_AUTO_MODERATION_RULE: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/auto-moderation/rules/{rule}")
DELETE_GUILD_AUTO_MODERATION_RULE: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/auto-moderation/rules/{rule}")

# Stickers
GET_STICKER_PACKS: typing.Final[Route] = Route(GET, "/sticker-packs")
GET_STICKER_PACK: typing.Final[Route] = Route(GET, "/sticker-packs/{sticker_pack}")
GET_STICKER: typing.Final[Route] = Route(GET, "/stickers/{sticker}")

# Templates
DELETE_GUILD_TEMPLATE: typing.Final[Route] = Route(DELETE, "/guilds/{guild}/templates/{template}")
GET_TEMPLATE: typing.Final[Route] = Route(GET, "/guilds/templates/{template}")
GET_GUILD_TEMPLATES: typing.Final[Route] = Route(GET, "/guilds/{guild}/templates")
PATCH_GUILD_TEMPLATE: typing.Final[Route] = Route(PATCH, "/guilds/{guild}/templates/{template}")
POST_GUILD_TEMPLATES: typing.Final[Route] = Route(POST, "/guilds/{guild}/templates")
POST_TEMPLATE: typing.Final[Route] = Route(POST, "/guilds/templates/{template}")
PUT_GUILD_TEMPLATE: typing.Final[Route] = Route(PUT, "/guilds/{guild}/templates/{template}")

# Invites
GET_INVITE: typing.Final[Route] = Route(GET, "/invites/{invite_code}")
DELETE_INVITE: typing.Final[Route] = Route(DELETE, "/invites/{invite_code}")

# Invite target users
GET_INVITE_TARGET_USERS: typing.Final[Route] = Route(GET, "/invites/{invite_code}/target-users")
PUT_INVITE_TARGET_USERS: typing.Final[Route] = Route(PUT, "/invites/{invite_code}/target-users")
PUT_INVITE_TARGET_USER: typing.Final[Route] = Route(PUT, "/invites/{invite_code}/target-users/{user}")
DELETE_INVITE_TARGET_USER: typing.Final[Route] = Route(DELETE, "/invites/{invite_code}/target-users/{user}")
POST_INVITE_TARGET_USERS_BULK_ADD: typing.Final[Route] = Route(POST, "/invites/{invite_code}/target-users/bulk-add")
POST_INVITE_TARGET_USERS_BULK_DELETE: typing.Final[Route] = Route(
    POST, "/invites/{invite_code}/target-users/bulk-delete"
)
GET_INVITE_TARGET_USERS_JOB_STATUS: typing.Final[Route] = Route(GET, "/invites/{invite_code}/target-users/job-status")

# Users
GET_USER: typing.Final[Route] = Route(GET, "/users/{user}")

# @me
POST_MY_CHANNELS: typing.Final[Route] = Route(POST, "/users/@me/channels")
GET_MY_CONNECTIONS: typing.Final[Route] = Route(GET, "/users/@me/connections")
GET_MY_GUILD_MEMBER: typing.Final[Route] = Route(GET, "/users/@me/guilds/{guild}/member")
DELETE_MY_GUILD: typing.Final[Route] = Route(DELETE, "/users/@me/guilds/{guild}")
GET_MY_USER_APPLICATION_ROLE_CONNECTIONS: typing.Final[Route] = Route(
    GET, "/users/@me/applications/{application}/role-connection"
)
PUT_MY_USER_APPLICATION_ROLE_CONNECTIONS: typing.Final[Route] = Route(
    PUT, "/users/@me/applications/{application}/role-connection"
)
DELETE_MY_USER_APPLICATION_ROLE_CONNECTIONS: typing.Final[Route] = Route(
    DELETE, "/users/@me/applications/{application}/role-connection"
)

GET_MY_GUILDS: typing.Final[Route] = Route(GET, "/users/@me/guilds")

GET_MY_USER: typing.Final[Route] = Route(GET, "/users/@me")
PATCH_MY_USER: typing.Final[Route] = Route(PATCH, "/users/@me")

PUT_MY_REACTION: typing.Final[Route] = Route(
    PUT, "/channels/{channel}/messages/{message}/reactions/{emoji}/@me", ratelimit_hash=_JOINED_REACTIONS_HASH
)
DELETE_MY_REACTION: typing.Final[Route] = Route(
    DELETE, "/channels/{channel}/messages/{message}/reactions/{emoji}/@me", ratelimit_hash=_JOINED_REACTIONS_HASH
)

# Voice
GET_VOICE_REGIONS: typing.Final[Route] = Route(GET, "/voice/regions")

# Webhooks
GET_WEBHOOK: typing.Final[Route] = Route(GET, "/webhooks/{webhook}")
PATCH_WEBHOOK: typing.Final[Route] = Route(PATCH, "/webhooks/{webhook}")
DELETE_WEBHOOK: typing.Final[Route] = Route(DELETE, "/webhooks/{webhook}")

GET_WEBHOOK_WITH_TOKEN: typing.Final[Route] = Route(GET, "/webhooks/{webhook}/{token}")
PATCH_WEBHOOK_WITH_TOKEN: typing.Final[Route] = Route(PATCH, "/webhooks/{webhook}/{token}")
DELETE_WEBHOOK_WITH_TOKEN: typing.Final[Route] = Route(DELETE, "/webhooks/{webhook}/{token}")

POST_WEBHOOK_WITH_TOKEN: typing.Final[Route] = Route(POST, "/webhooks/{webhook}/{token}")
POST_WEBHOOK_WITH_TOKEN_GITHUB: typing.Final[Route] = Route(POST, "/webhooks/{webhook}/{token}/github")
POST_WEBHOOK_WITH_TOKEN_SLACK: typing.Final[Route] = Route(POST, "/webhooks/{webhook}/{token}/slack")

GET_WEBHOOK_MESSAGE: typing.Final[Route] = Route(GET, "/webhooks/{webhook}/{token}/messages/{message}")
PATCH_WEBHOOK_MESSAGE: typing.Final[Route] = Route(PATCH, "/webhooks/{webhook}/{token}/messages/{message}")
DELETE_WEBHOOK_MESSAGE: typing.Final[Route] = Route(DELETE, "/webhooks/{webhook}/{token}/messages/{message}")

# Applications
GET_APPLICATION_COMMAND: typing.Final[Route] = Route(GET, "/applications/{application}/commands/{command}")
GET_APPLICATION_COMMANDS: typing.Final[Route] = Route(GET, "/applications/{application}/commands")
PATCH_APPLICATION_COMMAND: typing.Final[Route] = Route(PATCH, "/applications/{application}/commands/{command}")
POST_APPLICATION_COMMAND: typing.Final[Route] = Route(POST, "/applications/{application}/commands")
PUT_APPLICATION_COMMANDS: typing.Final[Route] = Route(PUT, "/applications/{application}/commands")
DELETE_APPLICATION_COMMAND: typing.Final[Route] = Route(DELETE, "/applications/{application}/commands/{command}")

GET_APPLICATION_GUILD_COMMAND: typing.Final[Route] = Route(
    GET, "/applications/{application}/guilds/{guild}/commands/{command}"
)
GET_APPLICATION_GUILD_COMMANDS: typing.Final[Route] = Route(GET, "/applications/{application}/guilds/{guild}/commands")
PATCH_APPLICATION_GUILD_COMMAND: typing.Final[Route] = Route(
    PATCH, "/applications/{application}/guilds/{guild}/commands/{command}"
)
POST_APPLICATION_GUILD_COMMAND: typing.Final[Route] = Route(POST, "/applications/{application}/guilds/{guild}/commands")
PUT_APPLICATION_GUILD_COMMANDS: typing.Final[Route] = Route(PUT, "/applications/{application}/guilds/{guild}/commands")
DELETE_APPLICATION_GUILD_COMMAND: typing.Final[Route] = Route(
    DELETE, "/applications/{application}/guilds/{guild}/commands/{command}"
)

GET_APPLICATION_GUILD_COMMANDS_PERMISSIONS: typing.Final[Route] = Route(
    GET, "/applications/{application}/guilds/{guild}/commands/permissions"
)
GET_APPLICATION_COMMAND_PERMISSIONS: typing.Final[Route] = Route(
    GET, "/applications/{application}/guilds/{guild}/commands/{command}/permissions"
)
PUT_APPLICATION_COMMAND_PERMISSIONS: typing.Final[Route] = Route(
    PUT, "/applications/{application}/guilds/{guild}/commands/{command}/permissions"
)

GET_APPLICATION_ACTIVITY_INSTANCE: typing.Final[Route] = Route(
    GET, "/applications/{application}/activity-instances/{instance}"
)

GET_APPLICATION_ROLE_CONNECTION_METADATA_RECORDS: typing.Final[Route] = Route(
    GET, "/applications/{application}/role-connections/metadata"
)
PUT_APPLICATION_ROLE_CONNECTION_METADATA_RECORDS: typing.Final[Route] = Route(
    PUT, "/applications/{application}/role-connections/metadata"
)

# Application identity profiles (game stats)
GET_APPLICATION_IDENTITY_PROFILE: typing.Final[Route] = Route(
    GET, "/applications/{application}/users/{user}/identities/{provider_issued_user_id}/profile"
)
PATCH_APPLICATION_IDENTITY_PROFILE: typing.Final[Route] = Route(
    PATCH, "/applications/{application}/users/{user}/identities/{provider_issued_user_id}/profile"
)
GET_USER_APPLICATION_IDENTITIES: typing.Final[Route] = Route(GET, "/users/{user}/application-identities/{application}")
GET_APPLICATION_IDENTITIES_BY_EXTERNAL_ID: typing.Final[Route] = Route(
    GET, "/applications/{application}/application-identities/{provider_type}/{provider_issued_user_id}"
)
POST_DELETE_USER_APPLICATION_IDENTITY: typing.Final[Route] = Route(
    POST, "/users/{user}/application-identities/{application}/{provider_type}/{provider_issued_user_id}/delete"
)

# Entitlements (also known as Monetization)
GET_APPLICATION_SKUS: typing.Final[Route] = Route(GET, "/applications/{application}/skus")
GET_APPLICATION_ENTITLEMENTS: typing.Final[Route] = Route(GET, "/applications/{application}/entitlements")
GET_APPLICATION_ENTITLEMENT: typing.Final[Route] = Route(GET, "/applications/{application}/entitlements/{entitlement}")
POST_APPLICATION_ENTITLEMENT_CONSUME: typing.Final[Route] = Route(
    POST, "/applications/{application}/entitlements/{entitlement}/consume"
)
POST_APPLICATION_TEST_ENTITLEMENT: typing.Final[Route] = Route(POST, "/applications/{application}/entitlements")
DELETE_APPLICATION_TEST_ENTITLEMENT: typing.Final[Route] = Route(
    DELETE, "/applications/{application}/entitlements/{entitlement}"
)

# Subscriptions
GET_SKU_SUBSCRIPTIONS: typing.Final[Route] = Route(GET, "/skus/{sku}/subscriptions")
GET_SKU_SUBSCRIPTION: typing.Final[Route] = Route(GET, "/skus/{sku}/subscriptions/{subscription}")

# Interactions
GET_INTERACTION_RESPONSE: typing.Final[Route] = Route(GET, "/webhooks/{webhook}/{token}/messages/@original")
PATCH_INTERACTION_RESPONSE: typing.Final[Route] = Route(PATCH, "/webhooks/{webhook}/{token}/messages/@original")
POST_INTERACTION_RESPONSE: typing.Final[Route] = Route(
    POST, "/interactions/{interaction}/{token}/callback", has_ratelimits=False
)
DELETE_INTERACTION_RESPONSE: typing.Final[Route] = Route(DELETE, "/webhooks/{webhook}/{token}/messages/@original")

# OAuth2 API
GET_MY_APPLICATION: typing.Final[Route] = Route(GET, "/oauth2/applications/@me")
PATCH_MY_APPLICATION: typing.Final[Route] = Route(PATCH, "/applications/@me")
GET_MY_AUTHORIZATION: typing.Final[Route] = Route(GET, "/oauth2/@me")

POST_TOKEN: typing.Final[Route] = Route(POST, "/oauth2/token", has_ratelimits=False)
POST_TOKEN_REVOKE: typing.Final[Route] = Route(POST, "/oauth2/token/revoke", has_ratelimits=False)

# Gateway
GET_GATEWAY: typing.Final[Route] = Route(GET, "/gateway")
GET_GATEWAY_BOT: typing.Final[Route] = Route(GET, "/gateway/bot")

PNG: typing.Final[str] = "PNG"
JPEG_JPG: typing.Final[tuple[str, str]] = ("JPEG", "JPG")
WEBP: typing.Final[str] = "WEBP"
AVIF: typing.Final[str] = "AVIF"
APNG: typing.Final[str] = "APNG"
AWEBP: typing.Final[str] = "AWEBP"
AAVIF: typing.Final[str] = "AAVIF"
GIF: typing.Final[str] = "GIF"
LOTTIE: typing.Final[str] = "LOTTIE"
MP3: typing.Final[str] = "MP3"
OGG: typing.Final[str] = "OGG"

CDN_FORMAT_TRANSFORM: typing.Final[dict[str, str]] = {APNG: "png", AWEBP: "webp", AAVIF: "avif", LOTTIE: "json"}

CDN_CUSTOM_EMOJI: typing.Final[CDNRoute] = CDNRoute(
    "/emojis/{emoji_id}", {PNG, *JPEG_JPG, WEBP, AWEBP, AVIF, AAVIF, GIF}
)

CDN_GUILD_ICON: typing.Final[CDNRoute] = CDNRoute(
    "/icons/{guild_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AWEBP, AVIF, AAVIF, GIF}
)
CDN_GUILD_SPLASH: typing.Final[CDNRoute] = CDNRoute("/splashes/{guild_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF})
CDN_GUILD_DISCOVERY_SPLASH: typing.Final[CDNRoute] = CDNRoute(
    "/discovery-splashes/{guild_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF}
)
CDN_GUILD_BANNER: typing.Final[CDNRoute] = CDNRoute(
    "/banners/{guild_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AWEBP, AVIF, AAVIF, GIF}
)

CDN_AVATAR_DECORATION: typing.Final[CDNRoute] = CDNRoute(
    "/avatar-decoration-presets/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF, APNG}
)
CDN_PRIMARY_GUILD_BADGE: typing.Final[CDNRoute] = CDNRoute(
    "/guild-tag-badges/{guild_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF}
)
CDN_DEFAULT_USER_AVATAR: typing.Final[CDNRoute] = CDNRoute("/embed/avatars/{style}", {PNG})
CDN_USER_AVATAR: typing.Final[CDNRoute] = CDNRoute(
    "/avatars/{user_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AWEBP, AVIF, AAVIF, GIF}
)
CDN_USER_BANNER: typing.Final[CDNRoute] = CDNRoute(
    "/banners/{user_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AWEBP, AVIF, AAVIF, GIF}
)
CDN_MEMBER_AVATAR: typing.Final[CDNRoute] = CDNRoute(
    "/guilds/{guild_id}/users/{user_id}/avatars/{hash}", {PNG, *JPEG_JPG, WEBP, AWEBP, AVIF, AAVIF, GIF}
)
CDN_MEMBER_BANNER: typing.Final[CDNRoute] = CDNRoute(
    "/guilds/{guild_id}/users/{user_id}/banners/{hash}", {PNG, *JPEG_JPG, WEBP, AWEBP, AVIF, AAVIF, GIF}
)
CDN_ROLE_ICON: typing.Final[CDNRoute] = CDNRoute("/role-icons/{role_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF})

CDN_APPLICATION_ICON: typing.Final[CDNRoute] = CDNRoute(
    "/app-icons/{application_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF}
)
CDN_APPLICATION_COVER: typing.Final[CDNRoute] = CDNRoute(
    "/app-assets/{application_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF}
)
CDN_APPLICATION_ASSET: typing.Final[CDNRoute] = CDNRoute(
    "/app-assets/{application_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF}
)
CDN_ACHIEVEMENT_ICON: typing.Final[CDNRoute] = CDNRoute(
    "/app-assets/{application_id}/achievements/{achievement_id}/icons/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF}
)

CDN_TEAM_ICON: typing.Final[CDNRoute] = CDNRoute("/team-icons/{team_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF})

CDN_CHANNEL_ICON: typing.Final[CDNRoute] = CDNRoute("/channel-icons/{channel_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF})

CDN_STICKER: typing.Final[CDNRoute] = CDNRoute(
    "/stickers/{sticker_id}", {PNG, *JPEG_JPG, LOTTIE, WEBP, AWEBP, AVIF, AAVIF, APNG, GIF}
)
CDN_STICKER_PACK_BANNER: typing.Final[CDNRoute] = CDNRoute(
    "/app-assets/710982414301790216/store/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF}
)

CDN_SOUNDBOARD_SOUND: typing.Final[CDNRoute] = CDNRoute("/soundboard-sounds/{sound_id}", {MP3, OGG})

SCHEDULED_EVENT_COVER: typing.Final[CDNRoute] = CDNRoute(
    "/guild-events/{scheduled_event_id}/{hash}", {PNG, *JPEG_JPG, WEBP, AVIF}
)
