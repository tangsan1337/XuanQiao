# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Small collection helpers used by caches and paginated models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "ExtendedMutableMapping",
    "FreezableDict",
    "KeyT",
    "LimitedCapacityCacheMap",
    "SnowflakeSet",
    "ValueT",
    "get_index_or_slice",
)

import abc
import array
import bisect
import itertools
import sys
import typing

from xuanqiao import snowflakes

if typing.TYPE_CHECKING:
    from typing import Self

    _SliceType = slice[int | None, int | None, int | None]
else:
    _SliceType = slice

KeyT = typing.TypeVar("KeyT", bound=typing.Hashable)
ValueT = typing.TypeVar("ValueT")
_DefaultT = typing.TypeVar("_DefaultT")
_MISSING: typing.Final[object] = object()

_LONG_LONG_UNSIGNED: typing.Final[str] = sys.intern("Q")


class ExtendedMutableMapping(typing.MutableMapping[KeyT, ValueT], abc.ABC):
    """Mutable mapping with efficient copy and freeze operations."""

    __slots__: typing.Sequence[str] = ()

    @abc.abstractmethod
    def copy(self) -> Self:
        """Return an independent copy, preserving removal policy."""

    @abc.abstractmethod
    def freeze(self) -> typing.MutableMapping[KeyT, ValueT]:
        """Return a plain mutable copy without removal policy."""


class FreezableDict(ExtendedMutableMapping[KeyT, ValueT]):
    """Dictionary-backed mapping that can be snapshotted."""

    __slots__: typing.Sequence[str] = ("_data",)

    def __init__(self, source: dict[KeyT, ValueT] | None = None, /) -> None:
        self._data: dict[KeyT, ValueT] = source if source is not None else {}

    def clear(self) -> None:
        self._data.clear()

    def copy(self) -> FreezableDict[KeyT, ValueT]:
        return FreezableDict(self._data.copy())

    def freeze(self) -> dict[KeyT, ValueT]:
        return self._data.copy()

    def __contains__(self, key: object) -> bool:
        return key in self._data

    def __delitem__(self, key: KeyT) -> None:
        del self._data[key]

    def __getitem__(self, key: KeyT) -> ValueT:
        return self._data[key]

    def __iter__(self) -> typing.Iterator[KeyT]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __setitem__(self, key: KeyT, value: ValueT) -> None:
        self._data[key] = value

    @typing.overload
    def get(self, key: KeyT, /) -> ValueT | None: ...

    @typing.overload
    def get(self, key: KeyT, default: ValueT, /) -> ValueT: ...

    @typing.overload
    def get(self, key: KeyT, default: _DefaultT, /) -> ValueT | _DefaultT: ...

    def get(self, key: KeyT, default: object = None, /) -> object:
        return self._data.get(key, default)

    @typing.overload
    def pop(self, key: KeyT, /) -> ValueT: ...

    @typing.overload
    def pop(self, key: KeyT, default: ValueT, /) -> ValueT: ...

    @typing.overload
    def pop(self, key: KeyT, default: _DefaultT, /) -> ValueT | _DefaultT: ...

    def pop(self, key: KeyT, default: object = _MISSING, /) -> object:
        if default is _MISSING:
            return self._data.pop(key)
        return self._data.pop(key, default)

    def keys(self) -> typing.KeysView[KeyT]:
        return self._data.keys()

    def values(self) -> typing.ValuesView[ValueT]:
        return self._data.values()

    def items(self) -> typing.ItemsView[KeyT, ValueT]:
        return self._data.items()


