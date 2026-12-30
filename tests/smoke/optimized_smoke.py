# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations

import logging
import sys

import xuanqiao
from xuanqiao import errors
from xuanqiao.command.utils import IntervalLoop
from xuanqiao.internal import data_binding
from xuanqiao.internal import ux


def _fail(message: str) -> None:
    print(f"optimized smoke failed: {message}", file=sys.stderr)
    raise SystemExit(1)


async def _noop() -> None:
    return None


def main() -> None:
    if __debug__:
        _fail("PYTHONOPTIMIZE=1 was not applied (__debug__ is True)")

    loop = IntervalLoop(_noop, seconds=1, run_on_start=False)
    loop.set_interval(seconds=2)
    if loop._get_next_run() != 2:
        _fail("IntervalLoop.set_interval() did not update the interval")

    bot = xuanqiao.RESTBot("optimized-smoke-token", banner=None, logs=None, suppress_optimization_warning=True)
    if bot.is_alive:
        _fail("RESTBot should not be alive before start()")
    if bot.rest is None or bot.entity_factory is None:
        _fail("RESTBot components were not initialized")

    checks = (
        (data_binding.expect_json_object, []),
        (data_binding.expect_json_array, {}),
        (data_binding.expect_bytes, "not bytes"),
        (data_binding.expect_str, 42),
    )
    for check, value in checks:
        try:
            check(value)
        except errors.HTTPError:
            continue
        _fail(f"{check.__name__} accepted {value!r}")

    records: list[logging.LogRecord] = []

    class _Handler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(record)

    ux_logger = logging.getLogger("xuanqiao.ux")
    handler = _Handler()
    ux_logger.addHandler(handler)
    try:
        ux.warn_if_not_optimized(suppress=False)
    finally:
        ux_logger.removeHandler(handler)
    if records:
        _fail("warn_if_not_optimized logged a warning in optimized mode")

    print("optimized smoke ok")


if __name__ == "__main__":
    main()
