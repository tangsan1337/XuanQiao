# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

import contextlib
import inspect
import typing as t
import xuanqiao
import pytest
from xuanqiao import command as cmd
from xuanqiao.command.internal.sigparse import BASE_CHANNEL_TYPE_MAP, CHANNEL_TYPES_MAPPING, parse_command_signature


async def correct_command(
    ctx: cmd.GatewayContext,
    a: cmd.Option[int, cmd.IntParams("foo", min=10)],
    b: cmd.Option[str, cmd.StrParams("bar", min_length=100)],
    c: cmd.Option[float | None, cmd.FloatParams("baz", max=50.0)],
    d: cmd.Option[xuanqiao.GuildTextChannel | xuanqiao.GuildNewsChannel | None, cmd.ChannelParams("qux")],
    e: cmd.Option[xuanqiao.GuildChannel | None, cmd.ChannelParams("quux")],
    f: cmd.Option[xuanqiao.Role | xuanqiao.User | None, cmd.MentionableParams("quuz")] = None,
    g: cmd.Option[xuanqiao.Attachment | None, cmd.AttachmentParams("among us")] = None,
    h: cmd.Option[bool, cmd.BoolParams("among us")] = False,
    i: cmd.Option[str, cmd.StrParams("foo")] = "among us",
    j: cmd.Option[xuanqiao.Member | None, cmd.MemberParams("among us")] = None,
    k: cmd.Option[xuanqiao.Color, cmd.ColorParams("foo", name="color")] = xuanqiao.Color(0),
) -> None:
    pass


def test_correct_command() -> None:
    options = parse_command_signature(correct_command)
    assert len(options) == 11
    assert isinstance(options["a"], xuanqiao.command.command.IntOption)
    assert options["a"].name == "a"
    assert options["a"].description == "foo"
    assert options["a"].is_required
    assert options["a"].min == 10
    assert options["a"].max is None
    assert isinstance(options["b"], xuanqiao.command.command.StrOption)
    assert options["b"].name == "b"
    assert options["b"].description == "bar"
    assert options["b"].is_required
    assert options["b"].min_length == 100
    assert options["b"].max_length is None
    assert isinstance(options["c"], xuanqiao.command.command.FloatOption)
    assert options["c"].name == "c"
    assert options["c"].description == "baz"
    assert not options["c"].is_required
    assert options["c"].min is None
    assert options["c"].max == 50.0
    assert isinstance(options["d"], xuanqiao.command.command.ChannelOption)
    assert options["d"].name == "d"
    assert options["d"].description == "qux"
    assert not options["d"].is_required
    assert options["d"].channel_types is not None
    assert set(options["d"].channel_types) == {xuanqiao.ChannelType.GUILD_TEXT, xuanqiao.ChannelType.GUILD_NEWS}
    assert isinstance(options["e"], xuanqiao.command.command.ChannelOption)
    assert options["e"].name == "e"
    assert options["e"].description == "quux"
    assert not options["e"].is_required
    assert options["e"].channel_types is not None
    assert set(options["e"].channel_types) == {
        xuanqiao.ChannelType.GUILD_TEXT,
        xuanqiao.ChannelType.GUILD_VOICE,
        xuanqiao.ChannelType.GUILD_CATEGORY,
        xuanqiao.ChannelType.GUILD_NEWS,
        xuanqiao.ChannelType.GUILD_FORUM,
        xuanqiao.ChannelType.GUILD_NEWS_THREAD,
        xuanqiao.ChannelType.GUILD_PUBLIC_THREAD,
        xuanqiao.ChannelType.GUILD_PRIVATE_THREAD,
        xuanqiao.ChannelType.GUILD_STAGE,
        xuanqiao.ChannelType.GUILD_MEDIA,
    }
    assert isinstance(options["f"], xuanqiao.command.command.MentionableOption)
    assert options["f"].name == "f"
    assert options["f"].description == "quuz"
    assert not options["f"].is_required
    assert isinstance(options["g"], xuanqiao.command.command.AttachmentOption)
    assert options["g"].name == "g"
    assert options["g"].description == "among us"
    assert not options["g"].is_required
    assert isinstance(options["h"], xuanqiao.command.command.BoolOption)
    assert options["h"].name == "h"
    assert options["h"].description == "among us"
    assert not options["h"].is_required
    assert isinstance(options["i"], xuanqiao.command.command.StrOption)
    assert options["i"].name == "i"
    assert options["i"].description == "foo"
    assert not options["i"].is_required
    assert isinstance(options["j"], xuanqiao.command.command.MemberOption)
    assert options["j"].name == "j"
    assert options["j"].description == "among us"
    assert not options["j"].is_required
    assert isinstance(options["color"], xuanqiao.command.command.ColorOption)
    assert options["color"].name == "color"
    assert options["color"].arg_name == "k"
    assert options["color"].description == "foo"
    assert not options["color"].is_required


