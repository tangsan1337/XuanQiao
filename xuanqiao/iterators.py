# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Asynchronous lazy iterators for paginated API results."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("All", "AttrComparator", "BufferedLazyIterator", "FlatLazyIterator", "LazyIterator")

import abc
import asyncio
import collections.abc
import inspect
import typing

from xuanqiao.internal import spel

if typing.TYPE_CHECKING:
    from _typeshed import SupportsRichComparison

ValueT = typing.TypeVar("ValueT")
"""Value yielded by a lazy iterator."""

AnotherValueT = typing.TypeVar("AnotherValueT")
"""Value yielded after a mapping or flattening operation."""


def _is_predicate_tuple(value: object) -> typing.TypeGuard[tuple[str, object]]:
    return isinstance(value, tuple)


class All(typing.Generic[ValueT]):
    """Combine predicates into one callable that requires every one to pass."""

    __slots__: typing.Sequence[str] = ("conditions",)

    def __init__(self, conditions: typing.Collection[typing.Callable[[ValueT], bool]]) -> None:
        self.conditions = conditions
        """The wrapped predicates."""

    def __bool__(self) -> bool:
        return bool(self.conditions)

    def __call__(self, item: ValueT) -> bool:
        return all(condition(item) for condition in self.conditions)

    def __invert__(self) -> typing.Callable[[ValueT], bool]:
        return lambda item: not self(item)

    def __or__(self, other: object) -> All[ValueT]:
        if not isinstance(other, All):
            msg = f"unsupported operand type(s) for |: {type(self).__name__!r} and {type(other).__name__!r}"
            raise TypeError(msg)
        return All((self, typing.cast("All[ValueT]", other)))


class AttrComparator(typing.Generic[ValueT]):
    """Compare an attribute (or method result) against an expected value."""

    __slots__: typing.Sequence[str] = ("attr_getter", "cast", "expected_value")

    def __init__(
        self, attr_name: str, expected_value: object, cast: typing.Callable[[object], object] | None = None
    ) -> None:
        self.expected_value: object = expected_value
        self.cast = cast
        self.attr_getter: spel.AttrGetter[ValueT, object] = spel.AttrGetter(attr_name)

    def __call__(self, item: ValueT) -> bool:
        attribute = self.attr_getter(item)
        actual = self.cast(attribute) if self.cast is not None else attribute
        return bool(actual == self.expected_value)


