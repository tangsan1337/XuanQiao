# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Guild template models."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("Template", "TemplateGuild", "TemplateRole")

import typing

import attrs

from xuanqiao import guilds
from xuanqiao import undefined
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import channels_
    from xuanqiao._typing_facade import colors
    from xuanqiao._typing_facade import permissions_
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class TemplateRole(guilds.PartialRole):
    """Partial role attached to a guild template."""

    permissions: permissions_.Permissions = attrs.field(eq=False, hash=False, repr=False)
    color: colors.Color = attrs.field(eq=False, hash=False, repr=True)
    is_hoisted: bool = attrs.field(eq=False, hash=False, repr=True)
    is_mentionable: bool = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class TemplateGuild(guilds.PartialGuild):
    """Partial guild embedded in a guild template."""

    description: str | None = attrs.field(eq=False, hash=False, repr=False)
    verification_level: guilds.GuildVerificationLevel | int = attrs.field(eq=False, hash=False, repr=False)
    default_message_notifications: guilds.GuildMessageNotificationsLevel | int = attrs.field(
        eq=False, hash=False, repr=False
    )
    explicit_content_filter: guilds.GuildExplicitContentFilterLevel | int = attrs.field(
        eq=False, hash=False, repr=False
    )
    preferred_locale: str = attrs.field(eq=False, hash=False, repr=False)
    afk_timeout: datetime.timedelta = attrs.field(eq=False, hash=False, repr=False)
    roles: typing.Mapping[snowflakes.Snowflake, TemplateRole] = attrs.field(eq=False, hash=False, repr=False)
    channels: typing.Mapping[snowflakes.Snowflake, channels_.GuildChannel] = attrs.field(
        eq=False, hash=False, repr=False
    )
    afk_channel_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    system_channel_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    system_channel_flags: guilds.GuildSystemChannelFlag = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class Template:
    """A guild template that can create new guilds."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    code: str = attrs.field(hash=True, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=True)
    description: str | None = attrs.field(eq=False, hash=False, repr=False)
    usage_count: int = attrs.field(eq=False, hash=False, repr=True)
    creator: users.User = attrs.field(eq=False, hash=False, repr=False)
    created_at: datetime.datetime = attrs.field(eq=False, hash=False, repr=True)
    updated_at: datetime.datetime = attrs.field(eq=False, hash=False, repr=True)
    source_guild: TemplateGuild = attrs.field(eq=False, hash=False, repr=True)
    is_unsynced: bool = attrs.field(eq=False, hash=False, repr=False)

    async def fetch_self(self) -> Template:
        """Fetch an up-to-date copy of this template."""
        return await self.app.rest.fetch_template(self.code)

    async def edit(
        self,
        *,
        name: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        description: undefined.UndefinedNoneOr[str] = undefined.UNDEFINED,
    ) -> Template:
        """Edit this template's name or description."""
        return await self.app.rest.edit_template(self.source_guild, self, name=name, description=description)

    async def delete(self) -> None:
        """Delete this template."""
        await self.app.rest.delete_template(self.source_guild, self)

    async def sync(self) -> Template:
        """Sync this template with its source guild."""
        return await self.app.rest.sync_guild_template(self.source_guild.id, self.code)

    def __str__(self) -> str:
        return f"https://discord.new/{self.code}"
