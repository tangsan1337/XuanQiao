# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Dependency injection framework for XuanQiao."""

from __future__ import annotations

__all__: list[str] = [
    "AsyncOnlyError",
    "AsyncSelfInjecting",
    "BasicContext",
    "CachingContext",
    "Client",
    "Context",
    "DIError",
    "Injected",
    "InjectedDescriptor",
    "MissingDependencyError",
    "OverridingContext",
    "SelfInjecting",
    "SyncOnlyError",
    "abc",
    "inject",
    "local",
]
from . import abc
from . import local
from ._client import Client
from ._client import inject
from ._context import BasicContext  # pyright: ignore[reportDeprecated]
from ._context import CachingContext
from ._context import Context
from ._context import OverridingContext
from ._errors import DIError
from ._errors import MissingDependencyError
from ._errors import SyncOnlyError
from ._self_injecting import AsyncSelfInjecting  # pyright: ignore[reportDeprecated]
from ._self_injecting import SelfInjecting  # pyright: ignore[reportDeprecated]
from ._types import Injected
from ._types import InjectedDescriptor

AsyncOnlyError = SyncOnlyError
