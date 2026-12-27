# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

import xuanqiao
from xuanqiao import command as cmd

plugin = cmd.GatewayPlugin("test_plugin")


@plugin.include
@cmd.slash_command("foo", "Test description")
async def foo_command(
    ctx: cmd.GatewayContext,
    a: cmd.Option[float | None, cmd.FloatParams(description="foo", max=50.0)],
    b: cmd.Option[xuanqiao.GuildChannel | None, cmd.ChannelParams(description="bar")],
) -> None:
    pass


@plugin.include
@cmd.slash_command("bar", "Test description")
async def bar_command(
    ctx: cmd.GatewayContext,
    a: cmd.Option[xuanqiao.Role | xuanqiao.User, cmd.MentionableParams(description="foo")],
    b: cmd.Option[xuanqiao.Attachment | None, cmd.AttachmentParams(description="bar")],
) -> None:
    pass


@plugin.include
@cmd.slash_command("baz", "Test description")
async def baz_command(
    ctx: cmd.GatewayContext,
    a: cmd.Option[int, cmd.IntParams(description="foo", min=10)],
    b: cmd.Option[str, cmd.StrParams(description="bar", min_length=100)],
) -> None:
    pass


group = plugin.include_slash_group(
    "my_group", "My group description", default_permissions=xuanqiao.Permissions.ADMINISTRATOR
)


@group.include
@cmd.slash_subcommand("test_subcommand", "My subcommand description")
async def my_subcommand(
    ctx: cmd.GatewayContext,
    a: cmd.Option[int, cmd.IntParams(description="foo", min=10)],
    b: cmd.Option[str, cmd.StrParams(description="bar", min_length=100)],
) -> None:
    pass


@cmd.loader
def loader(client: cmd.GatewayClient) -> None:
    client.add_plugin(plugin)


@cmd.unloader
def unloader(client: cmd.GatewayClient) -> None:
    client.remove_plugin(plugin)
