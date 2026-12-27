# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

import enum as __enum
from typing import Literal as __Literal
from typing import TypeVar as __TypeVar

import typing_extensions

class UndefinedType(__enum.Enum):
    UNDEFINED = __enum.auto()
    def __bool__(self) -> __Literal[False]: ...

UNDEFINED: __Literal[UndefinedType.UNDEFINED] = ...

__T_co = __TypeVar("__T_co", covariant=True)

UndefinedOr: typing_extensions.TypeAlias = __T_co | UndefinedType
UndefinedNoneOr: typing_extensions.TypeAlias = UndefinedOr[__T_co] | None

def all_undefined(*items: object) -> bool: ...
def any_undefined(*items: object) -> bool: ...
def count(*items: object) -> int: ...
