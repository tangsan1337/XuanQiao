# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Discord snowflake identifiers and typing aliases."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "SearchableSnowflakeish",
    "SearchableSnowflakeishOr",
    "Snowflake",
    "Snowflakeish",
    "SnowflakeishIterable",
    "SnowflakeishOr",
    "SnowflakeishSequence",
    "Unique",
    "calculate_shard_id",
)

import abc
import datetime
import typing

from xuanqiao.internal import time
from xuanqiao.internal import typing_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import traits


@typing.final
class Snowflake(int):
    """Discord snowflake stored as an integer with timestamp/worker helpers."""

    __slots__: typing.Sequence[str] = ()

    @property
    def created_at(self) -> datetime.datetime:
        """UTC timestamp encoded in the upper 42 bits."""
        return time.discord_epoch_to_datetime(self >> 22)

    @property
    def internal_worker_id(self) -> int:
        """Discord worker ID encoded in bits 17..21."""
        return (self >> 17) & 0x1F

    @property
    def internal_process_id(self) -> int:
        """Discord process ID encoded in bits 12..16."""
        return (self >> 12) & 0x1F

    @property
    def increment(self) -> int:
        """Per-millisecond increment encoded in bits 0..11."""
        return self & 0xFFF

    @classmethod
    def from_datetime(cls, timestamp: datetime.datetime) -> Snowflake:
        """Create a snowflake whose timestamp part matches ``timestamp``."""
        return cls(time.datetime_to_discord_epoch(timestamp) << 22)

    @classmethod
    def min(cls) -> Snowflake:
        """Return the smallest representable snowflake value."""
        return cls(0)

    @classmethod
    def max(cls) -> Snowflake:
        """Return the largest signed 64-bit snowflake value."""
        return cls((1 << 63) - 1)

    @classmethod
    def from_data(cls, timestamp: datetime.datetime, worker_id: int, process_id: int, increment: int) -> Snowflake:
        """Build a snowflake from its timestamp, worker, process and increment parts."""
        return cls(
            (time.datetime_to_discord_epoch(timestamp) << 22)
            | ((worker_id & 0x1F) << 17)
            | ((process_id & 0x1F) << 12)
            | (increment & 0xFFF)
        )


class Unique(abc.ABC):
    """Mixin for models uniquely identified by a snowflake."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def id(self) -> Snowflake:
        """Unique snowflake identifier of this entity."""

    @property
    def created_at(self) -> datetime.datetime:
        """Creation timestamp derived from :attr:`id`."""
        return self.id.created_at

    @typing.final
    def __index__(self) -> int:
        return int(self.id)

    @typing.final
    def __int__(self) -> int:
        return int(self.id)

    @typing_extensions.override
    def __hash__(self) -> int:
        return hash(self.id)

    @typing_extensions.override
    def __eq__(self, other: object) -> bool:
        return type(other) is type(self) and self.id == other.id


def calculate_shard_id(app_or_count: traits.ShardAware | int, guild: SnowflakeishOr[guilds.PartialGuild]) -> int:
    """Return the zero-based shard index responsible for ``guild``."""
    shard_count = app_or_count if isinstance(app_or_count, int) else app_or_count.shard_count
    return (int(guild) >> 22) % shard_count


Snowflakeish = Snowflake | int
"""Any value accepted as a snowflake: a :class:`Snowflake` or an integer."""

SearchableSnowflakeish = Snowflakeish | datetime.datetime
"""Snowflake-like value or a ``datetime`` for history pagination."""

_T_co = typing.TypeVar("_T_co", covariant=True, bound=Unique)

SnowflakeishOr: typing.TypeAlias = _T_co | Snowflakeish
"""A model instance or its snowflake-like identifier."""

SearchableSnowflakeishOr: typing.TypeAlias = _T_co | SearchableSnowflakeish
"""A model instance, its identifier, or a ``datetime`` history cursor."""

SnowflakeishIterable = typing.Iterable[SnowflakeishOr[_T_co]]
"""Iterable of model instances or snowflake-like identifiers."""

SnowflakeishSequence = typing.Sequence[SnowflakeishOr[_T_co]]
"""Sequence of model instances or snowflake-like identifiers."""
