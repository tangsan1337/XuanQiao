# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Shared interaction models, response types and response mixins."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "DEFERRED_RESPONSE_TYPES",
    "MESSAGE_RESPONSE_TYPES",
    "DeferredResponseTypesT",
    "InteractionCallback",
    "InteractionCallbackActivityInstance",
    "InteractionCallbackResource",
    "InteractionCallbackResponse",
    "InteractionChannel",
    "InteractionMember",
    "InteractionType",
    "MessageResponseMixin",
    "MessageResponseTypesT",
    "ModalResponseMixin",
    "PartialInteraction",
    "PartialInteractionMetadata",
    "ResolvedOptionData",
    "ResponseType",
)

import enum
import typing

import attrs
import typing_extensions

from xuanqiao import channels
from xuanqiao import guilds
from xuanqiao import snowflakes
from xuanqiao import traits
from xuanqiao import undefined
from xuanqiao import webhooks
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import applications
    from xuanqiao._typing_facade import embeds_
    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import locales
    from xuanqiao._typing_facade import messages
    from xuanqiao._typing_facade import monetization
    from xuanqiao._typing_facade import permissions_
    from xuanqiao._typing_facade import special_endpoints
    from xuanqiao._typing_facade import users

_CommandResponseTypesT = typing.TypeVar("_CommandResponseTypesT", bound=int)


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


@typing.final
class InteractionType(_IntEnum):
    """Interaction type received from Discord."""

    APPLICATION_COMMAND = 2
    MESSAGE_COMPONENT = 3
    AUTOCOMPLETE = 4
    MODAL_SUBMIT = 5


@typing.final
class ResponseType(_IntEnum):
    """Interaction callback response type."""

    MESSAGE_CREATE = 4
    DEFERRED_MESSAGE_CREATE = 5
    DEFERRED_MESSAGE_UPDATE = 6
    MESSAGE_UPDATE = 7
    AUTOCOMPLETE = 8
    MODAL = 9
    LAUNCH_ACTIVITY = 12


