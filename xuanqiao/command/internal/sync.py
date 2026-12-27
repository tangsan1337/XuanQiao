# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: internal.sync."""

from __future__ import annotations

import itertools
import json
import logging
import typing as t
from collections import defaultdict
from contextlib import suppress

import xuanqiao
from xuanqiao.command.errors import GlobalCommandPublishFailedError
from xuanqiao.command.errors import GuildCommandPublishFailedError

if t.TYPE_CHECKING:
    from xuanqiao.command.abc.client import Client
    from xuanqiao.command.abc.command import CommandBase
    from xuanqiao.command.internal.types import AppT
__all__ = ("_sync_commands",)
CommandMapping: t.TypeAlias = "dict[xuanqiao.CommandType, dict[str, CommandBase[t.Any, t.Any]]]"
logger = logging.getLogger(__name__)


def _rebuild_xuanqiao_command(
    command: xuanqiao.PartialCommand,
) -> xuanqiao.api.SlashCommandBuilder | xuanqiao.api.ContextMenuCommandBuilder:
    """Create a builder out of a partial xuanqiao command.

    Parameters
    ----------
    command : xuanqiao.PartialCommand
        The command to rebuild.

    Returns
    -------
    xuanqiao.api.SlashCommandBuilder | xuanqiao.api.ContextMenuCommandBuilder
        The builder for the command.

    Raises
    ------
    NotImplementedError
        The command type is not supported.
    """
    if isinstance(command, xuanqiao.SlashCommand):
        return xuanqiao.impl.SlashCommandBuilder(
            name=command.name,
            id=command.id,
            description=command.description,
            options=list(command.options) if command.options else [],
            default_member_permissions=command.default_member_permissions,
            is_nsfw=command.is_nsfw,
            integration_types=command.integration_types,
            context_types=command.context_types,
            name_localizations=command.name_localizations,
            description_localizations=command.description_localizations,
        )
    if command.type is xuanqiao.CommandType.MESSAGE or command.type is xuanqiao.CommandType.USER:
        return xuanqiao.impl.ContextMenuCommandBuilder(
            name=command.name,
            id=command.id,
            type=command.type,
            default_member_permissions=command.default_member_permissions,
            is_nsfw=command.is_nsfw,
            integration_types=command.integration_types,
            context_types=command.context_types,
            name_localizations=command.name_localizations,
        )
    msg = f"Command type {command.type} is not supported."
    raise NotImplementedError(msg)


def _compare_commands(local_command: CommandBase[t.Any, t.Any], remote_command: xuanqiao.PartialCommand) -> bool:
    """Compare a local command to a remote Discord command.

    Parameters
    ----------
    local_command : Command
        The locally registered command to compare.
    remote_command : xuanqiao.PartialCommand
        The remote Discord command to compare.

    Returns
    -------
    bool
        Whether the two commands are equal.
    """
    cmd_dict = local_command._to_dict()
    local_options: list[xuanqiao.CommandOption] = sorted(cmd_dict.get("options", None) or [], key=lambda o: o.name)
    remote_options: list[xuanqiao.CommandOption] = sorted(
        getattr(remote_command, "options", None) or [], key=lambda o: o.name
    )
    return (
        local_command.command_type == remote_command.type
        and local_command.name == remote_command.name
        and (cmd_dict.get("description") == getattr(remote_command, "description", None))
        and (local_command.is_nsfw == remote_command.is_nsfw)
        and (set(local_command.invocation_contexts) == set(remote_command.context_types))
        and (set(local_command.integration_types) == set(remote_command.integration_types))
        and (
            remote_command.guild_id in local_command.guilds
            if remote_command.guild_id is not None and not isinstance(local_command.guilds, xuanqiao.UndefinedType)
            else True
        )
        and (local_options == remote_options)
        and (
            (local_command.default_permissions or xuanqiao.Permissions.NONE)
            == remote_command.default_member_permissions
        )
        and (local_command.name_localizations == remote_command.name_localizations)
        and (
            cmd_dict.get("description_localizations", None)
            == getattr(remote_command, "description_localizations", None)
        )
    )


def _get_empty_mapping() -> CommandMapping:
    """Get an empty command mapping."""
    return {xuanqiao.CommandType.MESSAGE: {}, xuanqiao.CommandType.USER: {}, xuanqiao.CommandType.SLASH: {}}


def _get_all_commands(
    client: Client[AppT],
) -> dict[xuanqiao.Snowflake | None, dict[xuanqiao.CommandType, dict[str, CommandBase[t.Any, t.Any]]]]:
    """Get all commands that should be registered in each guild, with None corresponding to global commands.

    Parameters
    ----------
    client : Client[AppT]
        The client to get commands for.

    Returns
    -------
    dict[xuanqiao.Snowflake | None, dict[xuanqiao.CommandType, dict[str, CommandBase[t.Any, t.Any]]]]
        A mapping of guilds to command types to command names to commands that should be registered.
    """
    mapping: dict[xuanqiao.Snowflake | None, dict[xuanqiao.CommandType, dict[str, CommandBase[t.Any, t.Any]]]] = {}
    for command in itertools.chain(
        client._slash_commands.values(), client._message_commands.values(), client._user_commands.values()
    ):
        guild_ids = (
            command.guilds
            or (command.plugin.default_enabled_guilds if command.plugin else None)
            or client.default_enabled_guilds
            or None
        )
        if guild_ids:
            for guild_id in guild_ids:
                mapping.setdefault(guild_id, _get_empty_mapping())[command.command_type][command.name] = command
        else:
            mapping.setdefault(None, _get_empty_mapping())[command.command_type][command.name] = command
    return mapping


