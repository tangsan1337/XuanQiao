# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: command.option.role."""

from __future__ import annotations

import typing as t

import attr

import xuanqiao
from xuanqiao.command.abc.option import CommandOptionBase
from xuanqiao.command.abc.option import OptionParams
from xuanqiao.command.abc.option import OptionType
from xuanqiao.command.internal.types import ClientT

if t.TYPE_CHECKING:
    import typing_extensions as te
__all__ = ("RoleOption", "RoleParams")


@t.final
class RoleParams(OptionParams[xuanqiao.Role]):
    """The parameters for a user option.

    Parameters
    ----------
    description : str
        The description of the option
    name : str
        The name of the option. If not provided, the name of the parameter will be used.
    name_localizations : t.Optional[t.Mapping[str, str]]
        The localizations for the name of the option
    description_localizations : t.Optional[t.Mapping[str, str]]
        The localizations for the description of the option
    """

    __slots__: t.Sequence[str] = ()


@attr.define(slots=True, kw_only=True)
class RoleOption(CommandOptionBase[xuanqiao.Role, ClientT, RoleParams]):
    """A slash command option that represents a role.

    ??? hint
        To add an option of this type to your command, add an argument to your command function with the following type hint:
        ```py
        opt_name: command.Option[xuanqiao.Role, RoleParams(...)]
        ```
    """

    @property
    def option_type(self) -> OptionType:
        return OptionType.ROLE

    @classmethod
    def _from_params(
        cls, *, name: str, arg_name: str, is_required: bool, params: RoleParams, **kwargs: t.Any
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
