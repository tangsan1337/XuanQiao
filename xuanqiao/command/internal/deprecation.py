# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: internal.deprecation."""

from __future__ import annotations

from warnings import warn

from xuanqiao.command.internal.version import CURRENT_VERSION
from xuanqiao.command.internal.version import Version

__all__ = ("warn_deprecate",)


def warn_deprecate(*, what: str, when: Version, use_instead: str | None = None) -> None:
    """Warn about a deprecation.

    Parameters
    ----------
    what : str
        The name of the object that is being deprecated.
    when : Version
        The version in which the object will be removed.
    use_instead : str | None
        The object's name that should be used instead
    """
    if when < CURRENT_VERSION:
        msg = f"{what!r} is past its deprecation date and should not be used. {(f'Use {use_instead!r} instead.' if use_instead else '')}"
        raise DeprecationWarning(msg)
    if use_instead:
        warn(
            f"{what!r} is deprecated and will be removed in version {when}. Use {use_instead!r} instead.",
            DeprecationWarning,
            stacklevel=3,
        )
    else:
        warn(f"{what!r} is deprecated and will be removed in version {when}.", DeprecationWarning, stacklevel=3)