def _process_localizations(
    client: Client[AppT],
    commands: dict[xuanqiao.Snowflake | None, dict[xuanqiao.CommandType, dict[str, CommandBase[t.Any, t.Any]]]],
) -> None:
    """Call localization providers for all commands."""
    if not client._provided_locales:
        return
    logger.info("Processing localizations...")
    for a in commands.values():
        for b in a.values():
            for command in b.values():
                command._request_command_locale()


def _extract_error(exc: Exception, builders: t.Sequence[xuanqiao.api.CommandBuilder]) -> str:
    """Try to figure out which commands made the bot explod and include it in the error message.

    Parameters
    ----------
    exc : Exception
        The exception to extract the error from.
    builders : t.Sequence[xuanqiao.api.CommandBuilder]
        The builders that were used to register commands, that may have caused the error.

    Returns
    -------
    str
        The error message to display.
    """
    if isinstance(exc, xuanqiao.BadRequestError) and exc.errors:
        errors: list[str] = []
        for raw_key in exc.errors:
            try:
                index = int(raw_key)
            except ValueError:
                continue
            command = builders[index] if index < len(builders) else None
            if command is None:
                continue
            errors.append(
                f"Command '{command.name}' failed to register:\n{json.dumps(exc.errors[str(index)], indent=2)}\n"
            )
        if errors:
            return "\n".join(errors)
    return str(exc)


async def _perform_command_sync(
    client: Client[AppT],
    commands: CommandMapping,
    guild: xuanqiao.SnowflakeishOr[xuanqiao.PartialGuild] | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
) -> None:
    """Add, edit, and delete commands in the given guild to match the client's slash commands.

    Parameters
    ----------
    client : Client[AppT]
        The client to sync commands for.
    guild : xuanqiao.SnowflakeishOr[xuanqiao.PartialGuild]
        The guild to sync commands for.
    commands : CommandMapping
        The commands to sync.
    """
    assert client.application is not None
    guild_id = xuanqiao.Snowflake(guild) if guild else xuanqiao.UNDEFINED
    if guild:
        logger.info(f"Syncing commands for guild: {guild_id}")
    unchanged, edited, created, deleted = (0, 0, 0, 0)
    upstream = await client.app.rest.fetch_application_commands(client.application, guild)
    built: dict[xuanqiao.CommandType, set[str]] = defaultdict(set)
    builders: list[xuanqiao.api.CommandBuilder] = []
    for existing in upstream:
        if existing.type not in commands:
            continue
        if existing.name not in commands[existing.type]:
            logger.debug(f"Command '{existing.name}' not found locally, will delete.")
            deleted += 1
        elif (local := commands[existing.type].get(existing.name)) and (not _compare_commands(local, existing)):
            builders.append(local._build(existing.id))
            logger.debug(f"Command '{local.name}' is out of date upstream, will edit.")
            edited += 1
        else:
            builders.append(_rebuild_xuanqiao_command(existing))
            unchanged += 1
        built[existing.type].add(existing.name)
    for mapping in commands.values():
        for to_register in mapping.values():
            if to_register.name in built[to_register.command_type]:
                continue
            builders.append(to_register._build())
            logger.debug(f"Command '{to_register.name}' not found upstream, will create.")
            created += 1
    if edited or created or deleted:
        try:
            upstream = await client.app.rest.set_application_commands(client.application, builders, guild)
            logger.info(
                f"Guild: '{guild_id}'"
                if guild
                else f"Global - Published {created} new commands, edited {edited} commands, deleted {deleted} commands, and left {unchanged} commands unchanged."
            )
        except Exception as e:
            if guild_id:
                raise GuildCommandPublishFailedError(
                    guild_id, f"Failed to register commands in guild {guild_id}.\n{_extract_error(e, builders)}"
                ) from e
            msg = f"Failed to register global commands.\n{_extract_error(e, builders)}"
            raise GlobalCommandPublishFailedError(msg) from e
    else:
        logger.info(
            f"Commands are already up to date in guild '{guild}'"
            if guild
            else "Global commands are already up to date."
        )
    for existing in upstream:
        with suppress(KeyError):
            commands[existing.type][existing.name]._register_instance(existing, guild_id)


async def _sync_commands(client: Client[AppT], *, force_guild: xuanqiao.Snowflakeish | None = None) -> None:
    """Add, edit, and delete commands to match the client's slash commands.

    Parameters
    ----------
    client : Client[AppT]
        The client to sync commands for.
    force_guild : xuanqiao.Snowflakeish | None
        If provided, every command is registered in this guild instead of globally.
        This is useful for development, where guild commands update instantly.

    Raises
    ------
    RuntimeError
        The client's application is not set.
    """
    if client.application is None:
        msg = "Application is not set, cannot sync commands"
        raise RuntimeError(msg)
    commands = _get_all_commands(client)
    _process_localizations(client, commands)
    if force_guild is not None:
        guild_id = xuanqiao.Snowflake(force_guild)
        forced = _get_empty_mapping()
        for mapping in commands.values():
            for command_type, local_commands in mapping.items():
                forced[command_type].update(local_commands)
        commands = {guild_id: forced}
        global_commands = _get_empty_mapping()
    else:
        global_commands = commands.pop(None, _get_empty_mapping())
    if commands:
        logger.info("Syncing guild commands...")
        for guild_key, command in commands.items():
            assert guild_key is not None
            await _perform_command_sync(client, command, guild_key)
    if force_guild is None:
        logger.info("Syncing global commands...")
        await _perform_command_sync(client, global_commands)
    logger.info("Command syncing complete!")
