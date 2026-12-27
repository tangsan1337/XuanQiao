# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Sentinel and typing helpers for values that may be omitted."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "UNDEFINED",
    "UndefinedNoneOr",
    "UndefinedOr",
    "UndefinedType",
    "all_undefined",
    "any_undefined",
    "count",
)

import typing

from xuanqiao.internal import typing_extensions

if typing.TYPE_CHECKING:
    from collections.abc import MutableMapping
    from typing import Self


class UndefinedType:
    """Type of the process-wide :data:`UNDEFINED` sentinel."""

    __slots__: typing.Sequence[str] = ()
    _created: typing.ClassVar[bool] = False

    def __new__(cls) -> Self:
        if cls._created:
            msg = "UndefinedType is a singleton and cannot be instantiated directly"
            raise TypeError(msg)

        cls._created = True
        return super().__new__(cls)

    def __bool__(self) -> typing.Literal[False]:
        return False

    def __copy__(self) -> Self:
        return self

    def __deepcopy__(self, memo: MutableMapping[int, object]) -> Self:
        memo[id(self)] = self
        return self

    def __getstate__(self) -> bool:
        return False

    def __repr__(self) -> str:
        return "UNDEFINED"

    def __reduce__(self) -> str:
        return "UNDEFINED"

    @typing_extensions.override
    def __str__(self) -> str:
        return "UNDEFINED"


UNDEFINED = UndefinedType()
"""Singleton marker distinguishing an omitted argument from an explicit ``None``."""

_T_co = typing.TypeVar("_T_co", covariant=True)

UndefinedOr: typing.TypeAlias = _T_co | UndefinedType
"""Annotation for a value that may be :data:`UNDEFINED` or a concrete value."""

UndefinedNoneOr: typing.TypeAlias = UndefinedOr[_T_co] | None
"""Annotation for a value that may be :data:`UNDEFINED`, ``None`` or a concrete value."""


def all_undefined(*items: object) -> bool:
    """Return whether every item is :data:`UNDEFINED`."""
    return all(item is UNDEFINED for item in items)


def any_undefined(*items: object) -> bool:
    """Return whether at least one item is :data:`UNDEFINED`."""
    return any(item is UNDEFINED for item in items)


def count(*items: object) -> int:
    """Return how many items are :data:`UNDEFINED`."""
    return sum(item is UNDEFINED for item in items)
