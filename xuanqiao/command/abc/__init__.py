# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: abc.__init__."""

from __future__ import annotations

from xuanqiao.di.abc import Client as Injector

from .client import Client
from .command import CallableCommandBase
from .command import CallableCommandProto
from .command import CommandBase
from .command import CommandProto
from .concurrency_limiting import ConcurrencyLimiterProto
from .concurrency_limiting import HasConcurrencyLimiter
from .concurrency_limiting import with_concurrency_limit
from .error_handler import HasErrorHandler
from .hookable import Hookable
from .hookable import HookResult
from .hookable import with_hook
from .hookable import with_post_hook
from .limiter import LimiterProto
from .option import CommandOptionBase
from .option import ConverterOption
from .option import Option
from .option import OptionBase
from .option import OptionParams
from .option import OptionType
from .option import OptionWithChoices
from .option import OptionWithChoicesParams
from .plugin import PluginBase

__all__ = (
    "CallableCommandBase",
    "CallableCommandProto",
    "Client",
    "CommandBase",
    "CommandOptionBase",
    "CommandProto",
    "ConcurrencyLimiterProto",
    "ConverterOption",
    "HasConcurrencyLimiter",
    "HasErrorHandler",
    "HookResult",
    "Hookable",
    "Injector",
    "LimiterProto",
    "Option",
    "OptionBase",
    "OptionParams",
    "OptionType",
    "OptionWithChoices",
    "OptionWithChoicesParams",
    "PluginBase",
    "with_concurrency_limit",
    "with_hook",
    "with_post_hook",
)