@attrs.define(unsafe_hash=False, kw_only=True, weakref_slot=False)
class InteractionCallbackResponse:
    """Response returned when creating an interaction callback."""

    interaction: InteractionCallback = attrs.field()
    resource: undefined.UndefinedOr[InteractionCallbackResource] = attrs.field()


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class InteractionCallback(snowflakes.Unique):
    """Callback status attached to an interaction response."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    type: InteractionType = attrs.field(hash=True, repr=True)
    activity_instance_id: undefined.UndefinedOr[str] = attrs.field(hash=False, repr=True)
    response_message_id: undefined.UndefinedOr[snowflakes.Snowflake] = attrs.field(hash=False, repr=True)
    response_message_loading: bool = attrs.field(hash=False, repr=True)
    response_message_ephemeral: bool = attrs.field(hash=False, repr=True)

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs.define(unsafe_hash=False, kw_only=True, weakref_slot=False)
class InteractionCallbackResource:
    """Resource created or referenced by an interaction callback."""

    type: ResponseType = attrs.field()
    activity_instance: undefined.UndefinedOr[InteractionCallbackActivityInstance] = attrs.field()
    message: undefined.UndefinedOr[messages.Message] = attrs.field()


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class InteractionCallbackActivityInstance:
    """Activity instance identifier for an interaction callback."""

    id: str = attrs.field(hash=True, repr=True)


MESSAGE_RESPONSE_TYPES: typing.Final[typing.AbstractSet[MessageResponseTypesT]] = frozenset(
    [ResponseType.MESSAGE_CREATE, ResponseType.MESSAGE_UPDATE]
)
MessageResponseTypesT = typing.Literal[ResponseType.MESSAGE_CREATE, 4, ResponseType.MESSAGE_UPDATE, 7]
DEFERRED_RESPONSE_TYPES: typing.Final[typing.AbstractSet[DeferredResponseTypesT]] = frozenset(
    [ResponseType.DEFERRED_MESSAGE_CREATE, ResponseType.DEFERRED_MESSAGE_UPDATE]
)
DeferredResponseTypesT = typing.Literal[
    ResponseType.DEFERRED_MESSAGE_CREATE, 5, ResponseType.DEFERRED_MESSAGE_UPDATE, 6
]


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialInteraction(snowflakes.Unique, webhooks.ExecutableWebhook):
    """Fields shared by all interaction models."""

    _app: traits.RESTAware = attrs.field(
        alias="app", repr=False, eq=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    application_id: snowflakes.Snowflake = attrs.field(eq=False, repr=False)
    type: InteractionType = attrs.field(eq=False, repr=True)
    _token: str = attrs.field(alias="token", eq=False, repr=False)
    version: int = attrs.field(eq=False, repr=True)
    _app_permissions: permissions_.Permissions | None = attrs.field(
        alias="app_permissions", eq=False, hash=False, repr=False
    )
    user: users.User = attrs.field(eq=False, hash=False, repr=True)
    member: InteractionMember | None = attrs.field(eq=False, hash=False, repr=True)
    channel: InteractionChannel = attrs.field(eq=False, repr=False)
    guild_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    guild_locale: str | locales.Locale | None = attrs.field(eq=False, hash=False, repr=True)
    locale: str | locales.Locale = attrs.field(eq=False, hash=False, repr=True)
    authorizing_integration_owners: typing.Mapping[applications.ApplicationIntegrationType, snowflakes.Snowflake] = (
        attrs.field(eq=False, repr=True)
    )
    context: applications.ApplicationContextType = attrs.field(eq=False, repr=True)
    entitlements: typing.Sequence[monetization.Entitlement] = attrs.field(eq=False, hash=False, repr=True)
    attachment_size_limit: int = attrs.field(eq=False, hash=False, repr=True)

    @property
    def channel_id(self) -> snowflakes.Snowflake:
        """ID of the channel where the interaction occurred."""
        return self.channel.id

    @property
    @typing_extensions.override
    def webhook_id(self) -> snowflakes.Snowflake:
        return self.application_id

    async def fetch_guild(self) -> guilds.RESTGuild | None:
        """Fetch the guild where the interaction occurred, if any."""
        if not self.guild_id:
            return None
        return await self.app.rest.fetch_guild(self.guild_id)

    def get_guild(self) -> guilds.GatewayGuild | None:
        """Return the interaction's guild from cache, if available."""
        if self.guild_id and isinstance(self.app, traits.CacheAware):
            return self.app.cache.get_guild(self.guild_id)
        return None

    @property
    def token(self) -> str:
        return self._token

    @token.setter
    def token(self, value: str) -> None:
        self._token = value

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value

    @property
    def app_permissions(self) -> permissions_.Permissions | None:
        return self._app_permissions

    @app_permissions.setter
    def app_permissions(self, value: permissions_.Permissions | None) -> None:
        self._app_permissions = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialInteractionMetadata:
    """Metadata attached to a message created by an interaction."""

    interaction_id: snowflakes.Snowflake = attrs.field(hash=True, repr=True)
    type: InteractionType | int = attrs.field(eq=False, repr=True)
    user: users.User = attrs.field(eq=False, repr=True)
    authorizing_integration_owners: typing.Mapping[applications.ApplicationIntegrationType, snowflakes.Snowflake] = (
        attrs.field(eq=False, repr=True)
    )
    original_response_message_id: snowflakes.Snowflake | None = attrs.field(hash=True, repr=True)


