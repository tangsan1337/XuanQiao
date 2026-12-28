# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
"""Type-based dependency injection for commands and helper functions.

Run with ``python examples/dependency_injection.py`` after setting ``BOT_TOKEN``.
Use ``/note-add`` and ``/note-list``.
"""

from __future__ import annotations

import logging
import os

import xuanqiao as xq
from xuanqiao import command

_LOGGER = logging.getLogger("xuanqiao.example.dependency_injection")

bot = xq.GatewayBot(token=os.environ["BOT_TOKEN"], intents=xq.Intents.GUILDS)
client = command.GatewayClient(bot)


class NoteStore:
    """In-memory store injected into commands and helper functions."""

    def __init__(self) -> None:
        self._notes: dict[xq.Snowflake, list[str]] = {}

    def add(self, user_id: xq.Snowflake, note: str) -> int:
        """Append a note and return the user's total note count."""
        notes = self._notes.setdefault(user_id, [])
        notes.append(note)
        return len(notes)

    def list_for(self, user_id: xq.Snowflake) -> list[str]:
        """Return a copy of the user's notes."""
        return list(self._notes.get(user_id, []))


class RequestScope:
    """Per-invocation dependency provided by an injection hook."""

    def __init__(self, *, guild_id: xq.Snowflake | None, channel_id: xq.Snowflake) -> None:
        self.guild_id = guild_id
        self.channel_id = channel_id

    @property
    def label(self) -> str:
        """Human-readable scope label for responses and note prefixes."""
        if self.guild_id is not None:
            return f"guild {self.guild_id}"
        return f"DM channel {self.channel_id}"


note_store = NoteStore()
client.set_type_dependency(NoteStore, note_store)


@client.add_injection_hook
async def provide_request_scope(ctx: command.GatewayContext, inj_ctx: command.InjectorOverridingContext) -> None:
    """Create a fresh dependency for each command invocation."""
    inj_ctx.set_type_dependency(RequestScope, RequestScope(guild_id=ctx.guild_id, channel_id=ctx.channel_id))


@client.inject_dependencies
async def save_note(
    user_id: xq.Snowflake,
    text: str,
    store: NoteStore = command.inject(),  # noqa: B008
) -> int:
    """Inject dependencies into an ordinary helper as well as commands."""
    return store.add(user_id, text)


@client.include
@command.slash_command("note-add", "Add a note to your personal list.")
async def note_add(
    ctx: command.GatewayContext,
    text: command.Option[str, command.StrParams("Note text", max_length=200)],
    scope: RequestScope = command.inject(),  # noqa: B008
) -> None:
    """Store a note using global and per-invocation dependencies."""
    count = await save_note(ctx.author.id, f"[{scope.label}] {text}")
    await ctx.respond(f"Saved note **#{count}** for {scope.label}.")


@client.include
@command.slash_command("note-list", "List your saved notes.")
async def note_list(
    ctx: command.GatewayContext,
    store: NoteStore = command.inject(),  # noqa: B008
) -> None:
    """Read the injected note store."""
    notes = store.list_for(ctx.author.id)
    if not notes:
        await ctx.respond("You have no notes yet.", flags=xq.MessageFlag.EPHEMERAL)
        return
    body = "\n".join(f"- {note}" for note in notes)
    await ctx.respond(f"Your notes:\n{body}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    _LOGGER.info("Starting dependency injection example")
    bot.run()
