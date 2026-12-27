# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: command.option.custom.color."""

from __future__ import annotations

import typing as t

import attr

import xuanqiao
from xuanqiao.command.abc.option import ConverterOption
from xuanqiao.command.abc.option import OptionParams
from xuanqiao.command.abc.option import OptionType
from xuanqiao.command.errors import OptionConverterFailureError
from xuanqiao.command.internal.types import ClientT

if t.TYPE_CHECKING:
    import typing_extensions as te
__all__ = ("ColorOption", "ColorParams", "ColourOption", "ColourParams")


@t.final
class ColorParams(OptionParams[xuanqiao.Color]):
    """The parameters for a color option.

    Parameters
    ----------
    description : str
        The description of the option
    name : str
        The name of the option. If not provided, the name of the parameter will be used.
    name_localizations : Mapping[xuanqiao.Locale, str] | None
        The name of the option in different locales
    description_localizations : Mapping[xuanqiao.Locale, str] | None
        The description of the option in different locales
    """

    __slots__ = ()


@attr.define(slots=True, kw_only=True)
class ColorOption(ConverterOption[xuanqiao.Color, ClientT, ColorParams, str]):
    """A slash command option that represents a color.

    ??? hint
        To add an option of this type to your command, add an argument to your command function with the following type hint:
        ```py
        opt_name: command.Option[xuanqiao.Color, ColorParams(...)]
        ```
    """

    @property
    def option_type(self) -> OptionType:
        return OptionType.COLOR

    def _convert_value(self, value: str) -> xuanqiao.Color:
        try:
            return xuanqiao.Color.of(value)
        except ValueError as exc:
            raise OptionConverterFailureError(
                self, value, f"Option '{self.name}' expected a valid color, got {value!r}."
            ) from exc

    @classmethod
    def _from_params(
        cls, *, name: str, arg_name: str, is_required: bool, params: ColorParams, **kwargs: t.Any
    ) -> te.Self:
        return cls(
            name=name,
            arg_name=arg_name,
            description=params.description,
            is_required=is_required,
            name_localizations=params.name_localizations,
            description_localizations=params.description_localizations,
            **kwargs,
        )


ColourParams = ColorParams
"An alias for `ColorParams`."
ColourOption = ColorOption
"An alias for `ColorOption`."
