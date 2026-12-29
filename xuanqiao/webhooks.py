# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Webhook models and executable webhook message helpers."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "ApplicationWebhook",
    "ChannelFollowerWebhook",
    "ExecutableWebhook",
    "IncomingWebhook",
    "PartialWebhook",
    "WebhookType",
)

import abc
import enum
import typing

import attrs
import typing_extensions

from xuanqiao import channels as channels_
from xuanqiao import snowflakes
from xuanqiao import undefined
from xuanqiao import urls
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import embeds_
    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import files_
    from xuanqiao._typing_facade import guilds_
    from xuanqiao._typing_facade import messages_
    from xuanqiao._typing_facade import special_endpoints
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users_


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
class WebhookType(_IntEnum):
    """Kind of Discord webhook."""

    INCOMING = 1
    CHANNEL_FOLLOWER = 2
    APPLICATION = 3


class ExecutableWebhook(abc.ABC):
    """Mixin exposing webhook message execution methods."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def app(self) -> traits.RESTAware:
        """Client application used to make requests."""

    @property
    @abc.abstractmethod
    def webhook_id(self) -> snowflakes.Snowflake:
        """ID used when executing this entity as a webhook."""

    @property
    @abc.abstractmethod
    def token(self) -> str | None:
        """Webhook token, if known."""

    async def execute(
        self,
        content: undefined.UndefinedOr[object] = undefined.UNDEFINED,
        *,
        username: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        avatar_url: undefined.UndefinedType | str | files.URL = undefined.UNDEFINED,
        tts: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        attachment: undefined.UndefinedOr[files_.Resourceish] = undefined.UNDEFINED,
        attachments: undefined.UndefinedOr[typing.Sequence[files_.Resourceish]] = undefined.UNDEFINED,
        component: undefined.UndefinedOr[special_endpoints.ComponentBuilder] = undefined.UNDEFINED,
        components: undefined.UndefinedOr[typing.Sequence[special_endpoints.ComponentBuilder]] = undefined.UNDEFINED,
        embed: undefined.UndefinedOr[embeds_.Embed] = undefined.UNDEFINED,
        embeds: undefined.UndefinedOr[typing.Sequence[embeds_.Embed]] = undefined.UNDEFINED,
        poll: undefined.UndefinedOr[special_endpoints.PollBuilder] = undefined.UNDEFINED,
        mentions_everyone: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        user_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[users_.PartialUser] | bool
        ] = undefined.UNDEFINED,
        role_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds_.PartialRole] | bool
        ] = undefined.UNDEFINED,
        flags: undefined.UndefinedType | int | messages_.MessageFlag = undefined.UNDEFINED,
    ) -> messages_.Message:
        """Execute this webhook and send a message."""
        if not self.token:
            msg = "Cannot send a message using a webhook where we don't know the token"
            raise ValueError(msg)

        return await self.app.rest.execute_webhook(
            webhook=self.webhook_id,
            token=self.token,
            content=content,
            username=username,
            avatar_url=avatar_url,
            tts=tts,
            attachment=attachment,
            attachments=attachments,
            component=component,
            components=components,
            embed=embed,
            embeds=embeds,
            poll=poll,
            mentions_everyone=mentions_everyone,
            user_mentions=user_mentions,
            role_mentions=role_mentions,
            flags=flags,
        )

    async def fetch_message(self, message: snowflakes.SnowflakeishOr[messages_.Message]) -> messages_.Message:
        """Fetch a message previously sent by this webhook."""
        if self.token is None:
            msg = "Cannot fetch a message using a webhook where we don't know the token"
            raise ValueError(msg)

        return await self.app.rest.fetch_webhook_message(self.webhook_id, token=self.token, message=message)

    async def edit_message(
        self,
        message: snowflakes.SnowflakeishOr[messages_.Message],
        content: undefined.UndefinedNoneOr[object] = undefined.UNDEFINED,
        *,
        attachment: undefined.UndefinedNoneOr[files.Resourceish | messages_.Attachment] = undefined.UNDEFINED,
        attachments: undefined.UndefinedNoneOr[
            typing.Sequence[files.Resourceish | messages_.Attachment]
        ] = undefined.UNDEFINED,
        component: undefined.UndefinedNoneOr[special_endpoints.ComponentBuilder] = undefined.UNDEFINED,
        components: undefined.UndefinedNoneOr[
            typing.Sequence[special_endpoints.ComponentBuilder]
        ] = undefined.UNDEFINED,
        embed: undefined.UndefinedNoneOr[embeds_.Embed] = undefined.UNDEFINED,
        embeds: undefined.UndefinedNoneOr[typing.Sequence[embeds_.Embed]] = undefined.UNDEFINED,
        mentions_everyone: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        user_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[users_.PartialUser] | bool
        ] = undefined.UNDEFINED,
        role_mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds_.PartialRole] | bool
        ] = undefined.UNDEFINED,
    ) -> messages_.Message:
        """Edit a message previously sent by this webhook."""
        if self.token is None:
            msg = "Cannot edit a message using a webhook where we don't know the token"
            raise ValueError(msg)

        return await self.app.rest.edit_webhook_message(
            self.webhook_id,
            token=self.token,
            message=message,
            content=content,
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

    async def delete_message(self, message: snowflakes.SnowflakeishOr[messages_.Message]) -> None:
        """Delete a message previously sent by this webhook."""
        if self.token is None:
            msg = "Cannot delete a message using a webhook where we don't know the token"
            raise ValueError(msg)

        await self.app.rest.delete_webhook_message(self.webhook_id, token=self.token, message=message)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialWebhook(snowflakes.Unique):
    """Base webhook model carrying the common webhook fields."""

    _app: traits.RESTAware = attrs.field(
        alias="app", repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    type: WebhookType | int = attrs.field(eq=False, hash=False, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=True)
    avatar_hash: str | None = attrs.field(eq=False, hash=False, repr=False)
    _application_id: snowflakes.Snowflake | None = attrs.field(alias="application_id", eq=False, hash=False, repr=False)

    @typing_extensions.override
    def __str__(self) -> str:
        name = typing.cast("object", self.name)
        return str(name) if name is not None else f"Unnamed webhook ID {self.id}"

    @property
    def mention(self) -> str:
        """Raw mention string for the webhook's synthetic user."""
        return f"<@{self.id}>"

    @property
    def default_avatar_url(self) -> files_.URL:
        """Default avatar URL for the webhook's synthetic user."""
        return routes.CDN_DEFAULT_USER_AVATAR.compile_to_file(urls.CDN_URL, style=0, file_format="png")

    def make_avatar_url(
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Build the webhook avatar URL, if an avatar is set."""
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

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value

    @property
    def application_id(self) -> snowflakes.Snowflake | None:
        return self._application_id

    @application_id.setter
    def application_id(self, value: snowflakes.Snowflake | None) -> None:
        self._application_id = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class IncomingWebhook(PartialWebhook, ExecutableWebhook):
    """An incoming webhook that can execute messages."""

    channel_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    guild_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    author: users_.User | None = attrs.field(eq=False, hash=False, repr=True)
    _token: str | None = attrs.field(alias="token", eq=False, hash=False, repr=False)

    @property
    @typing_extensions.override
    def webhook_id(self) -> snowflakes.Snowflake:
        return self.id

    async def delete(self, *, use_token: undefined.UndefinedOr[bool] = undefined.UNDEFINED) -> None:
        """Delete this webhook using its token or bot authorization."""
        token: undefined.UndefinedOr[str] = undefined.UNDEFINED
        if use_token:
            if self.token is None:
                msg = "This webhook's token is unknown, so cannot be used"
                raise ValueError(msg)
            token = self.token
        elif use_token is undefined.UNDEFINED and self.token:
            token = self.token

        await self.app.rest.delete_webhook(self.id, token=token)

    async def edit(
        self,
        *,
        name: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        avatar: undefined.UndefinedNoneOr[files_.Resource[files_.AsyncReader]] = undefined.UNDEFINED,
        channel: undefined.UndefinedOr[snowflakes.SnowflakeishOr[channels_.WebhookChannelT]] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        use_token: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
    ) -> IncomingWebhook:
        """Edit this webhook using its token or bot authorization."""
        token: undefined.UndefinedOr[str] = undefined.UNDEFINED
        if use_token:
            if self.token is None:
                msg = "This webhook's token is unknown, so cannot be used"
                raise ValueError(msg)
            token = self.token
        elif use_token is undefined.UNDEFINED and self.token:
            token = self.token

        webhook = await self.app.rest.edit_webhook(
            self.id, token=token, name=name, avatar=avatar, channel=channel, reason=reason
        )
        assert isinstance(webhook, IncomingWebhook)
        return webhook

    async def fetch_channel(self) -> channels_.WebhookChannelT:
        """Fetch the channel targeted by this webhook."""
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels_.WebhookChannelTypes)
        return channel

    async def fetch_self(self, *, use_token: undefined.UndefinedOr[bool] = undefined.UNDEFINED) -> IncomingWebhook:
        """Fetch up-to-date data for this webhook."""
        token: undefined.UndefinedOr[str] = undefined.UNDEFINED
        if use_token:
            if self.token is None:
                msg = "This webhook's token is unknown, so cannot be used"
                raise ValueError(msg)
            token = self.token
        elif use_token is undefined.UNDEFINED and self.token:
            token = self.token

        webhook = await self.app.rest.fetch_webhook(self.id, token=token)
        assert isinstance(webhook, IncomingWebhook)
        return webhook

    @property
    def token(self) -> str | None:
        return self._token

    @token.setter
    def token(self, value: str | None) -> None:
        self._token = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ChannelFollowerWebhook(PartialWebhook):
    """A webhook following announcements from another channel."""

    channel_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    guild_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    author: users_.User | None = attrs.field(eq=False, hash=False, repr=True)
    source_channel: channels_.PartialChannel | None = attrs.field(eq=False, hash=False, repr=True)
    source_guild: guilds_.PartialGuild | None = attrs.field(eq=False, hash=False, repr=True)

    async def delete(self) -> None:
        """Delete this webhook."""
        await self.app.rest.delete_webhook(self.id)

    async def edit(
        self,
        *,
        name: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        avatar: undefined.UndefinedNoneOr[files_.Resource[files_.AsyncReader]] = undefined.UNDEFINED,
        channel: undefined.UndefinedOr[snowflakes.SnowflakeishOr[channels_.WebhookChannelT]] = undefined.UNDEFINED,
        reason: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> ChannelFollowerWebhook:
        """Edit this webhook."""
        webhook = await self.app.rest.edit_webhook(self.id, name=name, avatar=avatar, channel=channel, reason=reason)
        assert isinstance(webhook, ChannelFollowerWebhook)
        return webhook

    async def fetch_channel(self) -> channels_.WebhookChannelT:
        """Fetch the channel targeted by this webhook."""
        channel = await self.app.rest.fetch_channel(self.channel_id)
        assert isinstance(channel, channels_.WebhookChannelTypes)
        return channel

    async def fetch_self(self) -> ChannelFollowerWebhook:
        """Fetch up-to-date data for this webhook."""
        webhook = await self.app.rest.fetch_webhook(self.id)
        assert isinstance(webhook, ChannelFollowerWebhook)
        return webhook


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ApplicationWebhook(PartialWebhook):
    """An application webhook created by the interactions flow."""

    @property
    def application_id(self) -> snowflakes.Snowflake:
        return typing.cast("snowflakes.Snowflake", self._application_id)

    @application_id.setter
    def application_id(self, value: snowflakes.Snowflake | None) -> None:
        self._application_id = value
