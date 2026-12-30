# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations

import asyncio
import logging
import typing as t

import pytest

import xuanqiao.command.utils.loops as loops_module
from xuanqiao.command.utils import IntervalLoop
from xuanqiao.command.utils import interval_loop


async def _wait_for(predicate: t.Callable[[], bool], *, timeout: float = 2.0) -> None:
    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout
    while not predicate():
        if loop.time() >= deadline:
            msg = "Timed out waiting for condition"
            raise AssertionError(msg)
        await asyncio.sleep(0.005)


def test_interval_loop_decorator_and_set_interval() -> None:
    @interval_loop(seconds=1, run_on_start=False)
    async def job() -> None:
        return None

    assert isinstance(job, IntervalLoop)
    assert job._get_next_run() == 1
    assert job._run_on_start is False
    assert job._max_consecutive_failures is None
    job.set_interval(seconds=2)
    assert job._get_next_run() == 2


@pytest.mark.parametrize("value", [0, -1])
def test_invalid_max_consecutive_failures(value: int) -> None:
    async def callback() -> None:
        return None

    with pytest.raises(ValueError, match="max_consecutive_failures must be None or at least 1"):
        IntervalLoop(callback, seconds=1, max_consecutive_failures=value)


@pytest.mark.asyncio
async def test_default_retries_forever_after_many_failures(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.ERROR, logger="xuanqiao.command.utils.loops")
    calls = 0

    async def callback() -> None:
        nonlocal calls
        calls += 1
        msg = "temporary DNS failure"
        raise RuntimeError(msg)

    loop = IntervalLoop(callback, seconds=0.01)
    loop.start()
    try:
        await _wait_for(lambda: calls >= 6)
        assert loop._task is not None
        assert not loop._task.done()
        assert loop._failed == 0
        assert "Loop encountered exception" in caplog.text
        assert "Loop failed repeatedly" not in caplog.text
        assert len([record for record in caplog.records if record.exc_info is not None]) >= 5
    finally:
        loop.cancel()
        await asyncio.sleep(0)


@pytest.mark.asyncio
async def test_consecutive_failures_reset_after_success(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.ERROR, logger="xuanqiao.command.utils.loops")
    calls = 0

    async def callback() -> None:
        nonlocal calls
        calls += 1
        if calls in {1, 2, 4, 6, 8}:
            msg = "transient DNS failure"
            raise RuntimeError(msg)

    loop = IntervalLoop(callback, seconds=0.01, max_consecutive_failures=3)
    loop.start()
    try:
        await _wait_for(lambda: calls >= 9)
        assert loop._task is not None
        assert not loop._task.done()
        assert loop._failed == 0
    finally:
        loop.cancel()
        await asyncio.sleep(0)


@pytest.mark.asyncio
@pytest.mark.parametrize("run_on_start", [True, False])
async def test_stops_after_max_consecutive_failures(caplog: pytest.LogCaptureFixture, run_on_start: bool) -> None:
    caplog.set_level(logging.ERROR, logger="xuanqiao.command.utils.loops")
    calls = 0

    async def callback() -> None:
        nonlocal calls
        calls += 1
        msg = "DNS lookup failed"
        raise ConnectionError(msg)

    loop = IntervalLoop(callback, seconds=0.01, run_on_start=run_on_start, max_consecutive_failures=3)
    loop.start()
    task = loop._task
    assert task is not None
    await asyncio.wait_for(task, timeout=2)
    await asyncio.sleep(0)

    assert calls == 3
    assert loop._failed == 3
    assert task.done()
    assert not task.cancelled()
    matching = [record for record in caplog.records if "Loop failed repeatedly" in record.getMessage()]
    assert len(matching) == 1
    assert matching[0].exc_info is not None
    assert matching[0].exc_info[0] is ConnectionError
    assert "DNS lookup failed" in caplog.text