async def wrong_params_type(
    ctx: cmd.GatewayContext,
    a: cmd.Option[int, cmd.IntParams(description="foo", min=10)],
    b: cmd.Option[str, cmd.IntParams(description="bar", max=50)],
) -> None:
    pass


def test_wrong_params_type() -> None:
    with pytest.raises(TypeError):
        parse_command_signature(wrong_params_type)


class WrongType:
    pass


async def wrong_opt_type(ctx: cmd.GatewayContext, a: cmd.Option[WrongType, cmd.IntParams(description="foo")]) -> None:
    pass


def test_wrong_opt_type() -> None:
    with pytest.raises(TypeError):
        parse_command_signature(wrong_opt_type)


class MyType:
    def __init__(self, val: int) -> None:
        self.val = val


async def di_annotation(
    ctx: cmd.GatewayContext,
    a: cmd.Option[int, cmd.IntParams(description="foo", min=10)],
    c: cmd.Option[str, cmd.StrParams(name="b", description="bar", min_length=100)],
    b: MyType = cmd.inject(),
) -> None:
    pass


def test_di_annotation() -> None:
    options = parse_command_signature(di_annotation)
    assert len(options) == 2
    assert isinstance(options["a"], xuanqiao.command.command.IntOption)
    assert options["a"].name == "a"
    assert options["a"].description == "foo"
    assert options["a"].is_required
    assert options["a"].min == 10
    assert options["a"].max is None
    assert isinstance(options["b"], xuanqiao.command.command.StrOption)
    assert options["b"].name == "b"
    assert options["b"].description == "bar"
    assert options["b"].is_required
    assert options["b"].min_length == 100
    assert options["b"].max_length is None


def test_ensure_parse_channel_types_has_every_channel_class() -> None:
    for _, attribute in inspect.getmembers(
        xuanqiao, lambda a: isinstance(a, type) and issubclass(a, xuanqiao.PartialChannel)
    ):
        result = CHANNEL_TYPES_MAPPING.get(attribute)
        assert result is not None, f"Missing channel type for {attribute} in CHANNEL_TYPES_MAPPING"


def test_ensure_base_channels_has_every_channel_type() -> None:
    for channel_type in xuanqiao.ChannelType:
        assert channel_type in BASE_CHANNEL_TYPE_MAP.values()


type_statement_command: t.Callable[t.Concatenate[cmd.GatewayContext, ...], t.Awaitable[None]] | None = None
with contextlib.suppress(SyntaxError):
    exec(
        '\ntype FooOption = cmd.Option[str, cmd.StrParams("foo")]\n\nasync def type_statement_command(\n    ctx: cmd.GatewayContext,\n    a: FooOption = "bar"\n) -> None:\n    pass\n'
    )


def test_type_statement_annotation() -> None:
    if type_statement_command is None:
        pytest.skip("type statement requires Python 3.12 or newer")
    options = parse_command_signature(type_statement_command)
    assert len(options) == 1
    assert isinstance(options["a"], xuanqiao.command.command.StrOption)
    assert options["a"].name == "a"
    assert options["a"].description == "foo"
    assert not options["a"].is_required
