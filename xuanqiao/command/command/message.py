# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: command.message."""

from __future__ import annotations

import typing as t

import attr

import xuanqiao
from xuanqiao.command.abc.command import CallableCommandBase
from xuanqiao.command.context import AutodeferMode
from xuanqiao.command.context import Context
from xuanqiao.command.errors import CommandInvokeError
from xuanqiao.command.internal.types import ClientT
from xuanqiao.command.internal.types import MessageCommandCallbackT
from xuanqiao.command.internal.types import ResponseBuilderT

if t.TYPE_CHECKING:
    import asyncio

    from xuanqiao._typing_facade import CallableCommandProto
__all__ = ("MessageCommand", "message_command")


@attr.define(slots=True, kw_only=True)
class MessageCommand(CallableCommandBase[ClientT, xuanqiao.api.ContextMenuCommandBuilder]):
    """A context menu command that is invoked by right-clicking a message."""

    @property
    def command_type(self) -> xuanqiao.CommandType:
        return xuanqiao.CommandType.MESSAGE

    @property
    def qualified_name(self) -> t.Sequence[str]:
        return (self.name,)

    def _get_context(
        self, interaction: xuanqiao.CommandInteraction, command: CallableCommandProto[ClientT]
    ) -> Context[ClientT]:
        assert self.client is not None
        return Context(self.client, command, interaction)

    def build(
        self, id: xuanqiao.Snowflake | xuanqiao.UndefinedType = xuanqiao.UNDEFINED
    ) -> xuanqiao.api.ContextMenuCommandBuilder:
        return xuanqiao.impl.ContextMenuCommandBuilder(
            name=self.name,
            id=id,
            type=self.command_type,
            default_member_permissions=self.default_permissions,
            context_types=self.invocation_contexts,
            integration_types=self.integration_types,
            is_nsfw=self.is_nsfw,
            name_localizations={str(key): value for key, value in self.name_localizations.items()},
        )

    async def invoke(
        self, interaction: xuanqiao.CommandInteraction, *args: t.Any, **kwargs: t.Any
    ) -> asyncio.Future[ResponseBuilderT] | None:
        if interaction.command_type is not xuanqiao.CommandType.MESSAGE:
            msg = "Cannot invoke a message command with a non-message command interaction."
            raise CommandInvokeError(msg)
        assert interaction.resolved is not None
        assert interaction.target_id is not None
        target = interaction.resolved.messages[interaction.target_id]
        return await super().invoke(interaction, target, *args, **kwargs)


def message_command(
    name: str,
    *,
    guilds: t.Sequence[xuanqiao.PartialGuild | xuanqiao.Snowflakeish] | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
    integration_types: t.Sequence[xuanqiao.ApplicationIntegrationType] | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
    invocation_contexts: t.Sequence[xuanqiao.ApplicationContextType] | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
    is_nsfw: bool | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
    autodefer: bool | AutodeferMode | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
    default_permissions: xuanqiao.Permissions | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
    name_localizations: t.Mapping[xuanqiao.Locale, str] | None = None,
) -> t.Callable[[MessageCommandCallbackT[ClientT]], MessageCommand[ClientT]]:
    """A decorator that creates a context-menu command on a message.

    !!! note
        Parameters left as `xuanqiao.UNDEFINED` will be inherited from the parent plugin or client.

    Parameters
    ----------
    name : str
        The name of the command.
    guilds : t.Sequence[xuanqiao.PartialGuild | xuanqiao.Snowflakeish] | xuanqiao.UndefinedType
        The guilds this command should be enabled in, if left as undefined, the command is global
    integration_types : t.Sequence[xuanqiao.ApplicationIntegrationType] | xuanqiao.UndefinedType
        The integration types this command supports the installation of
    invocation_contexts : t.Sequence[xuanqiao.ApplicationContextType] | xuanqiao.UndefinedType
        The context types this command can be invoked in
    is_nsfw : bool | xuanqiao.UndefinedType
        Whether this command is NSFW.
    autodefer : bool | AutodeferMode | xuanqiao.UndefinedType
        If True, this command will be automatically deferred if it takes longer than 2 seconds to respond
    default_permissions : xuanqiao.Permissions | xuanqiao.UndefinedType
        The default permissions for this command.
        Keep in mind that guild administrators can change this, it should only be used to provide safe defaults.
    name_localizations : t.Mapping[xuanqiao.Locale, str] | None
        The localizations for this command's name.

    Example
    --------
    ```py
    @client.include
    @command.message_command(name="Say Hi", description="Say hi!")
    async def hi_msg(
        ctx: command.GatewayContext, message: xuanqiao.Message
    ) -> None:
        await ctx.respond(f"Hey {message.author}!")
    ```
    """

    def decorator(callback: MessageCommandCallbackT[ClientT]) -> MessageCommand[ClientT]:
        guild_ids = (
            tuple(xuanqiao.Snowflake(i) for i in guilds)
            if not isinstance(guilds, xuanqiao.UndefinedType)
            else xuanqiao.UNDEFINED
        )
        return MessageCommand(
            callback=callback,
            name=name,
            autodefer=AutodeferMode(autodefer) if isinstance(autodefer, bool) else autodefer,
            guilds=guild_ids,
            integration_types=integration_types,
            invocation_contexts=invocation_contexts,
            is_nsfw=is_nsfw,
            default_permissions=default_permissions,
            name_localizations=name_localizations or {},
        )

    return decorator
