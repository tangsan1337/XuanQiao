# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: utils.loops."""

from __future__ import annotations

import abc
import asyncio
import contextlib
import datetime
import inspect
import logging
import typing as t

__all__ = ("CronLoop", "IntervalLoop", "cron_loop", "interval_loop")
P = t.ParamSpec("P")
DEFAULT_MAX_CONSECUTIVE_FAILURES: t.Final[int | None] = None
logger = logging.getLogger(__name__)


class _LoopBase(abc.ABC, t.Generic[P]):
    """An abstract base class for loops.

    Parameters
    ----------
    callback : t.Callable[P, t.Awaitable[None]]
        The coroutine to run at the specified interval.

    See Also
    --------
    - [`IntervalLoop`][xuanqiao.command.utils.loops.IntervalLoop]
    - [`CronLoop`][xuanqiao.command.utils.loops.CronLoop]
    """

    __slots__ = ("_coro", "_failed", "_max_consecutive_failures", "_run_on_start", "_stop_next", "_task")

    def __init__(
        self,
        callback: t.Callable[P, t.Awaitable[None]],
        *,
        run_on_start: bool = True,
        max_consecutive_failures: int | None = DEFAULT_MAX_CONSECUTIVE_FAILURES,
    ) -> None:
        self._coro = callback
        self._task: asyncio.Task[None] | None = None
        self._failed: int = 0
        self._max_consecutive_failures: int | None = max_consecutive_failures
        self._run_on_start: bool = run_on_start
        self._stop_next: bool = False
        if max_consecutive_failures is not None and max_consecutive_failures < 1:
            msg = "max_consecutive_failures must be None or at least 1."
            raise ValueError(msg)
        if not inspect.iscoroutinefunction(self._coro):
            msg = "Expected a coroutine function."
            raise TypeError(msg)

    async def __call__(self, *args: P.args, **kwargs: P.kwargs) -> None:
        """Call the underlying coroutine."""
        await self._coro(*args, **kwargs)

    @abc.abstractmethod
    def _get_next_run(self) -> float:
        """Get the amount of time to sleep until the next run, in seconds.
        This will be called after the coroutine has finished running.

        Returns
        -------
        float
            The number of seconds to wait before running the coroutine again.
        """

    async def _call_callback(self, *args: P.args, **kwargs: P.kwargs) -> bool:
        """Call the callback, logging exceptions instead of propagating them.

        Returns whether the loop should continue running.
        """
        try:
            await self._coro(*args, **kwargs)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            stop = False
            if self._max_consecutive_failures is not None:
                self._failed += 1
                stop = self._failed >= self._max_consecutive_failures
            log_msg = (
                f"Loop failed repeatedly, stopping it. Exception: {e}" if stop else f"Loop encountered exception: {e}"
            )
            with contextlib.suppress(Exception):
                logger.exception(log_msg)
            return not stop
        else:
            self._failed = 0
            return True

    async def _loopy_loop(self, *args: P.args, **kwargs: P.kwargs) -> None:
        """Main loop logic."""
        if self._run_on_start and not await self._call_callback(*args, **kwargs):
            return
        while not self._stop_next:
            await asyncio.sleep(self._get_next_run())
            if self._stop_next:
                break
            if not await self._call_callback(*args, **kwargs):
                break

    def _create_task(self, *args: P.args, **kwargs: P.kwargs) -> asyncio.Task[None]:
        """Create the task for the loop."""
        task = asyncio.create_task(self._loopy_loop(*args, **kwargs))
        task.add_done_callback(self._handle_result)
        return task

    def _handle_result(self, task: asyncio.Task[None]) -> None:
        """Handle the result of the task."""
        if task.cancelled():
            return
        try:
            task.result()
        except Exception as e:
            log_msg = f"Loop encountered exception: {e}"
            with contextlib.suppress(Exception):
                logger.exception(log_msg)

    def start(self, *args: P.args, **kwargs: P.kwargs) -> None:
        """Start the loop at the specified interval.

        Parameters
        ----------
        args : P.args
            The positional arguments to pass to the coroutine every iteration.
        kwargs : P.kwargs
            The keyword arguments to pass to the coroutine every iteration.
        """
        if self._task and (not self._task.done()):
            if not self._stop_next:
                msg = "Task is already running!"
                raise RuntimeError(msg)
            self._task.cancel()
        self._failed = 0
        self._stop_next = False
        self._task = self._create_task(*args, **kwargs)

    def cancel(self) -> None:
        """Cancel the loop.

        If you want to stop the loop gracefully, use `stop()` instead.
        """
        if not self._task:
            return
        task = self._task
        self._task = None
        task.cancel()

    def stop(self) -> None:
        """Gracefully stop the loop. This will wait for the current iteration to finish."""
        if self._task and (not self._task.done()):
            self._stop_next = True


