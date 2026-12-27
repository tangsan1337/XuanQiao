# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
"""Slash commands with options, choices, autocomplete and groups.

Command syncs registered commands on startup, so no manual REST calls are needed.
Run with ``python examples/commands.py`` after setting ``BOT_TOKEN``.
"""

from __future__ import annotations

import os
import random

import xuanqiao as xq
from xuanqiao import command

bot = xq.GatewayBot(token=os.environ["BOT_TOKEN"], intents=xq.Intents.GUILDS)
client = command.GatewayClient(bot)

_FRUITS = ("apple", "banana", "cherry", "dragonfruit", "elderberry")


async def fruit_autocomplete(data: command.AutocompleteData[command.GatewayClient, str]) -> list[str]:
    """Return fruits that start with what the user has typed so far."""
    typed = (data.focused_value or "").casefold()
    return [fruit for fruit in _FRUITS if fruit.startswith(typed)]


@client.include
@command.slash_command("echo", "Repeat text back to you.")
async def echo(
    ctx: command.GatewayContext,
    text: command.Option[str, command.StrParams("Text to repeat", max_length=500)],
    times: command.Option[int, command.IntParams("How many times", min=1, max=5)] = 1,
) -> None:
    """Echo the text a number of times."""
    await ctx.respond(text * times)


@client.include
@command.slash_command("roll", "Roll a die.")
async def roll(
    ctx: command.GatewayContext,
    sides: command.Option[int, command.IntParams("Number of sides", choices=[4, 6, 8, 20, 100])] = 6,
) -> None:
    """Roll a die with the chosen number of sides."""
    await ctx.respond(f"🎲 You rolled **{random.randint(1, sides)}** (d{sides}).")  # noqa: S311


@client.include
@command.slash_command("fruit", "Pick a fruit.")
async def fruit(
    ctx: command.GatewayContext,
    value: command.Option[str, command.StrParams("Fruit", autocomplete_with=fruit_autocomplete)],
) -> None:
    """Use autocomplete to pick a fruit."""
    await ctx.respond(f"You picked **{value}**.")


config = client.include_slash_group("config", "Read and write settings.")


@config.include
@command.slash_subcommand("show", "Show a setting.")
async def config_show(
    ctx: command.GatewayContext,
    key: command.Option[str, command.StrParams("Setting name", choices=["theme", "language"])],
) -> None:
    """Show one setting."""
    await ctx.respond(f"`{key}` is not configured yet.")


@config.include
@command.slash_subcommand("set", "Change a setting.")
async def config_set(
    ctx: command.GatewayContext,
    key: command.Option[str, command.StrParams("Setting name", choices=["theme", "language"])],
    value: command.Option[str, command.StrParams("New value", max_length=100)],
) -> None:
    """Store one setting."""
    await ctx.respond(f"Set `{key}` to `{value}`.")


bot.run()
