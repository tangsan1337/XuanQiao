# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import inspect
import asyncio
import sys
import warnings
import pytest

with warnings.catch_warnings():
    warnings.simplefilter("ignore", DeprecationWarning)

    class TestingPolicy(asyncio.DefaultEventLoopPolicy):
        def set_event_loop(self, loop: asyncio.AbstractEventLoop | None) -> None:
            if self._local._loop:
                self._local._loop.close()
            super().set_event_loop(loop)

    asyncio.set_event_loop_policy(TestingPolicy())
    sys.set_coroutine_origin_tracking_depth(100)
_pytest_parametrize = pytest.mark.parametrize


def parametrize(*args, **kwargs):
    kwargs.setdefault("ids", repr)
    return _pytest_parametrize(*args, **kwargs)


pytest.mark.parametrize = parametrize
_warn = warnings.warn


def warn(*args, **kwargs):
    frame = inspect.currentframe().f_back
    if frame.f_globals.get("__name__") == "xuanqiao.internal.deprecation" and frame.f_code.co_name == "warn_deprecated":
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            _warn(*args, **kwargs)
    else:
        _warn(*args, **kwargs)


warnings.warn = warn
