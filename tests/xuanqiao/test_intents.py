# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
from xuanqiao import intents


def test_Intent_is_privileged():
    intent = intents.Intents.GUILD_MESSAGES
    intent2 = intents.Intents.GUILD_MEMBERS
    intent3 = intents.Intents.GUILD_PRESENCES
    assert not intent.is_privileged
    assert intent2.is_privileged
    assert intent3.is_privileged
