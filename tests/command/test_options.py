# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

import typing as t
import xuanqiao
import typing_extensions as te
from xuanqiao.command.abc.option import OptionType
from xuanqiao.command.context import Context
from xuanqiao.command.internal.options import OPTIONTYPE_TO_TYPE


def _get_literals(func: t.Callable[..., t.Any]) -> list[t.Any]:
    """Get all literals found in a function's overload's signatures."""
    literals: list[t.Any] = []
    for overload in te.get_overloads(func):
        hints = t.get_type_hints(overload)
        for hint in hints.values():
            if t.get_origin(hint) is t.Literal:
                args = t.get_args(hint)
                literals.extend(args)
    return literals


def test_optiontype_has_all_xuanqiao_option_types() -> None:
    for option_type in xuanqiao.OptionType:
        try:
            OptionType(int(option_type))
        except Exception as e:
            raise AssertionError(f"Missing {option_type!r} in cmd.OptionType enum.") from e


def test_context_get_option_has_all_option_overloads() -> None:
    literals = _get_literals(Context.get_option)
    for option_type in OptionType:
        if option_type is OptionType.SUB_COMMAND or option_type is OptionType.SUB_COMMAND_GROUP:
            continue
        assert option_type in literals, f"Missing {option_type!r} in Context.get_option overloads."


def test_options_mapping_contains_all_options() -> None:
    for option_type in OptionType:
        if option_type is OptionType.SUB_COMMAND or option_type is OptionType.SUB_COMMAND_GROUP:
            continue
        assert option_type in OPTIONTYPE_TO_TYPE, f"Missing {option_type!r} in OPTIONTYPE_TO_TYPE mapping."
