# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Errors raised by the dependency injection framework."""

from __future__ import annotations

__all__: list[str] = ["DIError", "MissingDependencyError", "SyncOnlyError"]
import typing


class DIError(Exception):
    """Base class for the custom errors raised by DI."""


class SyncOnlyError(DIError):
    """Error raised when trying to execute async DI in a sync context."""


class MissingDependencyError(DIError):
    """Error raised when a dependency couldn't be found."""

    message: str
    "The error's message."
    dependency_type: typing.Any
    "Type of the missing dependency."

    def __init__(self, message: str, dependency_type: typing.Any, /) -> None:
        """Initialise a missing dependency error.

        Parameters
        ----------
        message
            The error message.
        """
        self.dependency_type = dependency_type
        self.message = message
