# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Small runtime compatibility shim for :mod:`typing_extensions`."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("override",)

import sys
import typing

_P = typing.ParamSpec("_P")
_R = typing.TypeVar("_R")

if sys.version_info >= (3, 12):
    override = typing.override
else:

    def override(func: typing.Callable[_P, _R], /) -> typing.Callable[_P, _R]:
        """Mark a method as overriding a base-class method for type checkers."""
        return func
