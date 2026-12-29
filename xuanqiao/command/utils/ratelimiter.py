# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: utils.ratelimiter."""

from __future__ import annotations

import asyncio
import sys
import time
import traceback
import typing as t
from collections import deque

import attr

from xuanqiao.command.abc.hookable import HookResult

__all__ = ("RateLimiter", "RateLimiterExhaustedError")
KeyT = t.TypeVar("KeyT")


@attr.define(slots=True, kw_only=True)
class _Bucket(t.Generic[KeyT]):
    """Handles the ratelimiting of a single item. (E.g. a single user or a channel)."""

    key: str
    "The key of the bucket."
    reset_at: float
    "The time at which the bucket resets."
    limiter: RateLimiter[KeyT]
    "The limiter this bucket belongs to."
    _remaining: int = attr.field(alias="remaining")
    "The amount of requests remaining until the bucket is exhausted."
    _queue: deque[asyncio.Event] = attr.field(factory=t.cast("t.Callable[[], deque[asyncio.Event]]", deque), init=False)
    "A list of events to set as the iter task proceeds."
    _task: asyncio.Task[None] | None = attr.field(default=None, init=False)
    "The task that is currently iterating over the queue."

    @classmethod
    def for_limiter(cls, key: str, limiter: RateLimiter[KeyT]) -> _Bucket[KeyT]:
        """Create a new bucket for a RateLimiter."""
        return cls(key=key, limiter=limiter, reset_at=time.monotonic() + limiter.period, remaining=limiter.limit)

    @property
    def remaining(self) -> int:
        """The amount of requests remaining until the bucket is exhausted."""
        if self.reset_at <= time.monotonic():
            self.reset()
        return self._remaining

    @remaining.setter
    def remaining(self, value: int) -> None:
        self._remaining = value

    @property
    def is_exhausted(self) -> bool:
        """Return a boolean determining if the bucket is exhausted."""
        return self.remaining <= 0 and self.reset_at > time.monotonic()

    @property
    def is_stale(self) -> bool:
        """Return a boolean determining if the bucket is stale.
        If a bucket is stale, it is no longer in use and can be purged.
        """
        return not self._queue and self.remaining == self.limiter.limit and (self._task is None or self._task.done())

    def enqueue(self, event: asyncio.Event) -> None:
        """Add an event to the bucket's wait queue."""
        self._queue.append(event)

    def start_queue(self) -> None:
        """Start the queue of a bucket.
        This will start setting events in the queue until the bucket is ratelimited.
        """
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._iter_queue())

    def reset(self) -> None:
        """Reset the bucket."""
        self.reset_at = time.monotonic() + self.limiter.period
        self._remaining = self.limiter.limit

    async def _iter_queue(self) -> None:
        """Iterate over the queue and set events until exhausted."""
        try:
            while self._queue:
                if self.remaining <= 0 and self.reset_at > time.monotonic():
                    await asyncio.sleep(self.reset_at - time.monotonic())
                    self.reset()
                while self.remaining > 0 and self._queue:
                    self._queue.popleft().set()
                    self._remaining -= 1
        except Exception as e:
            print(f"Task Exception was never retrieved: {e}", file=sys.stderr)
            print(traceback.format_exc(), file=sys.stderr)


