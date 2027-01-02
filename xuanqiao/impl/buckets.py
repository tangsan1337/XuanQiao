# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""REST rate-limit buckets and bucket manager."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("UNKNOWN_HASH", "RESTBucket", "RESTBucketManager")

import asyncio
import logging
import math
import typing

import typing_extensions

from xuanqiao import errors
from xuanqiao.impl import rate_limits
from xuanqiao.internal import routes
from xuanqiao.internal import time
from xuanqiao.internal import ux

if typing.TYPE_CHECKING:
    import types

UNKNOWN_HASH: typing.Final[str] = "UNKNOWN"
_LOGGER: typing.Final[logging.Logger] = logging.getLogger("xuanqiao.ratelimits")


def _calculate_sliding_window(
    *, remaining: int, limit: int, reset_at: float, reset_after: float
) -> tuple[float, float]:
    slide_period = reset_after / (limit - remaining)
    next_slide_at = reset_at - reset_after + slide_period
    return (slide_period, next_slide_at)


class RESTBucket(rate_limits.WindowedBurstRateLimiter):
    """Async rate-limit bucket associated with one compiled REST route."""

    __slots__: typing.Sequence[str] = (
        "_compiled_route",
        "_global_ratelimit",
        "_in_transit",
        "_is_fixed",
        "_is_unknown",
        "_max_rate_limit",
        "_out_of_sync",
        "_transit_complete_event",
        "_transit_event_lock",
        "reset_at",
    )
    name: str
    move_at: float
    reset_at: float
    remaining: int
    period: float
    limit: int

    def __init__(
        self,
        name: str,
        compiled_route: routes.CompiledRoute,
        global_ratelimit: rate_limits.ManualRateLimiter,
        max_rate_limit: float,
    ) -> None:
        super().__init__(name, 1, 1)
        self.move_at = self.reset_at = time.time() + self.period
        self._is_fixed = False
        self._compiled_route = compiled_route
        self._max_rate_limit = max_rate_limit
        self._global_ratelimit = global_ratelimit
        self._out_of_sync = False
        self._is_unknown = True
        self._in_transit = 0
        self._transit_event_lock = asyncio.Lock()
        self._transit_complete_event: asyncio.Event | None = None

    async def __aenter__(self) -> None:
        await self.acquire()

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None:
        self.release()

    @property
    def is_unknown(self) -> bool:
        """Whether this bucket has not yet received rate-limit headers."""
        return self._is_unknown

    @typing_extensions.override
    async def acquire(self) -> None:
        if self._in_transit >= self.limit:
            async with self._transit_event_lock:
                self._transit_complete_event = asyncio.Event()
                await self._transit_complete_event.wait()
        self._in_transit += 1
        if self._is_unknown:
            return
        now = time.time()
        if self.remaining == 0 and self.move_at - now > self._max_rate_limit:
            self._in_transit -= 1
            raise errors.RateLimitTooLongError(
                route=self._compiled_route,
                is_global=False,
                retry_after=self.get_time_until_increase(time.time()),
                max_retry_after=self._max_rate_limit,
                reset_at=self.move_at,
                limit=self.limit,
                period=self.period,
            )
        await super().acquire()
        global_ratelimit = self._global_ratelimit
        if global_ratelimit.reset_at and global_ratelimit.reset_at - now > self._max_rate_limit:
            self._in_transit -= 1
            raise errors.RateLimitTooLongError(
                route=self._compiled_route,
                is_global=True,
                retry_after=global_ratelimit.reset_at - now,
                max_retry_after=self._max_rate_limit,
                reset_at=global_ratelimit.reset_at,
                limit=None,
                period=None,
            )
        if global_ratelimit.throttle_task is not None:
            await global_ratelimit.acquire()

    def release(self) -> None:
        """Mark an in-transit request as finished."""
        if self._transit_complete_event and self._in_transit <= self.limit:
            self._transit_complete_event.set()
            self._transit_complete_event = None
        if self._in_transit > 0:
            self._in_transit -= 1

    @typing_extensions.override
    def move_window(self, now: float) -> None:
        if not self._out_of_sync or now - self.move_at > self.period:
            if self._is_fixed:
                self.remaining = self.limit
                self._out_of_sync = True
                self.move_at = now + self.period
            else:
                gain = math.floor((now - self.move_at) / self.period) + 1
                now_remaining = self.remaining + gain
                self.remaining = min(self.limit, now_remaining)
                if self.remaining == self.limit:
                    self.move_at = now + self.period
                    self._out_of_sync = True
                else:
                    self.move_at = self.move_at + gain * self.period

    def update_rate_limit(self, remaining: int, limit: int, reset_at: float, reset_after: float) -> None:
        """Update bucket state from response rate-limit headers."""
        if remaining == limit:
            return
        if reset_at < self.reset_at:
            return
        if not self._out_of_sync:
            reset_at_eq = math.isclose(self.reset_at, reset_at, rel_tol=0.0, abs_tol=0.05)
            if not self._is_fixed and reset_at_eq:
                _LOGGER.debug(
                    "bucket '%s' detected to be a fixed bucket (%f vs %f)", self.name, self.reset_at, reset_at
                )
                self._is_fixed = True
                self._out_of_sync = True
            elif self._is_fixed and (not reset_at_eq):
                _LOGGER.debug("bucket '%s' stopped being a fixed bucket (%f vs %f)", self.name, self.reset_at, reset_at)
                self._is_fixed = False
                self._out_of_sync = True
        self.reset_at = reset_at
        if self.limit != limit:
            if self.limit > limit:
                _LOGGER.warning(
                    "bucket '%s' decreased its limit (%s -> %s). "
                    "It is possible that you will see a small increase in 429s",
                    self.name,
                    self.limit,
                    limit,
                )
            self.limit = limit
            self.remaining = min(self.remaining, limit)
        if self._is_fixed:
            if self._out_of_sync or remaining == limit - 1:
                self.period = reset_after
                self.move_at = reset_at
                self._out_of_sync = False
            return
        slide_period, move_at = _calculate_sliding_window(
            remaining=remaining, limit=limit, reset_at=reset_at, reset_after=reset_after
        )
        if (
            self._out_of_sync
            or remaining == limit - 1
            or slide_period > self.period
            or (not math.isclose(self.period, slide_period, abs_tol=0.3))
        ):
            if not math.isclose(self.period, slide_period, abs_tol=0.5):
                _LOGGER.warning(
                    "bucket '%s' greatly changed its slide period (%s -> %s). "
                    "It is possible that you will see a small increase in 429s",
                    self.name,
                    self.period,
                    slide_period,
                )
            self._out_of_sync = False
            self.period = slide_period
            self.move_at = move_at

    def resolve(self, real_bucket_hash: str, remaining: int, limit: int, reset_at: float, reset_after: float) -> None:
        """Resolve an unknown bucket into its real Discord bucket hash."""
        if not self.is_unknown:
            msg = "Cannot resolve known bucket"
            raise RuntimeError(msg)
        if remaining == limit:
            return
        slide_period, move_at = _calculate_sliding_window(
            remaining=remaining, limit=limit, reset_at=reset_at, reset_after=reset_after
        )
        self.name = real_bucket_hash
        self.remaining = remaining
        self.limit = limit
        self.reset_at = reset_at
        self.period = slide_period
        self.move_at = move_at
        self._out_of_sync = False
        self._is_unknown = False


