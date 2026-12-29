# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Application command and autocomplete interaction models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "COMMAND_RESPONSE_TYPES",
    "AutocompleteInteraction",
    "AutocompleteInteractionOption",
    "BaseCommandInteraction",
    "CommandInteraction",
    "CommandInteractionMetadata",
    "CommandInteractionOption",
    "CommandResponseTypesT",
)

import typing

import attrs

from xuanqiao import commands
from xuanqiao import snowflakes
from xuanqiao import undefined
from xuanqiao.interactions import base_interactions
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import permissions_
    from xuanqiao._typing_facade import special_endpoints
    from xuanqiao._typing_facade import users_

COMMAND_RESPONSE_TYPES: typing.Final[typing.AbstractSet[CommandResponseTypesT]] = frozenset(
    [base_interactions.ResponseType.MESSAGE_CREATE, base_interactions.ResponseType.DEFERRED_MESSAGE_CREATE]
)
CommandResponseTypesT = typing.Literal[
    base_interactions.ResponseType.MESSAGE_CREATE, 4, base_interactions.ResponseType.DEFERRED_MESSAGE_CREATE, 5
]


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class CommandInteractionOption:
    """An option supplied with a command interaction."""

    name: str = attrs.field(repr=True)
    type: commands.OptionType | int = attrs.field(repr=True)
    value: snowflakes.Snowflake | str | int | float | bool | None = attrs.field(repr=True)
    options: typing.Sequence[CommandInteractionOption] | None = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutocompleteInteractionOption(CommandInteractionOption):
    """Command option supplied during autocomplete."""

    is_focused: bool = attrs.field(default=False, repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class BaseCommandInteraction(base_interactions.PartialInteraction):
    """Fields shared by command and autocomplete interactions."""

    command_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    command_name: str = attrs.field(eq=False, hash=False, repr=True)
    command_type: commands.CommandType | int = attrs.field(eq=False, hash=False, repr=True)
    registered_guild_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)

    async def fetch_command(self) -> commands.PartialCommand:
        """Fetch the command invoked by this interaction."""
        return await self.app.rest.fetch_application_command(
            application=self.application_id, command=self.id, guild=self.guild_id or undefined.UNDEFINED
        )


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class CommandInteraction(
    BaseCommandInteraction,
    base_interactions.MessageResponseMixin[CommandResponseTypesT],
    base_interactions.ModalResponseMixin,
):
    """An application command interaction."""

    options: typing.Sequence[CommandInteractionOption] = attrs.field(eq=False, hash=False, repr=True)
    resolved: base_interactions.ResolvedOptionData | None = attrs.field(eq=False, hash=False, repr=False)
    target_id: snowflakes.Snowflake | None = attrs.field(default=None, eq=False, hash=False, repr=True)

    def build_response(self) -> special_endpoints.InteractionMessageBuilder:
        """Create a message response builder."""
        return self.app.rest.interaction_message_builder(base_interactions.ResponseType.MESSAGE_CREATE)

    def build_deferred_response(self) -> special_endpoints.InteractionDeferredBuilder:
        """Create a deferred message response builder."""
        return self.app.rest.interaction_deferred_builder(base_interactions.ResponseType.DEFERRED_MESSAGE_CREATE)

    @property
    def app_permissions(self) -> permissions_.Permissions:
        return typing.cast("permissions_.Permissions", self._app_permissions)

    @app_permissions.setter
    def app_permissions(self, value: permissions_.Permissions | None) -> None:
        self._app_permissions = value


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class AutocompleteInteraction(BaseCommandInteraction):
    """An autocomplete interaction."""

    options: typing.Sequence[AutocompleteInteractionOption] = attrs.field(eq=False, hash=False, repr=True)

    def build_response(
        self, choices: typing.Sequence[special_endpoints.AutocompleteChoiceBuilder]
    ) -> special_endpoints.InteractionAutocompleteBuilder:
        """Create an autocomplete response builder."""
        return self.app.rest.interaction_autocomplete_builder(choices)

    async def create_response(self, choices: typing.Sequence[special_endpoints.AutocompleteChoiceBuilder]) -> None:
        """Send an autocomplete response."""
        await self.app.rest.create_autocomplete_response(self.id, self.token, choices)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class CommandInteractionMetadata(base_interactions.PartialInteractionMetadata):
    """Metadata for messages produced by command interactions."""

    target_user: users_.User | None = attrs.field(eq=False, hash=False, repr=True)
    target_message_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