class MessageResponseMixin(PartialInteraction, typing.Generic[_CommandResponseTypesT]):
    """Mixin adding interaction message-response helpers."""

    __slots__: typing.Sequence[str] = ()

    async def fetch_initial_response(self) -> messages.Message:
        """Fetch the initial interaction response message."""
        return await self.app.rest.fetch_interaction_response(self.application_id, self.token)

    async def create_initial_response(
        self,
        response_type: _CommandResponseTypesT,
        content: undefined.UndefinedOr[object] = undefined.UNDEFINED,
        *,
        flags: int | messages.MessageFlag | undefined.UndefinedType = undefined.UNDEFINED,
        tts: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        attachment: undefined.UndefinedNoneOr[files.Resourceish] = undefined.UNDEFINED,
        attachments: undefined.UndefinedNoneOr[typing.Sequence[files.Resourceish]] = undefined.UNDEFINED,
        component: undefined.UndefinedNoneOr[special_endpoints.ComponentBuilder] = undefined.UNDEFINED,
        components: undefined.UndefinedNoneOr[
            typing.Sequence[special_endpoints.ComponentBuilder]
        ] = undefined.UNDEFINED,
        embed: undefined.UndefinedNoneOr[embeds_.Embed] = undefined.UNDEFINED,
        embeds: undefined.UndefinedNoneOr[typing.Sequence[embeds_.Embed]] = undefined.UNDEFINED,
        poll: undefined.UndefinedOr[special_endpoints.PollBuilder] = undefined.UNDEFINED,
        mentions_everyone: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        user_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[users.PartialUser] | bool
        ] = undefined.UNDEFINED,
        role_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool
        ] = undefined.UNDEFINED,
    ) -> InteractionCallbackResponse:
        """Create the initial response for this interaction."""
        return await self.app.rest.create_interaction_response(
            self.id,
            self.token,
            response_type,
            content,
            tts=tts,
            attachment=attachment,
            attachments=attachments,
            component=component,
            components=components,
            embed=embed,
            embeds=embeds,
            poll=poll,
            flags=flags,
            mentions_everyone=mentions_everyone,
            user_mentions=user_mentions,
            role_mentions=role_mentions,
        )

    async def edit_initial_response(
        self,
        content: undefined.UndefinedNoneOr[object] = undefined.UNDEFINED,
        *,
        attachment: undefined.UndefinedNoneOr[files.Resourceish | messages.Attachment] = undefined.UNDEFINED,
        attachments: undefined.UndefinedNoneOr[
            typing.Sequence[files.Resourceish | messages.Attachment]
        ] = undefined.UNDEFINED,
        component: undefined.UndefinedNoneOr[special_endpoints.ComponentBuilder] = undefined.UNDEFINED,
        components: undefined.UndefinedNoneOr[
            typing.Sequence[special_endpoints.ComponentBuilder]
        ] = undefined.UNDEFINED,
        embed: undefined.UndefinedNoneOr[embeds_.Embed] = undefined.UNDEFINED,
        embeds: undefined.UndefinedNoneOr[typing.Sequence[embeds_.Embed]] = undefined.UNDEFINED,
        mentions_everyone: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        user_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[users.PartialUser] | bool
        ] = undefined.UNDEFINED,
        role_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool
        ] = undefined.UNDEFINED,
    ) -> messages.Message:
        """Edit the initial response message for this interaction."""
        return await self.app.rest.edit_interaction_response(
            self.application_id,
            self.token,
            content,
            attachment=attachment,
            attachments=attachments,
            component=component,
            components=components,
            embed=embed,
            embeds=embeds,
            mentions_everyone=mentions_everyone,
            user_mentions=user_mentions,
            role_mentions=role_mentions,
        )

    async def delete_initial_response(self) -> None:
        """Delete the initial response message for this interaction."""
        await self.app.rest.delete_interaction_response(self.application_id, self.token)


class ModalResponseMixin(PartialInteraction):
    """Mixin adding modal response helpers."""

    __slots__: typing.Sequence[str] = ()

    async def create_modal_response(
        self,
        title: str,
        custom_id: str,
        component: undefined.UndefinedOr[special_endpoints.ComponentBuilder] = undefined.UNDEFINED,
        components: undefined.UndefinedOr[typing.Sequence[special_endpoints.ComponentBuilder]] = undefined.UNDEFINED,
    ) -> InteractionCallbackResponse:
        """Open a modal response."""
        return await self.app.rest.create_modal_response(
            self.id, self.token, title=title, custom_id=custom_id, component=component, components=components
        )

    def build_modal_response(self, title: str, custom_id: str) -> special_endpoints.InteractionModalBuilder:
        """Create a builder for a modal response."""
        return self.app.rest.interaction_modal_builder(title=title, custom_id=custom_id)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class InteractionMember(guilds.Member):
    """Member data attached to an interaction."""

    permissions: permissions_.Permissions = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class InteractionChannel(channels.PartialChannel):
    """Partial channel data attached to an interaction."""

    permissions: permissions_.Permissions = attrs.field(eq=False, hash=False, repr=True)
    app_permissions: permissions_.Permissions | None = attrs.field(eq=False, hash=False, repr=False)
    parent_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    thread_metadata: channels.ThreadMetadata | None = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ResolvedOptionData:
    """Entities resolved from command option values."""

    attachments: typing.Mapping[snowflakes.Snowflake, messages.Attachment] = attrs.field(repr=False)
    channels: typing.Mapping[snowflakes.Snowflake, InteractionChannel] = attrs.field(repr=False)
    members: typing.Mapping[snowflakes.Snowflake, InteractionMember] = attrs.field(repr=False)
    messages: typing.Mapping[snowflakes.Snowflake, messages.Message] = attrs.field(repr=False)
    roles: typing.Mapping[snowflakes.Snowflake, guilds.Role] = attrs.field(repr=False)
    users: typing.Mapping[snowflakes.Snowflake, users.User] = attrs.field(repr=False)
