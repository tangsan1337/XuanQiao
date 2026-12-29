# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Timestamp parsing and conversion helpers."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "DISCORD_EPOCH",
    "Intervalish",
    "datetime_to_discord_epoch",
    "discord_epoch_to_datetime",
    "local_datetime",
    "time",
    "time_ns",
    "timespan_to_int",
    "unix_epoch_to_datetime",
    "utc_datetime",
    "uuid",
)

import datetime
import time as time_
import typing
import uuid as uuid_

if typing.TYPE_CHECKING:

    class _Ciso8601Module(typing.Protocol):
        def parse_rfc3339(self, value: str) -> datetime.datetime: ...


Intervalish = int | float | datetime.timedelta
"""A duration in seconds or as a timedelta."""

DISCORD_EPOCH: typing.Final[datetime.timedelta] = datetime.timedelta(seconds=1_420_070_400)
"""Seconds between the UNIX epoch and the Discord epoch (2015-01-01 UTC)."""


def slow_iso8601_datetime_string_to_datetime(datetime_str: str) -> datetime.datetime:
    """Parse an ISO-8601 timestamp, accepting a trailing ``Z`` as UTC."""
    if datetime_str.endswith(("Z", "z")):
        return datetime.datetime.fromisoformat(datetime_str[:-1] + "+00:00")  # noqa: FURB162
    return datetime.datetime.fromisoformat(datetime_str)


fast_iso8601_datetime_string_to_datetime: typing.Callable[[str], datetime.datetime] | None
try:
    import ciso8601  # type: ignore[import-not-found]

    fast_iso8601_datetime_string_to_datetime = typing.cast("_Ciso8601Module", ciso8601).parse_rfc3339
except ModuleNotFoundError:
    fast_iso8601_datetime_string_to_datetime = None

iso8601_datetime_string_to_datetime: typing.Callable[[str], datetime.datetime] = (
    fast_iso8601_datetime_string_to_datetime or slow_iso8601_datetime_string_to_datetime
)


def discord_epoch_to_datetime(epoch: int, /) -> datetime.datetime:
    """Convert milliseconds since the Discord epoch to a UTC datetime."""
    return datetime.datetime.fromtimestamp(epoch / 1_000, datetime.UTC) + DISCORD_EPOCH


def datetime_to_discord_epoch(timestamp: datetime.datetime) -> int:
    """Convert a datetime to milliseconds since the Discord epoch."""
    return int((timestamp - DISCORD_EPOCH).timestamp() * 1_000)


def unix_epoch_to_datetime(epoch: float, /, *, is_millis: bool = True) -> datetime.datetime:
    """Convert a UNIX timestamp to UTC, clamping out-of-range values."""
    try:
        divisor = 1_000 if is_millis else 1
        return datetime.datetime.fromtimestamp(epoch / divisor, datetime.UTC)
    except (OSError, OverflowError, ValueError):
        if epoch > 0:
            return datetime.datetime.max.replace(tzinfo=datetime.UTC)
        return datetime.datetime.min.replace(tzinfo=datetime.UTC)


def timespan_to_int(value: Intervalish, /) -> int:
    """Convert a non-negative duration to whole seconds."""
    if isinstance(value, datetime.timedelta):
        value = value.total_seconds()
    return int(max(0, value))


def local_datetime() -> datetime.datetime:
    """Return the current datetime converted to the system timezone."""
    return utc_datetime().astimezone()


def utc_datetime() -> datetime.datetime:
    """Return the current UTC datetime."""
    return datetime.datetime.now(tz=datetime.UTC)


time = time_.time
"""Current UNIX epoch time in seconds."""

time_ns = time_.time_ns
"""Current UNIX epoch time in nanoseconds."""


def uuid() -> str:
    """Generate a unique hexadecimal UUID using nanosecond time."""
    return uuid_.uuid1(None, time_ns()).hex
