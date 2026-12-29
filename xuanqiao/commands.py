# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Application command models and permission overrides."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "CommandChoice",
    "CommandOption",
    "CommandPermission",
    "CommandPermissionType",
    "CommandType",
    "ContextMenuCommand",
    "GuildCommandPermissions",
    "OptionType",
    "PartialCommand",
    "SlashCommand",
)

import enum
import typing

import attrs

from xuanqiao import permissions
from xuanqiao import snowflakes
from xuanqiao import undefined
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import applications
    from xuanqiao._typing_facade import channels
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import locales
    from xuanqiao._typing_facade import traits


class _CommandIntEnum(enum.IntEnum):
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


class CommandType(_CommandIntEnum):
    """Type of an application command."""

    SLASH = 1
    USER = 2
    MESSAGE = 3


@typing.final
class OptionType(_CommandIntEnum):
    """Type of an application command option."""

    SUB_COMMAND = 1
    SUB_COMMAND_GROUP = 2
    STRING = 3
    INTEGER = 4
    BOOLEAN = 5
    USER = 6
    CHANNEL = 7
    ROLE = 8
    MENTIONABLE = 9
    FLOAT = 10
    ATTACHMENT = 11


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class CommandChoice:
    """A fixed choice for a command option."""

    name: str = attrs.field(repr=True)
    name_localizations: typing.Mapping[locales.Locale | str, str] = attrs.field(
        eq=False,
        factory=typing.cast("typing.Callable[[], dict[locales.Locale | str, str]]", dict),
        hash=False,
        repr=False,
    )
    value: str | int | float = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class CommandOption:
    """An argument accepted by an application command."""

    type: OptionType | int = attrs.field(repr=True)
    name: str = attrs.field(repr=True)
    description: str = attrs.field(repr=False)
    is_required: bool = attrs.field(default=False, repr=False)
    choices: typing.Sequence[CommandChoice] | None = attrs.field(default=None, repr=False)
    options: typing.Sequence[CommandOption] | None = attrs.field(default=None, repr=False)
    channel_types: typing.Sequence[channels.ChannelType | int] | None = attrs.field(default=None, repr=False)
    autocomplete: bool = attrs.field(default=False, repr=False)
    min_value: int | float | None = attrs.field(default=None, repr=False)
    max_value: int | float | None = attrs.field(default=None, repr=False)
    name_localizations: typing.Mapping[locales.Locale | str, str] = attrs.field(
        eq=False,
        factory=typing.cast("typing.Callable[[], dict[locales.Locale | str, str]]", dict),
        hash=False,
        repr=False,
    )
    description_localizations: typing.Mapping[locales.Locale | str, str] = attrs.field(
        eq=False,
        factory=typing.cast("typing.Callable[[], dict[locales.Locale | str, str]]", dict),
        hash=False,
        repr=False,
    )
    min_length: int | None = attrs.field(default=None, repr=False)
    max_length: int | None = attrs.field(default=None, repr=False)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialCommand(snowflakes.Unique):
    """Base model for a Discord application command."""

    app: traits.RESTAware = attrs.field(eq=False, hash=False, repr=False)
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    type: CommandType = attrs.field(hash=True, repr=True)
    application_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=True)
    default_member_permissions: permissions.Permissions = attrs.field(eq=False, hash=False, repr=True)
    is_nsfw: bool = attrs.field(eq=False, hash=False, repr=True)
    guild_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    version: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    name_localizations: typing.Mapping[locales.Locale | str, str] = attrs.field(eq=False, hash=False, repr=False)
    integration_types: typing.Sequence[applications.ApplicationIntegrationType] = attrs.field(
        eq=False, hash=False, repr=False
    )
    context_types: typing.Sequence[applications.ApplicationContextType] = attrs.field(eq=False, hash=False, repr=False)

    async def fetch_self(self) -> PartialCommand:
        """Fetch an up-to-date version of this command."""
        return await self.app.rest.fetch_application_command(
            self.application_id, self.id, undefined.UNDEFINED if self.guild_id is None else self.guild_id
        )

    async def edit(
        self,
        *,
        name: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        options: undefined.UndefinedOr[typing.Sequence[CommandOption]] = undefined.UNDEFINED,
    ) -> PartialCommand:
        """Edit this application command."""
        return await self.app.rest.edit_application_command(
            self.application_id,
            self.id,
            undefined.UNDEFINED if self.guild_id is None else self.guild_id,
            name=name,
            description=description,
            options=options,
        )

    async def delete(self) -> None:
        """Delete this application command."""
        await self.app.rest.delete_application_command(
            self.application_id, self.id, undefined.UNDEFINED if self.guild_id is None else self.guild_id
        )

    async def fetch_guild_permissions(
        self, guild: snowflakes.SnowflakeishOr[guilds.PartialGuild], /
    ) -> GuildCommandPermissions:
        """Fetch command permissions for a guild."""
        return await self.app.rest.fetch_application_command_permissions(
            application=self.application_id, command=self.id, guild=guild
        )

    async def set_guild_permissions(
        self, guild: snowflakes.SnowflakeishOr[guilds.PartialGuild], permissions: typing.Sequence[CommandPermission]
    ) -> GuildCommandPermissions:
        """Overwrite command permissions for a guild."""
        return await self.app.rest.set_application_command_permissions(
            application=self.application_id, command=self.id, guild=guild, permissions=permissions
        )

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class SlashCommand(PartialCommand):
    """A slash command."""

    description: str = attrs.field(eq=False, hash=False, repr=False)
    description_localizations: typing.Mapping[locales.Locale | str, str] = attrs.field(eq=False, hash=False, repr=False)
    options: typing.Sequence[CommandOption] | None = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ContextMenuCommand(PartialCommand):
    """A user or message context-menu command."""


class CommandPermissionType(_CommandIntEnum):
    """Target entity type of a command permission override."""

    ROLE = 1
    USER = 2
    CHANNEL = 3


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class CommandPermission:
    """Permission override for a command."""

    id: snowflakes.Snowflake = attrs.field(converter=snowflakes.Snowflake)
    type: CommandPermissionType | int = attrs.field(converter=CommandPermissionType)
    has_access: bool = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class GuildCommandPermissions:
    """Permissions configured for a command in a guild."""

    id: snowflakes.Snowflake = attrs.field()
    application_id: snowflakes.Snowflake = attrs.field()
    command_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake = attrs.field()
    permissions: typing.Sequence[CommandPermission] = attrs.field()
