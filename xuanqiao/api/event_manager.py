# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
# ruff: noqa: ASYNC109

"""Event manager and event stream protocols."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("EventManager", "EventStream")
import abc
import typing

import typing_extensions

from xuanqiao import iterators
from xuanqiao.events import base_events

if typing.TYPE_CHECKING:
    import asyncio
    import types
    from typing import Self

    from xuanqiao._typing_facade import data_binding
    from xuanqiao._typing_facade import gateway_shard

    PredicateT = typing.Callable[[base_events.EventT], bool]
    CallbackT = typing.Callable[[base_events.EventT], typing.Coroutine[object, object, None]]
    ConsumerT = typing.Callable[
        [gateway_shard.GatewayShard, data_binding.JSONObject], typing.Coroutine[object, object, None]
    ]


class EventStream(iterators.LazyIterator[base_events.EventT], abc.ABC):
    """EventStream protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @abc.abstractmethod
    def close(self) -> None:
        pass

    @abc.abstractmethod
    def open(self) -> None:
        pass

    @abc.abstractmethod
    @typing_extensions.override
    def filter(
        self, *predicates: tuple[str, object] | typing.Callable[[base_events.EventT], bool], **attrs: object
    ) -> Self:
        pass

    @abc.abstractmethod
    def __enter__(self) -> Self:
        raise NotImplementedError

    @abc.abstractmethod
    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None:
        raise NotImplementedError


class EventManager(abc.ABC):
    """EventManager protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @abc.abstractmethod
    def consume_raw_event(
        self, event_name: str, shard: gateway_shard.GatewayShard, payload: data_binding.JSONObject
    ) -> None:
        pass

    @typing.overload
    def dispatch(self, event: base_events.Event, *, return_tasks: typing.Literal[False] = False) -> None: ...

    @typing.overload
    def dispatch(
        self, event: base_events.Event, *, return_tasks: typing.Literal[True]
    ) -> asyncio.Future[list[None]]: ...

    @typing.overload
    def dispatch(
        self, event: base_events.Event, *, return_tasks: bool = False
    ) -> asyncio.Future[list[None]] | None: ...

    @abc.abstractmethod
    def dispatch(self, event: base_events.Event, *, return_tasks: bool = False) -> asyncio.Future[list[None]] | None:
        pass

    @abc.abstractmethod
    def subscribe(self, event_type: type[base_events.EventT], callback: CallbackT[base_events.EventT]) -> None:
        pass

    @abc.abstractmethod
    def unsubscribe(self, event_type: type[base_events.EventT], callback: CallbackT[base_events.EventT]) -> None:
        pass

    @abc.abstractmethod
    def get_listeners(
        self, event_type: type[base_events.EventT], /, *, polymorphic: bool = True
    ) -> typing.Collection[CallbackT[base_events.EventT]]:
        pass

    @abc.abstractmethod
    def listen(
        self, *event_types: type[base_events.EventT]
    ) -> typing.Callable[[CallbackT[base_events.EventT]], CallbackT[base_events.EventT]]:
        pass

    @abc.abstractmethod
    def stream(
        self, event_type: type[base_events.EventT], /, timeout: float | None, limit: int | None = None
    ) -> EventStream[base_events.EventT]:
        pass

    @abc.abstractmethod
    async def wait_for(
        self,
        event_type: type[base_events.EventT],
        /,
        timeout: float | None,
        predicate: PredicateT[base_events.EventT] | None = None,
    ) -> base_events.EventT:
        pass
