# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Rate limiter and exponential backoff implementations."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "BaseRateLimiter",
    "BurstRateLimiter",
    "ExponentialBackOff",
    "ManualRateLimiter",
    "WindowedBurstRateLimiter",
)

import abc
import asyncio
import logging
import math
import random
import typing

import typing_extensions

from xuanqiao.internal import time

if typing.TYPE_CHECKING:
    import types
    from typing import Self

_LOGGER: typing.Final[logging.Logger] = logging.getLogger("xuanqiao.ratelimits")


class BaseRateLimiter(abc.ABC):
    """Base async context manager for rate limiters."""

    __slots__: typing.Sequence[str] = ()

    @abc.abstractmethod
    async def acquire(self) -> None:
        """Wait until one unit may proceed."""

    @abc.abstractmethod
    def close(self) -> None:
        """Release limiter resources and cancel waiters."""

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None:
        self.close()


class BurstRateLimiter(BaseRateLimiter, abc.ABC):
    """Base limiter maintaining a queue of waiting futures."""

    __slots__: typing.Sequence[str] = ("name", "queue", "throttle_task")
    name: str
    throttle_task: asyncio.Task[None] | None
    queue: list[asyncio.Future[None]]

    def __init__(self, name: str) -> None:
        self.name = name
        self.throttle_task = None
        self.queue = []

    @abc.abstractmethod
    @typing_extensions.override
    async def acquire(self) -> None:
        pass

    @typing_extensions.override
    def close(self) -> None:
        if self.throttle_task is not None:
            self.throttle_task.cancel()
            self.throttle_task = None
        failed_tasks = 0
        while self.queue:
            failed_tasks += 1
            future = self.queue.pop(0)
            future.cancel()
        if failed_tasks:
            _LOGGER.debug("%s rate limiter closed with %s pending tasks!", self.name, failed_tasks)
        else:
            _LOGGER.debug("%s rate limiter closed", self.name)

    @property
    def is_empty(self) -> bool:
        """Whether no task is waiting on this limiter."""
        return len(self.queue) == 0


@typing.final
class ManualRateLimiter(BurstRateLimiter):
    """Globally throttled rate limiter with manually scheduled reset."""

    __slots__: typing.Sequence[str] = ("reset_at",)
    throttle_task: asyncio.Task[None] | None
    reset_at: float | None

    def __init__(self) -> None:
        super().__init__("global")
        self.reset_at = None

    @typing_extensions.override
    async def acquire(self) -> None:
        loop = asyncio.get_running_loop()
        future: asyncio.Future[None] = loop.create_future()
        if self.throttle_task is not None:
            self.queue.append(future)
        else:
            future.set_result(None)
        await future

    def throttle(self, retry_after: float) -> None:
        """Block all future acquisitions for ``retry_after`` seconds."""
        if self.throttle_task is not None:
            self.throttle_task.cancel()
        loop = asyncio.get_running_loop()
        self.throttle_task = loop.create_task(self.unlock_later(retry_after))

    async def unlock_later(self, retry_after: float) -> None:
        _LOGGER.warning("you are being globally rate limited for %ss", retry_after)
        self.reset_at = time.time() + retry_after
        await asyncio.sleep(retry_after)
        self.reset_at = None
        while self.queue:
            next_future = self.queue.pop(0)
            next_future.set_result(None)
        self.throttle_task = None

    def get_time_until_reset(self, now: float) -> float:
        """Seconds until the global throttle resets, or zero."""
        if not self.reset_at:
            return 0.0
        return self.reset_at - now


class WindowedBurstRateLimiter(BurstRateLimiter):
    """Limiter allowing ``limit`` acquisitions per sliding time window."""

    __slots__: typing.Sequence[str] = ("limit", "move_at", "period", "remaining")
    throttle_task: asyncio.Task[None] | None
    move_at: float
    remaining: int
    period: float
    limit: int

    def __init__(self, name: str, period: float, limit: int) -> None:
        super().__init__(name)
        self.move_at = 0.0
        self.remaining = 0
        self.limit = limit
        self.period = period

    @typing_extensions.override
    async def acquire(self) -> None:
        if self.throttle_task is not None or self.is_rate_limited(time.time()):
            loop = asyncio.get_running_loop()
            future: asyncio.Future[None] = loop.create_future()
            self.queue.append(future)
            if self.throttle_task is None:
                self.throttle_task = loop.create_task(self.throttle())
            await future
        else:
            self.remaining -= 1

    def get_time_until_increase(self, now: float) -> float:
        """Seconds until the window next gains capacity."""
        if not self.is_rate_limited(now):
            return 0.0
        return self.move_at - now

    def is_rate_limited(self, now: float) -> bool:
        """Return whether the current window is exhausted."""
        if now >= self.move_at:
            self.move_window(now)
        return self.remaining <= 0

    def move_window(self, now: float) -> None:
        """Reset the remaining count and advance the window deadline."""
        self.remaining = self.limit
        self.move_at = now + self.period

    async def throttle(self) -> None:
        while self.queue:
            sleep_for = self.get_time_until_increase(time.time())
            if sleep_for > 0:
                _LOGGER.debug("you are being rate limited on bucket %s, backing off for %ss", self.name, sleep_for)
                await asyncio.sleep(sleep_for)
            while self.remaining > 0 and self.queue:
                self.remaining -= 1
                self.queue.pop(0).set_result(None)
        self.throttle_task = None


@typing.final
class ExponentialBackOff:
    """Iterator yielding exponentially increasing backoff delays with jitter."""

    __slots__: typing.Sequence[str] = ("base", "increment", "jitter_multiplier", "maximum")
    base: typing.Final[float]
    increment: int
    maximum: float
    jitter_multiplier: typing.Final[float]

    def __init__(
        self, base: float = 2.0, maximum: float = 64.0, jitter_multiplier: float = 1.0, initial_increment: int = 0
    ) -> None:
        try:
            self.base = float(base)
            self.maximum = float(maximum)
            self.jitter_multiplier = float(jitter_multiplier)
        except OverflowError:
            msg = "int too large to be represented as a float"
            raise ValueError(msg) from None
        if not math.isfinite(self.base):
            msg = "base must be a finite number"
            raise ValueError(msg) from None
        if not math.isfinite(self.maximum):
            msg = "maximum must be a finite number"
            raise ValueError(msg) from None
        if not math.isfinite(self.jitter_multiplier):
            msg = "jitter_multiplier must be a finite number"
            raise ValueError(msg) from None
        self.increment = initial_increment

    def __next__(self) -> float:
        try:
            value = self.base**self.increment
            if value >= self.maximum:
                value = self.maximum
            else:
                self.increment += 1
        except OverflowError:
            value = self.maximum
        return value + random.random() * self.jitter_multiplier  # noqa: S311

    def __iter__(self) -> ExponentialBackOff:
        return self

    def reset(self) -> None:
        """Reset backoff increment to zero."""
        self.increment = 0
