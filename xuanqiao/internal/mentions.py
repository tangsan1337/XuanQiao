# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Helpers for constructing Discord allowed-mentions payloads."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("generate_allowed_mentions",)

import collections.abc
import typing

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import data_binding
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import undefined
    from xuanqiao._typing_facade import users


def generate_allowed_mentions(
    mentions_everyone: undefined.UndefinedOr[bool],
    mentions_reply: undefined.UndefinedOr[bool],
    user_mentions: undefined.UndefinedOr[snowflakes.SnowflakeishSequence[users.PartialUser] | bool],
    role_mentions: undefined.UndefinedOr[snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool],
) -> data_binding.JSONObject:
    """Build the ``allowed_mentions`` object for message payloads."""
    parsed: list[str] = []
    allowed: dict[str, list[str] | bool] = {"parse": parsed}

    if mentions_everyone is True:
        parsed.append("everyone")

    if mentions_reply is True:
        allowed["replied_user"] = True

    if user_mentions is True:
        parsed.append("users")
    elif isinstance(user_mentions, collections.abc.Collection):
        allowed["users"] = list({str(int(user)) for user in user_mentions})

    if role_mentions is True:
        parsed.append("roles")
    elif isinstance(role_mentions, collections.abc.Collection):
        allowed["roles"] = list({str(int(role)) for role in role_mentions})

    return allowed