class RateLimiter(t.Generic[KeyT]):
    """A fixed window ratelimiter implementation.

    It is generic over the type of object it extracts the key from (`KeyT`), and must also be given a key extraction function.
    It can be used independently for any purpose, or can be used as a hook via [`LimiterHook`][xuanqiao.command.utils.hooks.limiters.LimiterHook].

    !!! tip
        If you're looking to use this ratelimiter implementation as a hook, see [`LimiterHook`][xuanqiao.command.utils.hooks.limiters.LimiterHook]
        along with all the other built-in limiter hooks.

    Parameters
    ----------
    period : float
        The period, in seconds, after which the bucket resets.
    limit : int
        The amount of requests allowed in a bucket.
    get_key_with : t.Callable[[Context[t.Any]], str]
        A callable that returns a key for the ratelimiter bucket.
    """

    __slots__ = ("_buckets", "_gc_task", "_get_key", "limit", "period")

    def __init__(self, period: float, limit: int, *, get_key_with: t.Callable[[KeyT], str]) -> None:
        self.period: float = period
        self.limit: int = limit
        self._buckets: dict[str, _Bucket[KeyT]] = {}
        self._get_key: t.Callable[[KeyT], str] = get_key_with
        self._gc_task: asyncio.Task[None] | None = None

    def get_key(self, item: KeyT) -> str:
        """Get key for ratelimiter bucket."""
        return self._get_key(item)

    def is_rate_limited(self, item: KeyT) -> bool:
        """Returns a boolean determining if the ratelimiter is ratelimited or not.

        Parameters
        ----------
        item : Context[t.Any]
            The context to evaluate the ratelimit under.

        Returns
        -------
        bool
            A boolean determining if the ratelimiter is ratelimited or not.
        """
        now = time.monotonic()
        if data := self._buckets.get(self.get_key(item)):
            if data.reset_at <= now:
                return False
            return data.remaining <= 0
        return False

    def _start_gc(self) -> None:
        """Start the garbage collector task if one is not running."""
        if self._gc_task is None or self._gc_task.done():
            self._gc_task = asyncio.create_task(self._gc())

    async def _gc(self) -> None:
        """Purge stale buckets."""
        while self._buckets:
            await asyncio.sleep(self.period + 1.0)
            for bucket in list(self._buckets.values()):
                if bucket.is_stale:
                    del self._buckets[bucket.key]

    async def acquire(self, item: KeyT, /, *, wait: bool = True) -> None:
        """Acquire a bucket, block execution if ratelimited and wait is True.

        Parameters
        ----------
        item : KeyT
            The item to evaluate the ratelimit under.
        wait : bool
            Determines if this call should block in
            case of hitting a ratelimit.

        Raises
        ------
        RateLimiterExhaustedError
            If the ratelimiter is ratelimited and wait is False.
        """
        event = asyncio.Event()
        key = self.get_key(item)
        bucket = self._buckets.setdefault(
            key, _Bucket(key=key, limiter=self, reset_at=time.monotonic() + self.period, remaining=self.limit)
        )
        if bucket.is_exhausted and (not wait):
            raise RateLimiterExhaustedError(
                self,
                bucket.reset_at - time.monotonic(),
                f"Ratelimited for {bucket.reset_at - time.monotonic()} seconds.",
            )
        bucket.enqueue(event)
        bucket.start_queue()
        self._start_gc()
        if wait:
            await event.wait()

    async def __call__(self, item: KeyT) -> HookResult:
        """Acquire a ratelimit, fail if ratelimited.

        Parameters
        ----------
        item : KeyT
            The context to evaluate the ratelimit under.

        Returns
        -------
        HookResult
            A hook result to conform to the limiter protocol.

        Raises
        ------
        UnderCooldownError
            If the ratelimiter is ratelimited.
        """
        await self.acquire(item, wait=False)
        return HookResult()

    def reset(self, ctx: KeyT) -> None:
        """Reset the ratelimit for a given context."""
        if bucket := self._buckets.get(self.get_key(ctx)):
            bucket.reset()


class RateLimiterExhaustedError(Exception):
    """Raised when a [RateLimiter][xuanqiao.command.utils.ratelimiter.RateLimiter] is acquired while it is exhausted, and the
    `wait` parameter is set to `False`.

    Attributes
    ----------
    retry_after : float
        The amount of time in seconds until the command is off cooldown.
    limiter : xuanqiao.command.abc.limiter.LimiterProto
        The limiter that was rate limited.
    """

    def __init__(self, limiter: RateLimiter[t.Any], retry_after: float, *args: t.Any) -> None:
        self.retry_after = retry_after
        self.limiter = limiter
        super().__init__(*args)
