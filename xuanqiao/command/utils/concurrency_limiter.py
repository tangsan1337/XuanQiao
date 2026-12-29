# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: utils.concurrency_limiter."""

from __future__ import annotations

import asyncio
import contextlib
import types
import typing as t

from xuanqiao.command.abc.concurrency_limiting import ConcurrencyLimiterProto
from xuanqiao.command.context.base import Context
from xuanqiao.command.internal.types import ClientT

__all__ = (
    "CommandConcurrencyLimiter",
    "ConcurrencyLimiter",
    "channel_concurrency",
    "custom_concurrency",
    "global_concurrency",
    "guild_concurrency",
    "member_concurrency",
    "user_concurrency",
)
KeyT = t.TypeVar("KeyT")


class _BoundedSemaphore(asyncio.BoundedSemaphore):
    @property
    def value(self) -> int:
        return self._value


class _Bucket(t.Generic[KeyT]):
    """Handles the concurrency limiting of a single item. (E.g. a single user or a channel)."""

    __slots__ = ("_key", "_limiter", "_max_concurrent", "_semaphore")

    def __init__(self, key: str, max_concurrent: int, limiter: ConcurrencyLimiter[KeyT]) -> None:
        self._key = key
        self._max_concurrent = max_concurrent
        self._semaphore = _BoundedSemaphore(max_concurrent)
        self._limiter = limiter

    @property
    def key(self) -> str:
        """The key of the bucket."""
        return self._key

    @property
    def remaining(self) -> int:
        """The amount of requests remaining until the bucket is exhausted."""
        return self._semaphore.value

    @property
    def semaphore(self) -> _BoundedSemaphore:
        """The semaphore of the bucket."""
        return self._semaphore

    @classmethod
    def for_limiter(cls, key: str, limiter: ConcurrencyLimiter[KeyT]) -> _Bucket[KeyT]:
        """Create a new bucket for a ConcurrencyLimiter."""
        return cls(key=key, max_concurrent=limiter._capacity, limiter=limiter)

    @property
    def is_exhausted(self) -> bool:
        """Return a boolean determining if the bucket is exhausted."""
        return self._semaphore.locked()

    @property
    def is_stale(self) -> bool:
        """Return a boolean determining if the bucket is stale.
        If a bucket is stale, it is no longer in use and can be purged.
        """
        return self._semaphore.value == self._max_concurrent


class _ConcurrencyLimiterContextManager(t.Generic[KeyT]):
    __slots__ = ("_item", "_limiter")

    def __init__(self, limiter: ConcurrencyLimiter[KeyT], item: KeyT) -> None:
        self._limiter = limiter
        self._item = item

    async def __aenter__(self) -> None:
        await self._limiter.acquire(self._item)

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None:
        self._limiter.release(self._item)


