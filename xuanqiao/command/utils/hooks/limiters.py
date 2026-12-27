# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: utils.hooks.limiters."""

from __future__ import annotations

import typing as t

from xuanqiao.command.abc.limiter import LimiterProto
from xuanqiao.command.context.base import Context
from xuanqiao.command.errors import UnderCooldownError
from xuanqiao.command.internal.types import ClientT
from xuanqiao.command.utils.ratelimiter import RateLimiter
from xuanqiao.command.utils.ratelimiter import RateLimiterExhaustedError

__all__ = (
    "LimiterHook",
    "channel_limiter",
    "custom_limiter",
    "global_limiter",
    "guild_limiter",
    "member_limiter",
    "user_limiter",
)


class LimiterHook(RateLimiter[Context[ClientT]], LimiterProto[ClientT]):
    """The default implementation of a ratelimiter that can be used as a hook.

    Parameters
    ----------
    period : float
        The period, in seconds, after which the bucket resets.
    limit : int
        The amount of requests allowed in a bucket.
    get_key_with : t.Callable[[Context[t.Any]], str]
        A callable that returns a key for the ratelimiter bucket.

    See Also
    --------
    - [`global_limiter`][xuanqiao.command.utils.hooks.limiters.global_limiter]
    - [`guild_limiter`][xuanqiao.command.utils.hooks.limiters.guild_limiter]
    - [`channel_limiter`][xuanqiao.command.utils.hooks.limiters.channel_limiter]
    - [`user_limiter`][xuanqiao.command.utils.hooks.limiters.user_limiter]
    - [`member_limiter`][xuanqiao.command.utils.hooks.limiters.member_limiter]
    - [`custom_limiter`][xuanqiao.command.utils.hooks.limiters.custom_limiter]
    """

    async def acquire(self, ctx: Context[ClientT], /, *, wait: bool = True) -> None:
        """Acquire a bucket, block execution if ratelimited and wait is True.

        Parameters
        ----------
        ctx : Context[t.Any]
            The context to evaluate the ratelimit under.
        wait : bool
            Determines if this call should block in
            case of hitting a ratelimit.

        Raises
        ------
        UnderCooldownError
            If the ratelimiter is ratelimited and wait is False.
        """
        try:
            return await super().acquire(ctx, wait=wait)
        except RateLimiterExhaustedError as exc:
            raise UnderCooldownError(
                self, exc.retry_after, f"Command is under cooldown for '{exc.retry_after}' seconds."
            ) from exc


def global_limiter(period: float, limit: int) -> LimiterHook[t.Any]:
    """Create a global ratelimiter.

    This ratelimiter is shared across all invocation contexts.

    Parameters
    ----------
    period : float
        The period, in seconds, after which the bucket resets.
    limit : int
        The amount of requests allowed in a bucket.

    Raises
    ------
    RateLimiterExhaustedError
        If the limiter is exhausted.

    Example
    --------
    ```py
    @command.with_hook(command.global_limiter(5.0, 1))
    ```
    """
    return LimiterHook(period, limit, get_key_with=lambda _: "amongus")


def guild_limiter(period: float, limit: int) -> LimiterHook[t.Any]:
    """Create a guild ratelimiter.

    This ratelimiter is shared across all contexts in a guild.

    Parameters
    ----------
    period : float
        The period, in seconds, after which the bucket resets.
    limit : int
        The amount of requests allowed in a bucket.

    Raises
    ------
    RateLimiterExhaustedError
        If the limiter is exhausted.

    Example
    --------
    ```py
    @command.with_hook(command.guild_limiter(5.0, 1))
    ```
    """
    return LimiterHook(period, limit, get_key_with=lambda ctx: str(ctx.guild_id))


def channel_limiter(period: float, limit: int) -> LimiterHook[t.Any]:
    """Create a channel ratelimiter.

    This ratelimiter is shared across all contexts in a channel.

    Parameters
    ----------
    period : float
        The period, in seconds, after which the bucket resets.
    limit : int
        The amount of requests allowed in a bucket.

    Raises
    ------
    RateLimiterExhaustedError
        If the limiter is exhausted.

    Example
    --------
    ```py
    @command.with_hook(command.channel_limiter(5.0, 1))
    ```
    """
    return LimiterHook(period, limit, get_key_with=lambda ctx: str(ctx.channel_id))


def user_limiter(period: float, limit: int) -> LimiterHook[t.Any]:
    """Create a user ratelimiter.

    This ratelimiter is shared across all contexts by a user.

    Parameters
    ----------
    period : float
        The period, in seconds, after which the bucket resets.
    limit : int
        The amount of requests allowed in a bucket.

    Raises
    ------
    RateLimiterExhaustedError
        If the limiter is exhausted.

    Example
    --------
    ```py
    @command.with_hook(command.user_limiter(5.0, 1))
    ```
    """
    return LimiterHook(period, limit, get_key_with=lambda ctx: str(ctx.author.id))


def member_limiter(period: float, limit: int) -> LimiterHook[t.Any]:
    """Create a member ratelimiter.

    This ratelimiter is shared across all contexts by a member in a guild.
    The same user in a different guild will be assigned a different bucket.

    Parameters
    ----------
    period : float
        The period, in seconds, after which the bucket resets.
    limit : int
        The amount of requests allowed in a bucket.

    Raises
    ------
    RateLimiterExhaustedError
        If the limiter is exhausted.

    Example
    --------
    ```py
    @command.with_hook(command.member_limiter(5.0, 1))
    ```
    """
    return LimiterHook(period, limit, get_key_with=lambda ctx: f"{ctx.author.id}:{ctx.guild_id}")


def custom_limiter(period: float, limit: int, get_key_with: t.Callable[[Context[t.Any]], str]) -> LimiterHook[t.Any]:
    """Create a ratelimiter with a custom key extraction function.

    Parameters
    ----------
    period : float
        The period, in seconds, after which the bucket resets.
    limit : int
        The amount of requests allowed in a bucket.
    get_key_with : t.Callable[[Context[t.Any]], str]
        A callable that returns a key for the ratelimiter bucket. This key is used to identify the bucket.
        For instance, to create a ratelimiter that is shared across all contexts in a guild,
        you would use `lambda ctx: str(ctx.guild_id)`.

    Raises
    ------
    RateLimiterExhaustedError
        If the limiter is exhausted.

    Example
    --------
    ```py
    # This is identical to 'command.guild_limiter(5.0, 1)'
    @command.with_hook(command.custom_limiter(5.0, 1, lambda ctx: str(ctx.guild_id)))
    ```
    """
    return LimiterHook(period, limit, get_key_with=get_key_with)