def _create_authentication_hash(authentication: str | None) -> str:
    return str(hash(authentication))


def _create_unknown_hash(route: routes.CompiledRoute, authentication_hash: str) -> str:
    return f"{UNKNOWN_HASH}{routes.HASH_SEPARATOR}{authentication_hash}{routes.HASH_SEPARATOR}{hash(route.route)!s}"


class RESTBucketManager:
    """Owns REST rate-limit buckets and garbage-collects stale ones."""

    __slots__: typing.Sequence[str] = (
        "_gc_task",
        "_global_ratelimit",
        "_max_rate_limit",
        "_real_hashes_to_buckets",
        "_route_hash_to_bucket_hash",
    )

    def __init__(self, max_rate_limit: float) -> None:
        self._route_hash_to_bucket_hash: dict[int, str] = {}
        self._real_hashes_to_buckets: dict[str, RESTBucket] = {}
        self._gc_task: asyncio.Task[None] | None = None
        self._max_rate_limit = max_rate_limit
        self._global_ratelimit = rate_limits.ManualRateLimiter()

    @property
    def max_rate_limit(self) -> float:
        """Maximum acceptable global or route retry delay in seconds."""
        return self._max_rate_limit

    @property
    def is_alive(self) -> bool:
        """Whether the garbage-collection task is running."""
        return self._gc_task is not None

    def start(self, poll_period: float = 20.0, expire_after: float = 10.0) -> None:
        """Start the bucket garbage collector."""
        if self._gc_task:
            msg = "Cannot start an active bucket manager"
            raise errors.ComponentStateConflictError(msg)
        asyncio.get_running_loop()
        self._gc_task = asyncio.create_task(self._gc(poll_period, expire_after))

    async def close(self) -> None:
        """Stop the manager and release all active buckets.

        This method is idempotent and may be called more than once during shutdown.
        """
        gc_task = self._gc_task
        if gc_task is None:
            return
        self._gc_task = None
        for bucket in self._real_hashes_to_buckets.values():
            bucket.close()
        self._global_ratelimit.close()
        self._real_hashes_to_buckets.clear()
        self._route_hash_to_bucket_hash.clear()
        gc_task.cancel()
        try:
            await gc_task
        except asyncio.CancelledError:
            pass

    async def _gc(self, poll_period: float, expire_after: float) -> None:
        _LOGGER.log(ux.TRACE, "rate limit garbage collector started")
        while True:
            await asyncio.sleep(poll_period)
            _LOGGER.log(ux.TRACE, "performing rate limit garbage collection pass")
            self._purge_stale_buckets(expire_after)

    def _purge_stale_buckets(self, expire_after: float) -> None:
        buckets_to_purge: list[str] = []
        now = time.time()
        active = 0
        bucket_pairs = self._real_hashes_to_buckets.items()
        for full_hash, bucket in bucket_pairs:
            if bucket.is_empty and bucket.reset_at + expire_after < now:
                buckets_to_purge.append(full_hash)
            elif now > bucket.reset_at:
                active += 1
        dead = len(buckets_to_purge)
        total = len(bucket_pairs)
        survival = total - active - dead
        for full_hash in buckets_to_purge:
            self._real_hashes_to_buckets[full_hash].close()
            del self._real_hashes_to_buckets[full_hash]
        if dead:
            _LOGGER.debug("purged %s stale buckets, %s remain in survival, %s active", dead, survival, active)
        else:
            _LOGGER.log(ux.TRACE, "no buckets purged, %s remain in survival, %s active", survival, active)

    def acquire_bucket(
        self, compiled_route: routes.CompiledRoute, authentication: str | None
    ) -> typing.AsyncContextManager[None]:
        """Return the bucket context manager for a compiled route."""
        if not self._gc_task:
            msg = "Cannot interact with an inactive bucket manager"
            raise errors.ComponentStateConflictError(msg)
        authentication_hash = _create_authentication_hash(authentication)
        if bucket_hash := self._route_hash_to_bucket_hash.get(hash(compiled_route.route)):
            real_bucket_hash = compiled_route.create_real_bucket_hash(bucket_hash, authentication_hash)
        else:
            real_bucket_hash = _create_unknown_hash(compiled_route, authentication_hash)
        if bucket := self._real_hashes_to_buckets.get(real_bucket_hash):
            _LOGGER.debug("%s is being mapped to existing bucket %s", compiled_route, real_bucket_hash)
        else:
            real_bucket_hash = _create_unknown_hash(compiled_route, authentication_hash)
            _LOGGER.debug("%s is being mapped to new bucket %s", compiled_route, real_bucket_hash)
            bucket = RESTBucket(real_bucket_hash, compiled_route, self._global_ratelimit, self._max_rate_limit)
            self._real_hashes_to_buckets[real_bucket_hash] = bucket
        return bucket

    def update_rate_limits(
        self,
        compiled_route: routes.CompiledRoute,
        authentication: str | None,
        bucket_header: str,
        remaining_header: int,
        limit_header: int,
        reset_at: float,
        reset_after: float,
    ) -> None:
        """Update or remap bucket state from response headers."""
        if not self._gc_task:
            msg = "Cannot interact with an inactive bucket manager"
            raise errors.ComponentStateConflictError(msg)
        self._route_hash_to_bucket_hash[hash(compiled_route.route)] = bucket_header
        authentication_hash = _create_authentication_hash(authentication)
        real_bucket_hash = compiled_route.create_real_bucket_hash(bucket_header, authentication_hash)
        if bucket := self._real_hashes_to_buckets.get(real_bucket_hash):
            _LOGGER.debug(
                "updating %s with bucket %s [reset-at: %s, reset-after:%ss, limit:%s, remaining:%s]",
                compiled_route,
                real_bucket_hash,
                reset_at,
                reset_after,
                limit_header,
                remaining_header,
            )
        else:
            unknown_bucket_hash = _create_unknown_hash(compiled_route, authentication_hash)
            if bucket := self._real_hashes_to_buckets.pop(unknown_bucket_hash, None):
                _LOGGER.debug(
                    "remapping %s with existing bucket %s [reset-at: %s, reset-after:%ss, limit:%s, remaining:%s]",
                    compiled_route,
                    unknown_bucket_hash,
                    reset_at,
                    reset_after,
                    limit_header,
                    remaining_header,
                )
            else:
                _LOGGER.debug(
                    "remapping %s with new bucket %s [reset-at: %s, reset-after:%ss, limit:%s, remaining:%s]",
                    compiled_route,
                    real_bucket_hash,
                    reset_at,
                    reset_after,
                    limit_header,
                    remaining_header,
                )
                bucket = RESTBucket(UNKNOWN_HASH, compiled_route, self._global_ratelimit, self._max_rate_limit)
            bucket.resolve(real_bucket_hash, remaining_header, limit_header, reset_at, reset_after)
            self._real_hashes_to_buckets[real_bucket_hash] = bucket
            return
        bucket.update_rate_limit(remaining_header, limit_header, reset_at, reset_after)

    def throttle(self, retry_after: float) -> None:
        """Apply a global rate-limit throttle."""
        self._global_ratelimit.throttle(retry_after)
