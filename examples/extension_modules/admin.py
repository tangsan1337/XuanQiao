# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
"""Administrative commands packaged as a reloadable extension."""

from __future__ import annotations

import logging

import xuanqiao as xq
from xuanqiao import command

_LOGGER = logging.getLogger("xuanqiao.example.extensions.admin")
plugin = command.GatewayPlugin("admin", default_permissions=xq.Permissions.MANAGE_GUILD)


@plugin.include
@command.with_hook(command.guild_only)
@command.slash_command("admin-ping", "Check that the admin extension is loaded.")
async def admin_ping(ctx: command.GatewayContext) -> None:
    """Respond to prove the extension command is active."""
    await ctx.respond("Admin extension is loaded and responding.")


@command.loader
def load(client: command.GatewayClient) -> None:
    """Register the admin plugin when the extension is loaded."""
    _LOGGER.info("Loading admin extension")
    client.add_plugin(plugin)


@command.unloader
def unload(client: command.GatewayClient) -> None:
    """Clean up resources that registration tracking cannot remove."""
    # Plugins, commands and listeners registered above are cleaned up automatically.
    _LOGGER.info("Unloading admin extension from %s", type(client).__name__)
