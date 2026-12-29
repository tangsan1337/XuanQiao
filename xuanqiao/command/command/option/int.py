# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: command.option.int."""

from __future__ import annotations

import typing as t

import attr

from xuanqiao.command.abc.option import OptionType
from xuanqiao.command.abc.option import OptionWithChoices
from xuanqiao.command.abc.option import OptionWithChoicesParams
from xuanqiao.command.internal.types import ClientT

if t.TYPE_CHECKING:
    import typing_extensions as te

    import xuanqiao
    from xuanqiao._typing_facade import AutocompleteCallbackT
__all__ = ("IntOption", "IntParams")


@t.final
class IntParams(OptionWithChoicesParams[int, ClientT]):
    """The parameters for an int option.

    !!! warning
        You cannot provide both `choices` and `autocomplete_with` at the same time.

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
    min : int | None
        The minimum value of the option
    max : int | None
        The maximum value of the option
    choices : t.Sequence[int | xuanqiao.CommandChoice] | t.Mapping[str, int] | None
        The choices for the option. If provided, these will be the only valid values for the option.
    autocomplete_with : AutocompleteCallbackT[ClientT, int] | None
        The callback that is invoked when the user autocompletes the option
    """

    __slots__: t.Sequence[str] = ("_max", "_min")

    def __init__(
        self,
        description: str = "No description provided.",
        *,
        name: str | None = None,
        name_localizations: t.Mapping[xuanqiao.Locale, str] | None = None,
        description_localizations: t.Mapping[xuanqiao.Locale, str] | None = None,
        min: int | None = None,
        max: int | None = None,
        choices: t.Sequence[int | xuanqiao.CommandChoice] | t.Mapping[str, int] | None = None,
        autocomplete_with: AutocompleteCallbackT[ClientT, int] | None = None,
    ) -> None:
        super().__init__(
            name=name,
            description=description,
            name_localizations=name_localizations,
            description_localizations=description_localizations,
            choices=choices,
            autocomplete_with=autocomplete_with,
        )
        self._min = min
        self._max = max

    @property
    def min(self) -> int | None:
        """The minimum value of the option."""
        return self._min

    @property
    def max(self) -> int | None:
        """The maximum value of the option."""
        return self._max


@attr.define(slots=True, kw_only=True)
class IntOption(OptionWithChoices[int, ClientT, IntParams[ClientT]]):
    """A slash command option that represents an int.

    ??? hint
        To add an option of this type to your command, add an argument to your command function with the following type hint:
        ```py
        opt_name: command.Option[int, IntParams(...)]
        ```
    """

    min: int | None = None
    "The minimum value of the option."
    max: int | None = None
    "The maximum value of the option."

    @property
    def option_type(self) -> OptionType:
        return OptionType.INTEGER

    @classmethod
    def from_params(
        cls, *, name: str, arg_name: str, is_required: bool, params: IntParams[ClientT], **kwargs: t.Any
    ) -> te.Self:
        return cls(
            name=name,
            arg_name=arg_name,
            description=params.description,
            is_required=is_required,
            min=params.min,
            max=params.max,
            choices=params.choices,
            autocomplete_with=params.autocomplete_with,
            name_localizations=params.name_localizations,
            description_localizations=params.description_localizations,
        )

    def to_dict(self) -> dict[str, t.Any]:
        return {**super().to_dict(), "min_value": self.min, "max_value": self.max}
