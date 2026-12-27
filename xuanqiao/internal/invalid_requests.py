# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Tracking of invalid HTTP requests to avoid Discord's invalid-request ban."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("INVALID_REQUEST_STATUSES", "InvalidRequestTracker")

import collections
import time
import typing

from xuanqiao import errors

if typing.TYPE_CHECKING:
    from collections.abc import Callable

INVALID_REQUEST_STATUSES: typing.Final[frozenset[int]] = frozenset({401, 403, 429})
"""Status codes Discord counts towards the invalid-request ban."""


class InvalidRequestTracker:
    """Track 401/403/429 responses in a rolling window.

    Discord bans an IP after 10,000 invalid requests in 10 minutes. The tracker
    keeps a margin below that limit and exposes a hard stop after a rejected
    token so no more invalid requests are sent.
    """

    __slots__ = ("_clock", "_events", "_limit", "_token_revoked", "_window")

    def __init__(self, *, limit: int = 9_500, window: float = 600.0, clock: Callable[[], float] | None = None) -> None:
        if limit <= 0:
            msg = "'limit' must be positive"
            raise ValueError(msg)
        if window <= 0:
            msg = "'window' must be positive"
            raise ValueError(msg)

        self._limit = limit
        self._window = window
        self._clock: Callable[[], float] = time.monotonic if clock is None else clock
        self._events: collections.deque[float] = collections.deque()
        self._token_revoked = False

    @property
    def limit(self) -> int:
        """Maximum number of invalid requests allowed in the rolling window."""
        return self._limit

    @property
    def window(self) -> float:
        """Length of the rolling window in seconds."""
        return self._window

    @property
    def token_revoked(self) -> bool:
        """Whether a rejected token has been latched."""
        return self._token_revoked

    @property
    def count(self) -> int:
        """Number of invalid requests currently inside the rolling window."""
        self._prune()
        return len(self._events)

    @property
    def retry_after(self) -> float:
        """Seconds until the oldest invalid request leaves the window."""
        now = self._clock()
        self._prune(now)
        if not self._events:
            return 0.0
        return max(0.0, self._events[0] + self._window - now)

    def check(self) -> None:
        """Raise if the client must stop sending requests."""
        if self._token_revoked:
            msg = (
                "The bot token was rejected with HTTP 401; further REST requests are disabled. "
                "Restart the client with a valid token."
            )
            raise errors.TokenRevokedError(msg)

        count = self.count
        if count >= self._limit:
            retry_after = self.retry_after
            msg = (
                f"Refusing to send another REST request: {count} invalid requests (401/403/429) "
                f"in the last {self._window:.0f}s reached the configured limit of {self._limit}. "
                f"Wait {retry_after:.1f}s before retrying."
            )
            raise errors.InvalidRequestLimitError(
                msg, count=count, limit=self._limit, window=self._window, retry_after=retry_after
            )

    def record(self, status: int, *, token_revoked: bool = False) -> None:
        """Record a response status and optionally latch a revoked token."""
        if status in INVALID_REQUEST_STATUSES:
            now = self._clock()
            self._prune(now)
            self._events.append(now)

        if token_revoked:
            self._token_revoked = True

    def reset(self) -> None:
        """Clear tracked events and the revoked-token latch."""
        self._events.clear()
        self._token_revoked = False

    def _prune(self, now: float | None = None) -> None:
        current = self._clock() if now is None else now
        cutoff = current - self._window
        while self._events and self._events[0] <= cutoff:
            self._events.popleft()
