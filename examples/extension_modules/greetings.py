# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
"""Gateway event listener loaded as a reloadable extension."""

from __future__ import annotations

import logging

import xuanqiao as xq
from xuanqiao import command

_LOGGER = logging.getLogger("xuanqiao.example.extensions.greetings")


async def on_member_create(event: xq.MemberCreateEvent) -> None:
    """Log new guild members without owning any commands."""
    _LOGGER.info("%s joined guild %s", event.member, event.member.guild_id)


@command.loader
def load(client: command.GatewayClient) -> None:
    """Subscribe to gateway events while the extension is loaded."""
    _LOGGER.info("Loading greetings extension")
    client.subscribe(xq.MemberCreateEvent, on_member_create)