class LazyIterator(abc.ABC, typing.Generic[ValueT]):
    """Asynchronously fetched sequence supporting lazy transformations.

    Instances are both async iterators and awaitables. Awaiting an iterator
    collects all remaining values into a sequence; ``async for`` consumes
    values one by one and only triggers API calls as pages are needed.
    """

    __slots__: typing.Sequence[str] = ()

    def chunk(self, chunk_size: int) -> LazyIterator[typing.Sequence[ValueT]]:
        """Group values into sequences of up to ``chunk_size`` items."""
        return _ChunkedLazyIterator(self, chunk_size)

    def map(self, transformation: typing.Callable[[ValueT], AnotherValueT] | str) -> LazyIterator[AnotherValueT]:
        """Map each value through a callable or dotted attribute path."""
        transform: typing.Callable[[ValueT], AnotherValueT]
        if isinstance(transformation, str):
            transform = typing.cast("typing.Callable[[ValueT], AnotherValueT]", spel.AttrGetter(transformation))
        else:
            transform = transformation
        return _MappingLazyIterator(self, transform)

    async def for_each(self, consumer: typing.Callable[[ValueT], object]) -> None:
        """Invoke ``consumer`` for every value, awaiting awaitable results."""
        async for item in self:
            result = consumer(item)
            if inspect.isawaitable(result):
                await typing.cast("typing.Awaitable[object]", result)

    def filter(
        self, *predicates: tuple[str, object] | typing.Callable[[ValueT], bool], **attrs: object
    ) -> LazyIterator[ValueT]:
        """Keep only values matching every predicate."""
        conditions = self._map_predicates_and_attr_getters("filter", *predicates, **attrs)
        return _FilteredLazyIterator(self, conditions)

    def take_while(
        self, *predicates: tuple[str, object] | typing.Callable[[ValueT], bool], **attrs: object
    ) -> LazyIterator[ValueT]:
        """Yield values until a predicate stops matching."""
        conditions = self._map_predicates_and_attr_getters("take_while", *predicates, **attrs)
        return _TakeWhileLazyIterator(self, conditions)

    def take_until(
        self, *predicates: tuple[str, object] | typing.Callable[[ValueT], bool], **attrs: object
    ) -> LazyIterator[ValueT]:
        """Yield values until a predicate starts matching."""
        conditions = self._map_predicates_and_attr_getters("take_until", *predicates, **attrs)
        return _TakeWhileLazyIterator(self, ~conditions)

    def skip_while(
        self, *predicates: tuple[str, object] | typing.Callable[[ValueT], bool], **attrs: object
    ) -> LazyIterator[ValueT]:
        """Discard values while every predicate matches, then yield the rest."""
        conditions = self._map_predicates_and_attr_getters("skip_while", *predicates, **attrs)
        return _DropWhileLazyIterator(self, conditions)

    def skip_until(
        self, *predicates: tuple[str, object] | typing.Callable[[ValueT], bool], **attrs: object
    ) -> LazyIterator[ValueT]:
        """Discard values while no predicate matches, then yield the rest."""
        conditions = self._map_predicates_and_attr_getters("skip_until", *predicates, **attrs)
        return _DropWhileLazyIterator(self, ~conditions)

    def enumerate(self, *, start: int = 0) -> LazyIterator[tuple[int, ValueT]]:
        """Pair each value with an incrementing counter starting at ``start``."""
        return _EnumeratedLazyIterator(self, start=start)

    def limit(self, limit: int) -> LazyIterator[ValueT]:
        """Yield at most ``limit`` values."""
        return _LimitedLazyIterator(self, limit)

    def skip(self, number: int) -> LazyIterator[ValueT]:
        """Discard the first ``number`` values."""
        return _DropCountLazyIterator(self, number)

    async def next(self) -> ValueT:
        """Return the next value, raising :class:`LookupError` when exhausted."""
        try:
            return await self.__anext__()
        except StopAsyncIteration:
            msg = "No elements were found"
            raise LookupError(msg) from None

    async def last(self) -> ValueT:
        """Consume the iterator and return its final value."""
        return await self.reversed().next()

    def reversed(self) -> LazyIterator[ValueT]:
        """Iterate over the remaining values in reverse order."""
        return _ReversedLazyIterator(self)

    @typing.overload
    async def sort(self, *, key: None = None, reverse: bool = False) -> typing.Sequence[ValueT]: ...

    @typing.overload
    async def sort(
        self, *, key: typing.Callable[[ValueT], SupportsRichComparison], reverse: bool = False
    ) -> typing.Sequence[ValueT]: ...

    async def sort(
        self, *, key: typing.Callable[[ValueT], SupportsRichComparison] | None = None, reverse: bool = False
    ) -> typing.Sequence[ValueT]:
        """Collect all values and return them sorted."""
        values = await self
        if key is None:
            return sorted(values, reverse=reverse)  # type: ignore[type-var]
        return sorted(values, key=key, reverse=reverse)

    async def collect(
        self, collector: typing.Callable[[typing.Sequence[ValueT]], typing.Collection[ValueT]]
    ) -> typing.Collection[ValueT]:
        """Collect all values into the collection returned by ``collector``."""
        return collector(await self)

    async def count(self) -> int:
        """Consume the iterator and return the number of values."""
        total = 0
        async for _ in self:
            total += 1
        return total

    def flat_map(
        self,
        flattener: typing.Callable[[ValueT], typing.AsyncIterator[AnotherValueT] | typing.Iterable[AnotherValueT]]
        | spel.AttrGetter[ValueT, typing.AsyncIterator[AnotherValueT] | typing.Iterable[AnotherValueT]],
    ) -> LazyIterator[AnotherValueT]:
        """Map each value to an iterable/async iterable and flatten the results."""
        return _FlatMapLazyIterator(self, flattener)

    def flatten(self: LazyIterator[typing.Iterable[AnotherValueT]]) -> LazyIterator[AnotherValueT]:
        """Flatten an iterator whose values are iterables."""
        return self.flat_map(_identity)

    def awaiting(self, window_size: int = 10) -> LazyIterator[ValueT]:
        """Await batches of awaitable values with a bounded concurrency window.

        A ``window_size`` of zero or less awaits all remaining items together.
        """
        source = typing.cast("LazyIterator[typing.Awaitable[ValueT]]", self)
        return _AwaitingLazyIterator(source, window_size)

    @staticmethod
    def _map_predicates_and_attr_getters(
        alg_name: str, *predicates: str | tuple[str, object] | typing.Callable[[ValueT], bool], **attrs: object
    ) -> All[ValueT]:
        if not predicates and not attrs:
            msg = f"You should provide at least one predicate to {alg_name}()"
            raise TypeError(msg)

        conditions: list[typing.Callable[[ValueT], bool]] = []

        for predicate in predicates:
            if _is_predicate_tuple(predicate):
                name, value = predicate
                conditions.append(AttrComparator[ValueT](name, value))
            elif isinstance(predicate, str):
                conditions.append(AttrComparator[ValueT](predicate, True, bool))
            else:
                conditions.append(typing.cast("typing.Callable[[ValueT], bool]", predicate))

        for name, value in attrs.items():
            conditions.append(AttrComparator[ValueT](name, value))

        return All(conditions)

    @staticmethod
    def _complete() -> typing.NoReturn:
        msg = "No more items exist in this iterator. It has been exhausted."
        raise StopAsyncIteration(msg) from None

    def __aiter__(self) -> LazyIterator[ValueT]:
        return self

    def __iter__(self) -> LazyIterator[ValueT]:
        cls = type(self)
        msg = f"{cls.__module__}.{cls.__qualname__} is an async-only iterator, did you mean 'async for'?"
        raise TypeError(msg)

    async def _fetch_all(self) -> typing.Sequence[ValueT]:
        return [item async for item in self]

    def __await__(self) -> typing.Generator[object, None, typing.Sequence[ValueT]]:
        return self._fetch_all().__await__()

    @abc.abstractmethod
    async def __anext__(self) -> ValueT: ...

    if not typing.TYPE_CHECKING:

        def __next__(self) -> typing.NoReturn:
            cls = type(self)
            msg = f"{cls.__module__}.{cls.__qualname__} is async-only, did you mean 'async for' or `anext`?"
            raise TypeError(msg) from None


