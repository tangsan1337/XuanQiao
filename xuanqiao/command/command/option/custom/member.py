# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: command.option.custom.member."""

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
__all__ = ("MemberOption", "MemberParams")


@t.final
class MemberParams(OptionParams[xuanqiao.InteractionMember]):
    """The parameters for a member option.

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
class MemberOption(ConverterOption[xuanqiao.InteractionMember, ClientT, MemberParams, xuanqiao.User]):
    """A slash command option that represents a member.

    ??? hint
        To add an option of this type to your command, add an argument to your command function with the following type hint:
        ```py
        opt_name: command.Option[xuanqiao.Member, MemberParams(...)]
        ```
    """

    @property
    def option_type(self) -> OptionType:
        return OptionType.MEMBER

    def _convert_value(self, value: xuanqiao.User) -> xuanqiao.InteractionMember:
        if isinstance(value, xuanqiao.InteractionMember):
            return value
        raise OptionConverterFailureError(
            self, value, f"Option '{self.name}' expected an InteractionMember, got {value!r}."
        )

    @classmethod
    def _from_params(
        cls, *, name: str, arg_name: str, is_required: bool, params: MemberParams, **kwargs: t.Any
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
