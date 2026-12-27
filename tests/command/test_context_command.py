# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

import xuanqiao
from xuanqiao import command as cmd

bot = xuanqiao.GatewayBot("MzA4MjkzNjAzNTMxMjkyNjcy.DN9r_A.amogus", banner=None)
client = cmd.GatewayClient(bot)


@client.include
@cmd.user_command(name="Say Hi")
async def ping_user(ctx: cmd.GatewayContext, user: xuanqiao.User) -> None:
    await ctx.respond(f"Hi {user}!")


@client.include()
@cmd.message_command(name="Say Hi")
async def ping_message(ctx: cmd.GatewayContext, message: xuanqiao.Message) -> None:
    await ctx.respond(f"Hi {message.author}!")


def test_user_command():
    assert len(client._user_commands) == 1
    command = client._user_commands["Say Hi"]
    assert command.name == "Say Hi"
    assert command.command_type is xuanqiao.CommandType.USER
    assert command.qualified_name == ("Say Hi",)
    assert command.default_permissions is xuanqiao.UNDEFINED
    assert command.is_nsfw is False
    assert command.name_localizations == {}


def test_message_command():
    assert len(client._message_commands) == 1
    command = client._message_commands["Say Hi"]
    assert command.name == "Say Hi"
    assert command.command_type is xuanqiao.CommandType.MESSAGE
    assert command.qualified_name == ("Say Hi",)
    assert command.default_permissions is xuanqiao.UNDEFINED
    assert command.is_nsfw is False
    assert command.name_localizations == {}