def _identity(value: ValueT) -> ValueT:
    return value


class BufferedLazyIterator(LazyIterator[ValueT], abc.ABC, typing.Generic[ValueT]):
    """Lazy iterator that deserializes one buffered page at a time."""

    __slots__: typing.Sequence[str] = ("_buffer",)

    def __init__(self) -> None:
        self._buffer: typing.Iterator[ValueT] | None = iter(())

    @abc.abstractmethod
    async def _next_chunk(self) -> typing.Iterator[ValueT] | None:
        """Return the next page iterator, or ``None`` when exhausted."""

    async def __anext__(self) -> ValueT:  # noqa: RET503 - _complete raises StopAsyncIteration
        try:
            if self._buffer is not None:
                return next(self._buffer)
        except StopIteration:
            self._buffer = await self._next_chunk()
            if self._buffer is not None:
                return next(self._buffer)

        self._complete()


class FlatLazyIterator(LazyIterator[ValueT], typing.Generic[ValueT]):
    """Lazy iterator backed by an in-memory iterable."""

    __slots__: typing.Sequence[str] = ("_iter",)

    def __init__(self, values: typing.Iterable[ValueT]) -> None:
        self._iter = iter(values)

    def __iter__(self) -> FlatLazyIterator[ValueT]:
        return self

    def __next__(self) -> ValueT:
        return next(self._iter)

    async def __anext__(self) -> ValueT:
        try:
            return next(self._iter)
        except StopIteration:
            self._complete()


