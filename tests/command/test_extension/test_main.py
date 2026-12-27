# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

import xuanqiao
from xuanqiao import command as cmd

bot = xuanqiao.GatewayBot("MzA4MjkzNjAzNTMxMjkyNjcy.DN9r_A.amogus", banner=None)
client = cmd.GatewayClient(bot)


def test_ext_load() -> None:
    client.load_extension("extension")
    assert len(client.plugins) == 1
    assert client.plugins["test_plugin"].name == "test_plugin"
    assert len(client._slash_commands) == 4
    assert {"foo", "bar", "baz", "my_group"} == set(client._slash_commands.keys())