class ConcurrencyLimiter(t.Generic[KeyT]):
    """A general purpose concurrency limiter.
    Accepts a key extraction function and allocates buckets for each unique key.

    Example:
    ```py
    limiter = xuanqiao.command.utils.ConcurrencyLimiter[int](
        capacity=5, get_key_with=lambda x: str(x)
    )

    async with limiter(69):
        print("69 is now being processed")
    ```

    !!! note
        For use with commands, see [`CommandConcurrencyLimiter`][xuanqiao.command.utils.concurrency_limiter.CommandConcurrencyLimiter].

    Parameters
    ----------
    capacity : int
        The maximum amount of concurrently running requests.
    get_key_with : t.Callable[[KeyT], str]
        A callable that returns a key for the concurrency limiter bucket.

    See Also
    --------
    - [`CommandConcurrencyLimiter`][xuanqiao.command.utils.concurrency_limiter.CommandConcurrencyLimiter]
    - [`guild_concurrency()`][xuanqiao.command.utils.concurrency_limiter.guild_concurrency]
    - [`channel_concurrency()`][xuanqiao.command.utils.concurrency_limiter.channel_concurrency]
    - [`user_concurrency()`][xuanqiao.command.utils.concurrency_limiter.user_concurrency]
    - [`member_concurrency()`][xuanqiao.command.utils.concurrency_limiter.member_concurrency]
    - [`custom_concurrency()`][xuanqiao.command.utils.concurrency_limiter.custom_concurrency]
    """

    __slots__: t.Sequence[str] = ("_buckets", "_capacity", "_get_key")

    def __init__(self, capacity: int, *, get_key_with: t.Callable[[KeyT], str]) -> None:
        self._capacity = capacity
        self._buckets: dict[str, _Bucket[KeyT]] = {}
        self._get_key = get_key_with

    def __call__(self, item: KeyT) -> _ConcurrencyLimiterContextManager[KeyT]:
        """Use the limiter as a context manager.

        This will acquire a concurrency slot for an item and release it when the context exits.

        Example:
        ```py
        limiter = xuanqiao.command.utils.ConcurrencyLimiter[str](5, lambda x: x)

        async with limiter("foo"):
            print("foo is now being processed")
        ```

        This is equivalent to:
        ```py
        limiter = xuanqiao.command.utils.ConcurrencyLimiter[str](5, lambda x: x)

        try:
            await limiter.acquire("foo")
            print("foo is now being processed")
        finally:
            await limiter.release("foo")
        ```
        """
        return _ConcurrencyLimiterContextManager(self, item)

    @property
    def limit(self) -> int:
        """The maximum amount of concurrently running requests."""
        return self._capacity

    async def acquire(self, item: KeyT) -> None:
        """Acquire a concurrency slot for an item.

        This will block until a slot is available.
        """
        key = self._get_key(item)
        bucket = self._buckets.setdefault(key, _Bucket(key=key, max_concurrent=self._capacity, limiter=self))
        await bucket.semaphore.acquire()

    def release(self, item: KeyT) -> None:
        """Release a concurrency slot for an item."""
        key = self._get_key(item)
        bucket = self._buckets.get(key)
        if bucket is None:
            msg = "Key not found in limiter"
            raise ValueError(msg)
        with contextlib.suppress(ValueError):
            bucket.semaphore.release()
        if bucket.is_stale:
            del self._buckets[key]

    def is_exhausted(self, item: KeyT) -> bool:
        """Return a boolean determining if the limiter is exhausted for an item."""
        key = self._get_key(item)
        bucket = self._buckets.get(key)
        if bucket is None:
            return False
        return bucket.is_exhausted


class CommandConcurrencyLimiter(ConcurrencyLimiter[Context[ClientT]], ConcurrencyLimiterProto[ClientT]):
    """A concurrency limiter specialized for use with `command` commands.
    This limiter only accepts `xuanqiao.command.context.Context` instances as keys.

    For a generic implementation that works with any key type,
    see [`ConcurrencyLimiter`][xuanqiao.command.utils.concurrency_limiter.ConcurrencyLimiter].

    Parameters
    ----------
    capacity : int
        The maximum amount of concurrently running command instances.
    get_key_with : t.Callable[[Context[ClientT]], str]
        A callable that returns a key for the concurrency limiter bucket.

    See Also
    --------
    - [`guild_concurrency()`][xuanqiao.command.utils.concurrency_limiter.guild_concurrency]
    - [`channel_concurrency()`][xuanqiao.command.utils.concurrency_limiter.channel_concurrency]
    - [`user_concurrency()`][xuanqiao.command.utils.concurrency_limiter.user_concurrency]
    - [`member_concurrency()`][xuanqiao.command.utils.concurrency_limiter.member_concurrency]
    - [`custom_concurrency()`][xuanqiao.command.utils.concurrency_limiter.custom_concurrency]
    """

    __slots__ = ()

    def __call__(self, item: Context[ClientT]) -> _ConcurrencyLimiterContextManager[Context[ClientT]]:
        """Use the limiter as a context manager.

        This will acquire a concurrency slot for an item and release it when the context exits.

        Example:
        ```py
        limiter = xuanqiao.command.utils.CommandConcurrencyLimiter(5, lambda ctx: str(ctx.guild_id)))

        async with limiter(ctx):
            print("ctx is now being processed")
        ```

        This is equivalent to:
        ```py
        limiter = xuanqiao.command.utils.CommandConcurrencyLimiter(5, lambda ctx: str(ctx.guild_id)))

        try:
            await limiter.acquire(ctx)
            print("ctx is now being processed")
        finally:
            await limiter.release(ctx)
        ```
        """
        return super().__call__(item)


