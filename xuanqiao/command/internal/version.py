# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: internal.version."""

from __future__ import annotations

import typing as t
from functools import total_ordering

from xuanqiao.command.internal.about import __version__

if t.TYPE_CHECKING:
    import typing_extensions as te
__all__ = ("CURRENT_VERSION", "Version")


@total_ordering
class Version:
    """A version object representing a semantic version."""

    __slots__: t.Sequence[str] = ("major", "minor", "patch")

    def __init__(self, major: int, minor: int, patch: int) -> None:
        self.major = major
        self.minor = minor
        self.patch = patch

    def __str__(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"

    def __lt__(self, other: te.Self) -> bool:
        return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)

    @classmethod
    def from_str(cls, version: str) -> te.Self:
        if version[0].casefold() == "v":
            version = version[1:]
        major, minor, patch = version.split(".", maxsplit=2)
        return cls(int(major), int(minor), int(patch))


CURRENT_VERSION: Version = Version.from_str(__version__)
