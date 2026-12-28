# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
"""Reusable command plugins with hooks, groups, listeners and error handlers.

Plugins group related commands and plugin-level settings so they can be included
in one place. Run with ``python examples/plugins.py`` after setting ``BOT_TOKEN``.
Use ``/greet`` and ``/greeter stats``.
"""

from __future__ import annotations

import logging
import os

import xuanqiao as xq
from xuanqiao import command

_LOGGER = logging.getLogger("xuanqiao.example.plugins")

bot = xq.GatewayBot(token=os.environ["BOT_TOKEN"], intents=xq.Intents.GUILDS)
client = command.GatewayClient(bot)

plugin = command.GatewayPlugin("greeter", autodefer=command.AutodeferMode.EPHEMERAL)


class _GreeterStats:
    """Mutable state owned by the example plugin."""

    def __init__(self) -> None:
        self.greetings = 0


_stats = _GreeterStats()


def log_invocation(ctx: command.GatewayContext) -> None:
    """Run before every command owned by the plugin."""
    _LOGGER.info("Greeter plugin is running /%s", ctx.command.name)


plugin.add_hook(log_invocation)


@plugin.include
@command.slash_command("greet", "Greet a member through the greeter plugin.")
async def greet(
    ctx: command.GatewayContext, user: command.Option[xq.User, command.UserParams("Member to greet")]
) -> None:
    """Send a public greeting."""
    _stats.greetings += 1
    await ctx.respond(f"Hello, {user.mention}! Greeting #{_stats.greetings}.")


stats = plugin.include_slash_group("greeter", "Statistics for the greeter plugin.")


@stats.include
@command.slash_subcommand("stats", "Show how many times the plugin greeted someone.")
async def stats_show(ctx: command.GatewayContext) -> None:
    """Report the in-memory greeting counter."""
    await ctx.respond(f"The greeter plugin has greeted **{_stats.greetings}** times.")


@plugin.listen()
async def on_message(event: xq.MessageCreateEvent) -> None:
    """Listen to message events through the plugin."""
    _LOGGER.debug("Observed message %s in channel %s", event.message.id, event.message.channel_id)


@plugin.set_error_handler
async def on_plugin_error(ctx: command.GatewayContext, exc: Exception) -> None:
    """Handle failures for every command in this plugin."""
    _LOGGER.error("Greeter plugin command failed", exc_info=exc)
    if ctx.is_valid and not ctx.issued_response:
        await ctx.respond("The greeter plugin failed unexpectedly.", flags=xq.MessageFlag.EPHEMERAL)
        return
    raise exc


client.add_plugin(plugin)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    bot.run()
