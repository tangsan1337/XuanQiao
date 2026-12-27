# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: utils.hooks.basic."""

from __future__ import annotations

import typing as t

import xuanqiao
from xuanqiao.command.abc.hookable import HookResult
from xuanqiao.command.context import Context
from xuanqiao.command.errors import BotMissingPermissionsError
from xuanqiao.command.errors import DMOnlyError
from xuanqiao.command.errors import GuildOnlyError
from xuanqiao.command.errors import InvokerMissingPermissionsError
from xuanqiao.command.errors import NotOwnerError


def guild_only(ctx: Context[t.Any]) -> HookResult:
    """A pre-execution hook that aborts the execution of a command if it is invoked outside of a guild.

    Example
    --------
    ```py
    @command.with_hook(command.guild_only)
    ```

    Raises
    ------
    GuildOnlyError
        If the command is invoked outside of a guild.
    """
    if ctx.guild_id is None:
        msg = "This command can only be used in a guild."
        raise GuildOnlyError(msg)
    return HookResult()


def dm_only(ctx: Context[t.Any]) -> HookResult:
    """A pre-execution hook that aborts the execution of a command if it is invoked outside of a DM.

    Example
    --------
    ```py
    @command.with_hook(command.dm_only)
    ```

    Raises
    ------
    DMOnlyError
        If the command is invoked outside of a DM.
    """
    if ctx.guild_id is not None:
        msg = "This command can only be used in a DM."
        raise DMOnlyError(msg)
    return HookResult()


def owner_only(ctx: Context[t.Any]) -> HookResult:
    """A pre-execution hook that aborts the execution of a command if it is invoked by a non-owner.

    Example
    --------
    ```py
    @command.with_hook(command.owner_only)
    ```

    Raises
    ------
    NotOwnerError
        If the command is invoked by a non-owner.
    """
    if ctx.author.id not in ctx.client.owner_ids:
        msg = "This command can only be used by the application owners."
        raise NotOwnerError(msg)
    return HookResult()


def _has_permissions(ctx: Context[t.Any], perms: xuanqiao.Permissions) -> HookResult:
    """Check if the invoker has the specified permissions."""
    if ctx.member is None:
        msg = "This command can only be used in a guild."
        raise GuildOnlyError(msg)
    missing_perms = ~ctx.member.permissions & perms
    if missing_perms is not xuanqiao.Permissions.NONE:
        raise InvokerMissingPermissionsError(
            missing_perms, f"Invoker is missing '{missing_perms}' permissions to run this command."
        )
    return HookResult()


def has_permissions(perms: xuanqiao.Permissions) -> t.Callable[[Context[t.Any]], HookResult]:
    """A pre-execution hook that aborts the execution of a command if the invoker is missing the specified permissions
    in the channel the command was invoked in.

    Parameters
    ----------
    perms : xuanqiao.Permissions
        The permissions to check for.

    Raises
    ------
    GuildOnlyError
        If the command is invoked outside of a guild.
    InvokerMissingPermissionsError
        If the invoker is missing some of the specified permissions.

    Example
    --------
    ```py
    @command.with_hook(command.has_permissions(xuanqiao.Permissions.MANAGE_CHANNELS | xuanqiao.Permissions.MANAGE_GUILD))
    ```
    You can combine permissions with the bitwise OR operator (`|`).

    !!! note
        This hook requires the command to be invoked in a guild, and implies the [`guild_only`][xuanqiao.command.utils.hooks.guild_only] hook.
    """
    return lambda ctx: _has_permissions(ctx, perms)


def _bot_has_permissions(ctx: Context[t.Any], perms: xuanqiao.Permissions) -> HookResult:
    """Check if the bot has the specified permissions."""
    missing_perms = ~ctx.app_permissions & perms
    if missing_perms is not xuanqiao.Permissions.NONE:
        raise BotMissingPermissionsError(
            missing_perms, f"Bot is missing '{missing_perms}' permissions to run this command."
        )
    return HookResult()


def bot_has_permissions(perms: xuanqiao.Permissions) -> t.Callable[[Context[t.Any]], HookResult]:
    """A pre-execution hook that aborts the execution of a command if the bot is missing the specified permissions
    in the channel the command was invoked in.

    Parameters
    ----------
    perms : xuanqiao.Permissions
        The permissions to check for.

    Raises
    ------
    GuildOnlyError
        If the command is invoked outside of a guild.
    BotMissingPermissionsError
        If the bot is missing some of the specified permissions.

    Example
    --------
    ```py
    @command.with_hook(command.bot_has_permissions(xuanqiao.Permissions.MANAGE_CHANNELS | xuanqiao.Permissions.MANAGE_GUILD))
    ```
    You can combine permissions with the bitwise OR operator (`|`).

    !!! note
        This hook requires the command to be invoked in a guild, and implies the [`guild_only`][xuanqiao.command.utils.hooks.guild_only] hook.
    """
    return lambda ctx: _bot_has_permissions(ctx, perms)
