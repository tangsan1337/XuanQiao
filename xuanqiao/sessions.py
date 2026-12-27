# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Gateway session metadata returned by Discord."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("GatewayBotInfo", "SessionStartLimit")

import dataclasses
import typing

from xuanqiao.internal import time

if typing.TYPE_CHECKING:
    import datetime


@dataclasses.dataclass(kw_only=True)
class SessionStartLimit:
    """Information about the gateway IDENTIFY session start limit."""

    total: int
    """Total session starts allowed in the rolling window."""

    remaining: int
    """Session starts still available."""

    reset_after: datetime.timedelta
    """Time until :attr:`remaining` resets to :attr:`total`."""

    max_concurrency: int
    """Number of shards that may identify concurrently per 5-second window."""

    _created_at: datetime.datetime = dataclasses.field(default_factory=time.local_datetime, init=False, repr=False)

    @property
    def used(self) -> int:
        """How many session starts have already been consumed."""
        return self.total - self.remaining

    @property
    def reset_at(self) -> datetime.datetime:
        """Approximate local datetime at which the IDENTIFY limit resets."""
        return self._created_at + self.reset_after


@dataclasses.dataclass(kw_only=True)
class GatewayBotInfo:
    """Gateway connection details for the current bot."""

    url: str
    """WebSocket URL to connect to."""

    shard_count: int
    """Recommended number of shards."""

    session_start_limit: SessionStartLimit
    """Current IDENTIFY session start limit information."""
