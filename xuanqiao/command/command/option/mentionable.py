# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: command.option.mentionable."""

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
__all__ = ("MentionableOption", "MentionableParams")


@t.final
class MentionableParams(OptionParams[xuanqiao.Role | xuanqiao.User]):
    """The parameters for a mentionable option.
    This is an option of type `xuanqiao.Role | xuanqiao.User`.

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

    __slots__: t.Sequence[str] = ()


@attr.define(slots=True, kw_only=True)
class MentionableOption(CommandOptionBase[xuanqiao.Role | xuanqiao.User, ClientT, MentionableParams]):
    """A slash command option that represents a user or role.

    ??? hint
        To add an option of this type to your command, add an argument to your command function with the following type hint:
        ```py
        opt_name: command.Option[xuanqiao.Role | xuanqiao.User, MentionableParams(...)]
        ```
    """

    @property
    def option_type(self) -> OptionType:
        return OptionType.MENTIONABLE

    @classmethod
    def _from_params(
        cls, *, name: str, arg_name: str, is_required: bool, params: MentionableParams, **kwargs: t.Any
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