class LimitedCapacityCacheMap(ExtendedMutableMapping[KeyT, ValueT]):
    """Mapping that evicts the oldest insertion when over capacity."""

    __slots__: typing.Sequence[str] = ("_data", "_limit", "_on_expire")

    def __init__(
        self,
        source: dict[KeyT, ValueT] | None = None,
        /,
        *,
        limit: int,
        on_expire: typing.Callable[[ValueT], None] | None = None,
    ) -> None:
        self._data: dict[KeyT, ValueT] = source if source is not None else {}
        self._limit = limit
        self._on_expire = on_expire
        self._garbage_collect()

    def clear(self) -> None:
        self._data.clear()

    def copy(self) -> LimitedCapacityCacheMap[KeyT, ValueT]:
        return LimitedCapacityCacheMap(self._data.copy(), limit=self._limit, on_expire=self._on_expire)

    def freeze(self) -> dict[KeyT, ValueT]:
        return self._data.copy()

    def _garbage_collect(self) -> None:
        data = self._data
        on_expire = self._on_expire
        limit = self._limit
        while len(data) > limit:
            value = data.pop(next(iter(data)))
            if on_expire is not None:
                on_expire(value)

    def __contains__(self, key: object) -> bool:
        return key in self._data

    def __delitem__(self, key: KeyT) -> None:
        del self._data[key]

    def __getitem__(self, key: KeyT) -> ValueT:
        return self._data[key]

    def __iter__(self) -> typing.Iterator[KeyT]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __setitem__(self, key: KeyT, value: ValueT) -> None:
        data = self._data
        data[key] = value
        if len(data) > self._limit:
            self._garbage_collect()

    @typing.overload
    def get(self, key: KeyT, /) -> ValueT | None: ...

    @typing.overload
    def get(self, key: KeyT, default: ValueT, /) -> ValueT: ...

    @typing.overload
    def get(self, key: KeyT, default: _DefaultT, /) -> ValueT | _DefaultT: ...

    def get(self, key: KeyT, default: object = None, /) -> object:
        return self._data.get(key, default)

    @typing.overload
    def pop(self, key: KeyT, /) -> ValueT: ...

    @typing.overload
    def pop(self, key: KeyT, default: ValueT, /) -> ValueT: ...

    @typing.overload
    def pop(self, key: KeyT, default: _DefaultT, /) -> ValueT | _DefaultT: ...

    def pop(self, key: KeyT, default: object = _MISSING, /) -> object:
        if default is _MISSING:
            return self._data.pop(key)
        return self._data.pop(key, default)

    def keys(self) -> typing.KeysView[KeyT]:
        return self._data.keys()

    def values(self) -> typing.ValuesView[ValueT]:
        return self._data.values()

    def items(self) -> typing.ItemsView[KeyT, ValueT]:
        return self._data.items()


class SnowflakeSet(typing.MutableSet[snowflakes.Snowflake]):
    """Compact sorted set of snowflake IDs stored in a ``uint64`` array."""

    __slots__: typing.Sequence[str] = ("_ids",)

    def __init__(self, *ids: int) -> None:
        self._ids: array.array[int] = array.array(_LONG_LONG_UNSIGNED)
        if ids:
            self.add_all(ids)

    @staticmethod
    def _insert(ids: array.array[int], value: int) -> None:
        index = bisect.bisect_left(ids, value)
        if index == len(ids):
            ids.append(value)
        elif ids[index] != value:
            ids.insert(index, value)

    def add(self, value: int, /) -> None:
        """Insert a snowflake if it is not already present."""
        self._insert(self._ids, value)

    def add_all(self, values: typing.Iterable[int], /) -> None:
        """Insert every snowflake in ``values``."""
        if not values:
            return
        for value in values:
            self._insert(self._ids, value)

    def clear(self) -> None:
        """Remove all snowflakes."""
        self._ids = array.array(_LONG_LONG_UNSIGNED)

    def discard(self, value: int, /) -> None:
        """Remove ``value`` if present."""
        if not self._ids:
            return
        index = bisect.bisect_left(self._ids, value)
        if index < len(self._ids) and self._ids[index] == value:
            del self._ids[index]

    def __contains__(self, value: object) -> bool:
        if not isinstance(value, int):
            return False
        index = bisect.bisect_left(self._ids, value)
        return index < len(self._ids) and self._ids[index] == value

    def __iter__(self) -> typing.Iterator[snowflakes.Snowflake]:
        return map(snowflakes.Snowflake, self._ids)

    def __len__(self) -> int:
        return len(self._ids)

    def __repr__(self) -> str:
        return f"{type(self).__name__}({', '.join(map(repr, self._ids))})"

    def __sizeof__(self) -> int:
        return super().__sizeof__() + sys.getsizeof(self._ids)

    def __str__(self) -> str:
        return "{" + ", ".join(map(repr, self._ids)) + "}"


def get_index_or_slice(
    mapping: typing.Mapping[KeyT, ValueT], index_or_slice: int | _SliceType
) -> ValueT | typing.Sequence[ValueT]:
    """Index or slice a mapping's values while preserving insertion order."""
    if isinstance(index_or_slice, slice):
        return tuple(itertools.islice(mapping.values(), index_or_slice.start, index_or_slice.stop, index_or_slice.step))

    try:
        return next(itertools.islice(mapping.values(), index_or_slice, None))
    except StopIteration:
        raise IndexError(index_or_slice) from None