@pytest.mark.asyncio
async def test_logging_error_does_not_stop_loop(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = 0

    async def callback() -> None:
        nonlocal calls
        calls += 1
        msg = "callback failure"
        raise RuntimeError(msg)

    def broken_exception(*args: object, **kwargs: object) -> None:
        msg = "logging failed"
        raise RuntimeError(msg)

    monkeypatch.setattr(loops_module.logger, "exception", broken_exception)
    loop = IntervalLoop(callback, seconds=0.01)
    loop.start()
    try:
        await _wait_for(lambda: calls >= 5)
        assert loop._task is not None
        assert not loop._task.done()
        assert loop._failed == 0
    finally:
        loop.cancel()
        await asyncio.sleep(0)


@pytest.mark.asyncio
@pytest.mark.parametrize("run_on_start", [True, False])
async def test_stop_then_immediate_start_restarts_loop(run_on_start: bool) -> None:
    calls = 0

    async def callback() -> None:
        nonlocal calls
        calls += 1

    loop = IntervalLoop(callback, seconds=0.01, run_on_start=run_on_start)
    loop.start()
    try:
        await _wait_for(lambda: calls >= 1)
        with pytest.raises(RuntimeError, match="Task is already running!"):
            loop.start()

        loop.stop()
        loop.start()

        restarted = calls
        await _wait_for(lambda: calls >= restarted + 3)
        assert loop._task is not None
        assert not loop._task.done()
    finally:
        loop.cancel()
        await asyncio.sleep(0)


@pytest.mark.asyncio
async def test_run_on_start_false_waits_for_interval_after_restart() -> None:
    calls = 0

    async def callback() -> None:
        nonlocal calls
        calls += 1

    loop = IntervalLoop(callback, seconds=0.2, run_on_start=False)
    loop.start()
    try:
        await asyncio.sleep(0.02)
        assert calls == 0
        await _wait_for(lambda: calls >= 1, timeout=1)

        loop.stop()
        loop.start()

        before = calls
        await asyncio.sleep(0.02)
        assert calls == before
        await _wait_for(lambda: calls >= before + 2, timeout=2)
    finally:
        loop.cancel()
        await asyncio.sleep(0)


@pytest.mark.asyncio
async def test_cancel_cancels_task_without_logging_cancelled_error(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    calls = 0

    async def callback() -> None:
        nonlocal calls
        calls += 1

    loop = IntervalLoop(callback, seconds=10)
    loop.start()
    task = loop._task
    assert task is not None
    await asyncio.sleep(0)

    loop.cancel()
    assert loop._task is None
    await asyncio.sleep(0)

    assert calls == 1
    assert task.cancelled()
    assert task not in asyncio.all_tasks()
    assert not caplog.records


@pytest.mark.asyncio
async def test_callback_cancelled_error_is_not_counted_as_failure(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)

    async def callback() -> None:
        raise asyncio.CancelledError

    loop = IntervalLoop(callback, seconds=0.01)
    loop.start()
    task = loop._task
    assert task is not None
    with pytest.raises(asyncio.CancelledError):
        await task
    await asyncio.sleep(0)

    assert loop._failed == 0
    assert not caplog.records


@pytest.mark.asyncio
async def test_callback_exception_logged_not_printed_to_stderr(
    caplog: pytest.LogCaptureFixture, capsys: pytest.CaptureFixture[str]
) -> None:
    caplog.set_level(logging.ERROR, logger="xuanqiao.command.utils.loops")

    async def callback() -> None:
        msg = "logs only"
        raise ValueError(msg)

    loop = IntervalLoop(callback, seconds=0.01, max_consecutive_failures=5)
    loop.start()
    try:
        await _wait_for(lambda: "logs only" in caplog.text)
        assert "Loop encountered exception" in caplog.text
        assert "Traceback" in caplog.text
        captured = capsys.readouterr()
        assert captured.out == ""
        assert captured.err == ""
    finally:
        loop.cancel()
        await asyncio.sleep(0)
