# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Helpers for versioned deprecation warnings."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("check_if_past_removal", "deprecated", "warn_deprecated")

import typing
import warnings

from xuanqiao import _about
from xuanqiao.internal import ux

Func = typing.TypeVar("Func")

if typing.TYPE_CHECKING:
    from typing_extensions import deprecated
else:

    def deprecated(*args: object, **kwargs: object) -> typing.Callable[[Func], Func]:  # noqa: ARG001
        """Typing-only deprecation marker with no runtime effect."""
        return lambda func: func


def check_if_past_removal(what: str, /, *, removal_version: str) -> None:
    """Raise :class:`DeprecationWarning` when the version has reached removal."""
    if ux.XuanQiaoVersion(_about.__version__) >= ux.XuanQiaoVersion(removal_version):
        msg = f"{what} is passed its removal version ({removal_version})"
        raise DeprecationWarning(msg)


def warn_deprecated(
    what: str, /, *, removal_version: str, additional_info: str, stack_level: int = 3, quote: bool = True
) -> None:
    """Emit a deprecation warning or raise if the removal version has passed."""
    if quote:
        what = repr(what)

    check_if_past_removal(what, removal_version=removal_version)

    warnings.warn(
        f"{what} is deprecated and will be removed in `{removal_version}`. {additional_info}",
        category=DeprecationWarning,
        stacklevel=stack_level,
    )