class IntervalLoop(_LoopBase[P]):
    """A simple interval loop that runs a coroutine at a specified interval.

    Parameters
    ----------
    callback : t.Callable[P, t.Awaitable[None]]
        The coroutine to run at the specified interval.
    seconds : float, optional
        The number of seconds to wait before running the coroutine again.
    minutes : float, optional
        The number of minutes to wait before running the coroutine again.
    hours : float, optional
        The number of hours to wait before running the coroutine again.
    days : float, optional
        The number of days to wait before running the coroutine again.
    run_on_start : bool, optional
        Whether to run the callback immediately after starting the loop.
        If set to false, the loop will wait for the specified interval before first running the callback.
    max_consecutive_failures : int | None, optional
        The number of consecutive callback failures before the loop is stopped.
        If `None` (the default), callback failures are retried indefinitely.

    Raises
    ------
    ValueError
        If no interval is specified or `max_consecutive_failures` is not `None` and less than 1.
    TypeError
        If the passed function is not a coroutine function.

    Example
    --------
    ```py
    loop = IntervalLoop(my_coro, seconds=5)
    loop.start()
    ```

    You may also use the decorator [`@xuanqiao.command.utils.interval_loop`][xuanqiao.command.utils.loops.interval_loop] to
    create an [`IntervalLoop`][xuanqiao.command.utils.loops.IntervalLoop] from a coroutine function.
    """

    __slots__ = ("_sleep",)

    def __init__(
        self,
        callback: t.Callable[P, t.Awaitable[None]],
        *,
        seconds: float | None = None,
        minutes: float | None = None,
        hours: float | None = None,
        days: float | None = None,
        run_on_start: bool = True,
        max_consecutive_failures: int | None = DEFAULT_MAX_CONSECUTIVE_FAILURES,
    ) -> None:
        super().__init__(callback, run_on_start=run_on_start, max_consecutive_failures=max_consecutive_failures)
        if not seconds and (not minutes) and (not hours) and (not days):
            msg = "At least one of 'seconds', 'minutes', 'hours' or 'days' must be not None."
            raise ValueError(msg)
        seconds = seconds or 0.0
        minutes = minutes or 0.0
        hours = hours or 0.0
        days = days or 0.0
        self._sleep: float = seconds + minutes * 60.0 + hours * 3600.0 + days * 24.0 * 3600.0

    def _get_next_run(self) -> float:
        return self._sleep

    def set_interval(
        self,
        *,
        seconds: float | None = None,
        minutes: float | None = None,
        hours: float | None = None,
        days: float | None = None,
    ) -> None:
        """Set a new specified interval.

        !!! note
            You need to restart the loop if you want these changes to take effect immediately.

        Parameters
        ----------
        seconds : float | None, optional
            The number of seconds to wait before running the coroutine again.
        minutes : float | None, optional
            The number of minutes to wait before running the coroutine again.
        hours : float | None, optional
            The number of hours to wait before running the coroutine again.
        days : float | None, optional
            The number of days to wait before running the coroutine again.

        Example
        --------
        ```py
        loop = IntervalLoop(my_coro, seconds=5)
        loop.start()
        loop.set_interval(seconds=10)
        loop.cancel()
        loop.start()
        ```
        """
        if not seconds and (not minutes) and (not hours) and (not days):
            msg = "At least one of 'seconds', 'minutes', 'hours' or 'days' must be not None."
            raise ValueError(msg)
        seconds = seconds or 0.0
        minutes = minutes or 0.0
        hours = hours or 0.0
        days = days or 0.0
        self._sleep = seconds + minutes * 60.0 + hours * 3600.0 + days * 24.0 * 3600.0


class CronLoop(_LoopBase[P]):
    """A simple interval loop that runs a coroutine at a specified interval.

    !!! warning
        To use this loop, you must install the optional `croniter` dependency.

        ```sh
        pip install croniter
        ```

    Parameters
    ----------
    callback : t.Callable[P, t.Awaitable[None]]
        The coroutine to run at the specified interval.
    cron_format : str
        The cron format to use. See https://en.wikipedia.org/wiki/Cron for more information.
    timezone : datetime.timezone
        The timezone to use for the cron loop. Defaults to UTC.
    max_consecutive_failures : int | None, optional
        The number of consecutive callback failures before the loop is stopped.
        If `None` (the default), callback failures are retried indefinitely.

    Raises
    ------
    ImportError
        If the `croniter` package is not installed.
    croniter.CroniterBadCronError
        If the cron format is invalid.
    TypeError
        If the passed function is not a coroutine function.
    ValueError
        If `max_consecutive_failures` is not `None` and less than 1.

    Example
    --------
    ```py
    loop = CronLoop(my_coro, "*/5 * * * *")
    loop.start()
    ```

    You may also use the decorator [`@xuanqiao.command.utils.cron_loop`][xuanqiao.command.utils.loops.cron_loop] to
    create a [`CronLoop`][xuanqiao.command.utils.loops.CronLoop] from a coroutine function.
    """

    __slots__ = ("_iter", "_tz")

    def __init__(
        self,
        callback: t.Callable[P, t.Awaitable[None]],
        cron_format: str,
        *,
        timezone: datetime.timezone = datetime.UTC,
        max_consecutive_failures: int | None = DEFAULT_MAX_CONSECUTIVE_FAILURES,
    ) -> None:
        super().__init__(callback, run_on_start=False, max_consecutive_failures=max_consecutive_failures)
        self._tz = timezone
        try:
            import croniter

            self._iter = croniter.croniter(cron_format)
        except ImportError:
            msg = "Missing dependency for CronLoop: 'croniter'"
            raise ImportError(msg) from None

    def _get_next_run(self) -> float:
        next_run: float = self._iter.get_next(float, start_time=datetime.datetime.now(self._tz))
        return next_run - datetime.datetime.now(self._tz).timestamp()


