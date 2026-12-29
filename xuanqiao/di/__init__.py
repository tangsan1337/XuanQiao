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
from xuanqiao.di import abc
from xuanqiao.di import local

from .client import Client
from .client import inject
from .context import BasicContext  # pyright: ignore[reportDeprecated]
from .context import CachingContext
from .context import Context
from .context import OverridingContext
from .errors import DIError
from .errors import MissingDependencyError
from .errors import SyncOnlyError
from .injected import Injected
from .injected import InjectedDescriptor
from .self_injecting import AsyncSelfInjecting  # pyright: ignore[reportDeprecated]
from .self_injecting import SelfInjecting  # pyright: ignore[reportDeprecated]

AsyncOnlyError = SyncOnlyError
