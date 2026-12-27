# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
"""Checks, cooldowns, dependency injection and error handlers.

Run with ``python examples/hooks.py`` after setting ``BOT_TOKEN``.
"""

from __future__ import annotations

import logging
import os

import xuanqiao as xq
from xuanqiao import command

_LOGGER = logging.getLogger("xuanqiao.example.hooks")

bot = xq.GatewayBot(token=os.environ["BOT_TOKEN"], intents=xq.Intents.GUILDS)
client = command.GatewayClient(bot)


class Counter:
    """A tiny in-memory dependency shared by commands."""

    def __init__(self) -> None:
        self.value = 0


counter = Counter()
client.set_type_dependency(Counter, counter)


def log_command(ctx: command.Context[command.GatewayClient]) -> None:
    """Log every command invocation before it runs."""
    _LOGGER.info("Running /%s for %s", ctx.command.name, ctx.author)


def no_bots(ctx: command.Context[command.GatewayClient]) -> command.HookResult:
    """Abort silently when a bot account invokes the command."""
    if ctx.author.is_bot:
        return command.HookResult(abort=True)
    return command.HookResult()


@client.include
@command.with_hook(command.guild_only)
@command.with_hook(command.global_limiter(10.0, 3))
@command.with_hook(log_command)
@command.with_hook(no_bots)
@command.slash_command("count", "Increment a counter (3 uses per 10 seconds).")
async def count(ctx: command.GatewayContext, state: Counter = command.inject()) -> None:  # noqa: B008
    """Increment an injected counter."""
    state.value += 1
    await ctx.respond(f"Counter: **{state.value}**")


@count.set_error_handler
async def count_error_handler(ctx: command.GatewayContext, exc: Exception) -> None:
    """Turn the cooldown error into a friendly message."""
    if isinstance(exc, command.UnderCooldownError):
        await ctx.respond(f"Slow down! Try again in `{exc.retry_after:.1f}` seconds.", flags=xq.MessageFlag.EPHEMERAL)
        return
    raise exc


bot.run()