def global_concurrency(limit: int) -> CommandConcurrencyLimiter[t.Any]:
    """Limit a command to a certain amount of concurrent instances globally.

    Parameters
    ----------
    limit : int
        The maximum amount of concurrently running command instances.

    Returns
    -------
    CommandConcurrencyLimiter[t.Any]
        A concurrency limiter for use with a command.

    Example
    --------
    ```py
    @command.with_concurrency_limit(command.global_concurrency(1))
    ```
    """
    return CommandConcurrencyLimiter(limit, get_key_with=lambda _: "amongus")


def guild_concurrency(limit: int) -> CommandConcurrencyLimiter[t.Any]:
    """Limit a command to a certain amount of concurrent instances per guild.

    Parameters
    ----------
    limit : int
        The maximum amount of concurrently running command instances.

    Returns
    -------
    CommandConcurrencyLimiter[t.Any]
        A concurrency limiter for use with a command.

    Example
    --------
    ```py
    @command.with_concurrency_limit(command.guild_concurrency(1))
    ```
    """
    return CommandConcurrencyLimiter(limit, get_key_with=lambda ctx: str(ctx.guild_id))


def channel_concurrency(limit: int) -> CommandConcurrencyLimiter[t.Any]:
    """Limit a command to a certain amount of concurrent instances per channel.

    Parameters
    ----------
    limit : int
        The maximum amount of concurrently running command instances.

    Returns
    -------
    CommandConcurrencyLimiter[t.Any]
        A concurrency limiter for use with a command.

    Example
    --------
    ```py
    @command.with_concurrency_limit(command.channel_concurrency(1))
    ```
    """
    return CommandConcurrencyLimiter(limit, get_key_with=lambda ctx: str(ctx.channel_id))


def user_concurrency(limit: int) -> CommandConcurrencyLimiter[t.Any]:
    """Limit a command to a certain amount of concurrent instances per user.

    Parameters
    ----------
    limit : int
        The maximum amount of concurrently running command instances.

    Returns
    -------
    CommandConcurrencyLimiter[t.Any]
        A concurrency limiter for use with a command.

    Example
    --------
    ```py
    @command.with_concurrency_limit(command.user_concurrency(1))
    ```
    """
    return CommandConcurrencyLimiter(limit, get_key_with=lambda ctx: str(ctx.author.id))


def member_concurrency(limit: int) -> CommandConcurrencyLimiter[t.Any]:
    """Limit a command to a certain amount of concurrent instances per member.

    Parameters
    ----------
    limit : int
        The maximum amount of concurrently running command instances.

    Returns
    -------
    CommandConcurrencyLimiter[t.Any]
        A concurrency limiter for use with a command.

    Example
    --------
    ```py
    @command.with_concurrency_limit(command.member_concurrency(1))
    ```
    """
    return CommandConcurrencyLimiter(limit, get_key_with=lambda ctx: f"{ctx.guild_id}:{ctx.author.id}")


def custom_concurrency(
    limit: int, get_key_with: t.Callable[[Context[ClientT]], str]
) -> CommandConcurrencyLimiter[t.Any]:
    """Limit a command to a certain amount of concurrent instances per custom key.

    Parameters
    ----------
    limit : int
        The maximum amount of concurrently running command instances.
    get_key_with : t.Callable[[Context[ClientT]], str]
        A callable that returns a key for the concurrency limiter bucket.

    Returns
    -------
    CommandConcurrencyLimiter[t.Any]
        A concurrency limiter for use with a command.

    Example
    --------
    ```py
    # This is identical to 'command.guild_concurrency(1)'
    @command.with_concurrency_limit(command.custom_concurrency(1, lambda ctx: str(ctx.guild_id)))
    ```
    """
    return CommandConcurrencyLimiter(limit, get_key_with=get_key_with)
