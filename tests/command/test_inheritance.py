# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

import xuanqiao
from xuanqiao import command as cmd

bot = xuanqiao.GatewayBot("MzA4MjkzNjAzNTMxMjkyNjcy.DN9r_A.amogus", banner=None)
client = cmd.GatewayClient(
    bot,
    autodefer=cmd.AutodeferMode.EPHEMERAL,
    default_permissions=xuanqiao.Permissions.MANAGE_GUILD,
    invocation_contexts=[xuanqiao.ApplicationContextType.GUILD],
    integration_types=[xuanqiao.ApplicationIntegrationType.GUILD_INSTALL],
)
plugin = cmd.GatewayPlugin(
    "foo",
    default_permissions=xuanqiao.Permissions.NONE,
    integration_types=[
        xuanqiao.ApplicationIntegrationType.GUILD_INSTALL,
        xuanqiao.ApplicationIntegrationType.USER_INSTALL,
    ],
    invocation_contexts=[
        xuanqiao.ApplicationContextType.BOT_DM,
        xuanqiao.ApplicationContextType.GUILD,
        xuanqiao.ApplicationContextType.PRIVATE_CHANNEL,
    ],
)


@plugin.include
@cmd.slash_command("foo", invocation_contexts=[xuanqiao.ApplicationContextType.GUILD])
async def foo(ctx: cmd.GatewayContext) -> None:
    await ctx.respond("foo")


@plugin.include
@cmd.user_command("bar")
async def bar(ctx: cmd.GatewayContext, user: cmd.Option[xuanqiao.User, cmd.UserParams()]) -> None:
    await ctx.respond(f"bar {user.mention}")


group = plugin.include_slash_group("group", "group description", autodefer=False)


@group.include
@cmd.slash_subcommand("qux")
async def qux(ctx: cmd.GatewayContext) -> None:
    await ctx.respond("foo")


client.add_plugin(plugin)


@client.include
@cmd.message_command("baz", autodefer=True)
async def baz(ctx: cmd.GatewayContext, message: xuanqiao.Message) -> None:
    await ctx.respond(f"baz {message.author.mention}")


def test_settings_inheritance() -> None:
    assert foo.default_permissions == xuanqiao.Permissions.NONE
    assert list(foo.integration_types) == [
        xuanqiao.ApplicationIntegrationType.GUILD_INSTALL,
        xuanqiao.ApplicationIntegrationType.USER_INSTALL,
    ]
    assert list(foo.invocation_contexts) == [xuanqiao.ApplicationContextType.GUILD]
    assert foo.autodefer is cmd.AutodeferMode.EPHEMERAL
    assert list(bar.integration_types) == [
        xuanqiao.ApplicationIntegrationType.GUILD_INSTALL,
        xuanqiao.ApplicationIntegrationType.USER_INSTALL,
    ]
    assert list(bar.invocation_contexts) == [
        xuanqiao.ApplicationContextType.BOT_DM,
        xuanqiao.ApplicationContextType.GUILD,
        xuanqiao.ApplicationContextType.PRIVATE_CHANNEL,
    ]
    assert bar.default_permissions == xuanqiao.Permissions.NONE
    assert bar.autodefer is cmd.AutodeferMode.EPHEMERAL
    assert baz.default_permissions == xuanqiao.Permissions.MANAGE_GUILD
    assert list(baz.integration_types) == [xuanqiao.ApplicationIntegrationType.GUILD_INSTALL]
    assert list(baz.invocation_contexts) == [xuanqiao.ApplicationContextType.GUILD]
    assert baz.autodefer is cmd.AutodeferMode.ON
    assert qux.autodefer is cmd.AutodeferMode.OFF