def interval_loop(
    *,
    seconds: float | None = None,
    minutes: float | None = None,
    hours: float | None = None,
    days: float | None = None,
    run_on_start: bool = True,
    max_consecutive_failures: int | None = DEFAULT_MAX_CONSECUTIVE_FAILURES,
) -> t.Callable[[t.Callable[P, t.Awaitable[None]]], IntervalLoop[P]]:
    """A decorator to create an [`IntervalLoop`][xuanqiao.command.utils.loops.IntervalLoop] out of a coroutine function.

    Parameters
    ----------
    seconds : float, optional
        The number of seconds to wait before running the coroutine again.
    minutes : float, optional
        The number of minutes to wait before running the coroutine again.
    hours : float, optional
        The number of hours to wait before running the coroutine again.
    days : float, optional
        The number of days to wait before running the coroutine again.
    run_on_start : bool, optional
        Whether to run the callback immediately after starting the loop.
        If set to false, the loop will wait for the specified interval before first running the callback.
    max_consecutive_failures : int | None, optional
        The number of consecutive callback failures before the loop is stopped.
        If `None` (the default), callback failures are retried indefinitely.

    Returns
    -------
    t.Callable[[t.Callable[P, t.Awaitable[None]]], IntervalLoop[P]]
        The decorator.

    Raises
    ------
    ValueError
        If no interval is specified or `max_consecutive_failures` is not `None` and less than 1.
    TypeError
        If the decorated function is not a coroutine function.

    Example
    --------
    ```py
    from xuanqiao import command


    # Run every 5 seconds.
    @xuanqiao.command.utils.interval_loop(seconds=5)
    async def my_loop():
        print("Hello, loop!")


    # Elsewhere...

    my_loop.start()
    ```
    """

    def decorator(coro: t.Callable[P, t.Awaitable[None]]) -> IntervalLoop[P]:
        return IntervalLoop(
            coro,
            seconds=seconds,
            minutes=minutes,
            hours=hours,
            days=days,
            run_on_start=run_on_start,
            max_consecutive_failures=max_consecutive_failures,
        )

    return decorator


def cron_loop(
    cron_format: str,
    timezone: datetime.timezone = datetime.UTC,
    *,
    max_consecutive_failures: int | None = DEFAULT_MAX_CONSECUTIVE_FAILURES,
) -> t.Callable[[t.Callable[P, t.Awaitable[None]]], CronLoop[P]]:
    """Decorator to create a [`CronLoop`][xuanqiao.command.utils.loops.CronLoop] out of a coroutine function.

    !!! warning
        To use this loop, you must install the optional `croniter` dependency.

        ```sh
        pip install croniter
        ```

    Parameters
    ----------
    cron_format : str
        The cron format to use. See https://en.wikipedia.org/wiki/Cron for more information.
    timezone : datetime.timezone
        The timezone to use for the cron loop. Defaults to UTC.
    max_consecutive_failures : int | None, optional
        The number of consecutive callback failures before the loop is stopped.
        If `None` (the default), callback failures are retried indefinitely.

    Returns
    -------
    Callable[[t.Callable[P, t.Awaitable[None]]], CronLoop[P]]
        The decorator.

    Raises
    ------
    ImportError
        If the `croniter` package is not installed.
    croniter.CroniterBadCronError
        If the cron format is invalid.
    TypeError
        If the decorated function is not a coroutine function.
    ValueError
        If `max_consecutive_failures` is not `None` and less than 1.

    Example
    --------
    ```py
    from xuanqiao import command


    # Run every 5th minute of every hour.
    @xuanqiao.command.utils.cron_loop("*/5 * * * *")
    async def my_loop():
        print("Hello, world!")


    # Elsewhere...

    my_loop.start()
    ```
    """

    def decorator(coro: t.Callable[P, t.Awaitable[None]]) -> CronLoop[P]:
        return CronLoop(coro, cron_format, timezone=timezone, max_consecutive_failures=max_consecutive_failures)

    return decorator