class NOOPLazyIterator(LazyIterator[ValueT], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_iterator",)

    def __init__(self, iterator: typing.AsyncIterable[ValueT]) -> None:
        self._iterator = iterator.__aiter__()

    async def __anext__(self) -> ValueT:
        return await self._iterator.__anext__()


class _EnumeratedLazyIterator(LazyIterator[tuple[int, ValueT]], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_index", "_iterator")

    def __init__(self, iterator: LazyIterator[ValueT], *, start: int) -> None:
        self._index = start
        self._iterator = iterator

    async def __anext__(self) -> tuple[int, ValueT]:
        item = await self._iterator.__anext__()
        pair = (self._index, item)
        self._index += 1
        return pair


class _LimitedLazyIterator(LazyIterator[ValueT], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_count", "_iterator", "_limit")

    def __init__(self, iterator: LazyIterator[ValueT], limit: int) -> None:
        if limit <= 0:
            msg = "limit must be positive and non-zero"
            raise ValueError(msg)
        self._iterator = iterator
        self._count = 0
        self._limit = limit

    async def __anext__(self) -> ValueT:
        if self._count >= self._limit:
            self._complete()
        item = await self._iterator.__anext__()
        self._count += 1
        return item


class _DropCountLazyIterator(LazyIterator[ValueT], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_count", "_iterator", "_number")

    def __init__(self, iterator: LazyIterator[ValueT], number: int) -> None:
        if number <= 0:
            msg = "number must be positive and non-zero"
            raise ValueError(msg)
        self._iterator = iterator
        self._count = 0
        self._number = number

    async def __anext__(self) -> ValueT:
        while self._count < self._number:
            await self._iterator.__anext__()
            self._count += 1
        return await self._iterator.__anext__()


class _FilteredLazyIterator(LazyIterator[ValueT], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_iterator", "_predicate")

    def __init__(self, iterator: LazyIterator[ValueT], predicate: typing.Callable[[ValueT], bool]) -> None:
        self._iterator = iterator
        self._predicate = predicate

    async def __anext__(self) -> ValueT:  # noqa: RET503 - _complete raises StopAsyncIteration
        async for item in self._iterator:
            if self._predicate(item):
                return item
        self._complete()


class _ChunkedLazyIterator(LazyIterator[typing.Sequence[ValueT]], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_chunk_size", "_iterator")

    def __init__(self, iterator: LazyIterator[ValueT], chunk_size: int) -> None:
        self._iterator = iterator
        self._chunk_size = chunk_size

    async def __anext__(self) -> typing.Sequence[ValueT]:  # noqa: RET503 - _complete raises StopAsyncIteration
        chunk: list[ValueT] = []
        async for item in self._iterator:
            chunk.append(item)
            if len(chunk) == self._chunk_size:
                break
        if chunk:
            return chunk
        self._complete()


class _ReversedLazyIterator(LazyIterator[ValueT], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_buffer", "_origin")

    def __init__(self, iterator: LazyIterator[ValueT]) -> None:
        self._buffer: list[ValueT] = []
        self._origin: LazyIterator[ValueT] | None = iterator

    async def __anext__(self) -> ValueT:
        if self._origin is not None:
            self._buffer.extend(await self._origin)
            self._origin = None
        try:
            return self._buffer.pop()
        except IndexError:
            self._complete()


class _MappingLazyIterator(LazyIterator[ValueT], typing.Generic[AnotherValueT, ValueT]):
    __slots__: typing.Sequence[str] = ("_iterator", "_transformation")

    def __init__(
        self, iterator: LazyIterator[AnotherValueT], transformation: typing.Callable[[AnotherValueT], ValueT]
    ) -> None:
        self._iterator = iterator
        self._transformation = transformation

    async def __anext__(self) -> ValueT:
        return self._transformation(await self._iterator.__anext__())


class _TakeWhileLazyIterator(LazyIterator[ValueT], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_condition", "_iterator")

    def __init__(self, iterator: LazyIterator[ValueT], condition: typing.Callable[[ValueT], bool]) -> None:
        self._iterator = iterator
        self._condition = condition

    async def __anext__(self) -> ValueT:  # noqa: RET503 - _complete raises StopAsyncIteration
        item = await self._iterator.__anext__()
        if self._condition(item):
            return item
        self._complete()


class _DropWhileLazyIterator(LazyIterator[ValueT], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_condition", "_has_dropped", "_iterator")

    def __init__(self, iterator: LazyIterator[ValueT], condition: typing.Callable[[ValueT], bool]) -> None:
        self._iterator = iterator
        self._condition = condition
        self._has_dropped = False

    async def __anext__(self) -> ValueT:
        if not self._has_dropped:
            while not self._condition(item := await self._iterator.__anext__()):
                pass
            self._has_dropped = True
            return item
        return await self._iterator.__anext__()


_FlattenerResultT = typing.AsyncIterator[AnotherValueT] | typing.Iterable[AnotherValueT]
_FlattenerT = (
    spel.AttrGetter[ValueT, _FlattenerResultT[AnotherValueT]]
    | typing.Callable[[ValueT], _FlattenerResultT[AnotherValueT]]
)


class _FlatMapLazyIterator(LazyIterator[AnotherValueT], typing.Generic[ValueT, AnotherValueT]):
    __slots__: typing.Sequence[str] = ("_flattener", "_iterator", "_result_iterator")

    def __init__(self, iterator: LazyIterator[ValueT], flattener: _FlattenerT[ValueT, AnotherValueT]) -> None:
        self._iterator = iterator
        self._flattener = flattener
        self._result_iterator: typing.AsyncIterator[AnotherValueT] | None = None

    async def _generator(self) -> typing.AsyncIterator[AnotherValueT]:
        async for input_item in self._iterator:
            results = self._flattener(input_item)
            if isinstance(results, collections.abc.Iterable):
                for output_item in results:
                    yield output_item
            else:
                async for output_item in results:
                    yield output_item

    async def __anext__(self) -> AnotherValueT:
        if self._result_iterator is None:
            self._result_iterator = self._generator()
        return await self._result_iterator.__anext__()


class _AwaitingLazyIterator(LazyIterator[ValueT], typing.Generic[ValueT]):
    __slots__: typing.Sequence[str] = ("_buffer", "_iterator", "_window_size")

    def __init__(self, iterator: LazyIterator[typing.Awaitable[ValueT]], window_size: int) -> None:
        self._iterator = iterator
        self._window_size: float = float("inf") if window_size <= 0 else float(window_size)
        self._buffer: list[ValueT] = []

    async def __anext__(self) -> ValueT:
        if not self._buffer:
            coroutines: list[typing.Awaitable[ValueT]] = []

            try:
                while len(coroutines) < self._window_size:
                    coroutines.append(await self._iterator.__anext__())
            except StopAsyncIteration:
                pass

            if not coroutines:
                raise StopAsyncIteration

            results = await asyncio.gather(*coroutines)
            self._buffer.extend(typing.cast("typing.Sequence[ValueT]", results))

        return self._buffer.pop(0)
