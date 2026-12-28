# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Base event manager, event stream and consumer dispatch helpers."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("EventManagerBase", "EventStream", "filtered")

import asyncio
import inspect
import itertools
import logging
import types
import typing
import warnings
import weakref

import attrs
import typing_extensions

from xuanqiao import errors
from xuanqiao import iterators
from xuanqiao import observability
from xuanqiao.api import config
from xuanqiao.api import event_manager as event_manager_
from xuanqiao.events import base_events
from xuanqiao.events import shard_events
from xuanqiao.internal import fast_protocol
from xuanqiao.internal import ux

if typing.TYPE_CHECKING:
    from typing import Self

    from xuanqiao import intents as intents_
    from xuanqiao.api import event_factory as event_factory_
    from xuanqiao.api import shard as gateway_shard
    from xuanqiao.internal import data_binding

    _ConsumerT = typing.Callable[[gateway_shard.GatewayShard, data_binding.JSONObject], None]
    _ListenerMapT = dict[type[base_events.EventT], list[event_manager_.CallbackT[base_events.EventT]]]
    _WaiterT = tuple[event_manager_.PredicateT[base_events.EventT] | None, "asyncio.Future[base_events.EventT]"]
    _WaiterMapT = dict[type[base_events.EventT], set[_WaiterT[base_events.EventT]]]
    _EventManagerBaseT = typing.TypeVar("_EventManagerBaseT", bound="EventManagerBase")
    _UnboundMethodT = typing.Callable[[_EventManagerBaseT, gateway_shard.GatewayShard, data_binding.JSONObject], None]

_UNIONS = frozenset((typing.Union, types.UnionType))
_LOGGER: typing.Final[logging.Logger] = logging.getLogger("xuanqiao.event_manager")


@typing.runtime_checkable
class _FilteredMethodT(fast_protocol.FastProtocolChecking, typing.Protocol):
    __slots__: typing.Sequence[str] = ()

    def __call__(self, shard: gateway_shard.GatewayShard, payload: data_binding.JSONObject) -> None: ...

    @property
    def __cache_components__(self) -> config.CacheComponents: ...

    @property
    def __events_bitmask__(self) -> int: ...


def _generate_weak_listener(
    reference: weakref.WeakMethod[typing.Callable[[base_events.EventT], typing.Coroutine[object, object, None]]],
) -> typing.Callable[[base_events.EventT], typing.Coroutine[object, object, None]]:
    async def call_weak_method(event: base_events.EventT) -> None:
        method = reference()
        if method is None:
            msg = "dead weak referenced subscriber method cannot be executed, try actually closing your event streamers"
            raise TypeError(msg)
        await method(event)

    return call_weak_method


class EventStream(event_manager_.EventStream[base_events.EventT]):
    """Async stream collecting matching events while subscribed."""

    __slots__: typing.Sequence[str] = (
        "__weakref__",
        "_active",
        "_event",
        "_event_manager",
        "_event_type",
        "_filters",
        "_limit",
        "_queue",
        "_registered_listener",
        "_timeout",
    )
    __weakref__: weakref.ref[EventStream[base_events.EventT]] | None

    def __init__(
        self,
        event_manager: event_manager_.EventManager,
        event_type: type[base_events.EventT],
        *,
        timeout: float | None,
        limit: int | None = None,
    ) -> None:
        self._active = False
        self._event: asyncio.Event | None = None
        self._event_manager = event_manager
        self._event_type = event_type
        self._filters: iterators.All[base_events.EventT] = iterators.All(())
        self._limit = limit
        self._queue: list[base_events.EventT] = []
        self._registered_listener: (
            typing.Callable[[base_events.EventT], typing.Coroutine[object, object, None]] | None
        ) = None
        self._timeout = timeout

    @typing_extensions.override
    def __enter__(self) -> Self:
        self.open()
        return self

    @typing_extensions.override
    def __exit__(
        self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None:
        self.close()

    @typing_extensions.override
    async def __anext__(self) -> base_events.EventT:
        if not self._active:
            msg = "stream must be started with before entering it"
            raise TypeError(msg)
        while not self._queue:
            if not self._event:
                self._event = asyncio.Event()
            try:
                async with asyncio.timeout(self._timeout):
                    await self._event.wait()
            except TimeoutError:
                raise StopAsyncIteration from None
            self._event.clear()
        return self._queue.pop(0)

    @typing_extensions.override
    def __await__(self) -> typing.Generator[None, None, typing.Sequence[base_events.EventT]]:
        return self._await_all().__await__()

    def __del__(self) -> None:
        if self._active:
            _LOGGER.warning("active %r streamer fell out of scope before being closed", self._event_type.__name__)
            self.close()

    async def _await_all(self) -> typing.Sequence[base_events.EventT]:
        self.open()
        result = [event async for event in self]
        self.close()
        return result

    async def _listener(self, event: base_events.EventT) -> None:
        if not self._filters(event) or (self._limit is not None and len(self._queue) >= self._limit):
            return
        self._queue.append(event)
        if self._event:
            self._event.set()

    @typing_extensions.override
    def close(self) -> None:
        if self._active and self._registered_listener is not None:
            try:
                self._event_manager.unsubscribe(self._event_type, self._registered_listener)
            except ValueError:
                pass
            self._registered_listener = None
        self._active = False

    @typing_extensions.override
    def filter(
        self, *predicates: tuple[str, object] | typing.Callable[[base_events.EventT], bool], **attrs: object
    ) -> Self:
        filter_ = self._map_predicates_and_attr_getters("filter", *predicates, **attrs)
        if self._active:
            self._queue = [entry for entry in self._queue if filter_(entry)]
        self._filters |= filter_
        return self

    @typing_extensions.override
    def open(self) -> None:
        if not self._active:
            reference = typing.cast(
                "weakref.WeakMethod[typing.Callable[[base_events.EventT], typing.Coroutine[object, object, None]]]",
                weakref.WeakMethod(self._listener),
            )
            listener = _generate_weak_listener(reference)
            self._registered_listener = listener
            self._event_manager.subscribe(self._event_type, listener)
            self._active = True


def _assert_is_listener(parameters: typing.Iterator[inspect.Parameter], /) -> None:
    if next(parameters, None) is None:
        msg = "Event listener must have one positional argument for the event object."
        raise TypeError(msg)
    if any(param.default is inspect.Parameter.empty for param in parameters):
        msg = "Only the first argument for a listener can be required, the event argument."
        raise TypeError(msg)


def filtered(
    event_types: type[base_events.Event] | typing.Sequence[type[base_events.Event]],
    cache_components: config.CacheComponents = config.CacheComponents.NONE,
    /,
) -> typing.Callable[[_UnboundMethodT[_EventManagerBaseT]], _UnboundMethodT[_EventManagerBaseT]]:
    """Mark a raw event consumer with its event bitmask and cache opt-in."""
    if isinstance(event_types, typing.Sequence):
        event_types = tuple(dict.fromkeys(itertools.chain.from_iterable(e.dispatches() for e in event_types)))
    else:
        event_types = event_types.dispatches()
    bitmask = 0
    for event_type in event_types:
        bitmask |= event_type.bitmask()

    def decorator(method: _UnboundMethodT[_EventManagerBaseT], /) -> _UnboundMethodT[_EventManagerBaseT]:
        setattr(method, "__cache_components__", cache_components)  # noqa: B010
        setattr(method, "__events_bitmask__", bitmask)  # noqa: B010
        assert isinstance(method, _FilteredMethodT), "Incorrect attribute(s) set for a filtered method"
        return method

    return decorator


@attrs.define(weakref_slot=False)
class _Consumer:
    callback: _ConsumerT = attrs.field(hash=True)
    events_bitmask: int = attrs.field()
    is_caching: bool = attrs.field()
    listener_group_count: int = attrs.field(init=False, default=0)
    waiter_group_count: int = attrs.field(init=False, default=0)

    @property
    def is_enabled(self) -> bool:
        return self.is_caching or self.listener_group_count > 0 or self.waiter_group_count > 0


class EventManagerBase(event_manager_.EventManager):
    """Common listener, waiter, stream and raw consumer management."""

    __slots__: typing.Sequence[str] = (
        "_consumers",
        "_dispatched_tasks",
        "_event_delay_monitor",
        "_event_factory",
        "_event_label_keys",
        "_events_counter",
        "_intents",
        "_listeners",
        "_metrics",
        "_waiters",
    )

    def __init__(
        self,
        event_factory: event_factory_.EventFactory,
        intents: intents_.Intents,
        *,
        cache_components: config.CacheComponents = config.CacheComponents.NONE,
        event_delay_threshold: float = 5.0,
        metrics: observability.MetricsRegistry | None = None,
    ) -> None:
        self._consumers: dict[str, _Consumer] = {}
        self._event_factory = event_factory
        self._intents = intents
        self._listeners: _ListenerMapT[base_events.Event] = {}
        self._waiters: _WaiterMapT[base_events.Event] = {}
        self._dispatched_tasks: set[asyncio.Task[None]] = set()
        self._metrics = metrics
        self._events_counter = (
            metrics.counter(
                "xuanqiao_gateway_events_total",
                "Total raw gateway events consumed, by event name",
                label_names=("event",),
            )
            if metrics is not None
            else None
        )
        self._event_label_keys: dict[str, tuple[tuple[str, str], ...]] = {}
        self._event_delay_monitor = observability.EventDelayMonitor(metrics, threshold=event_delay_threshold)
        for name, member in inspect.getmembers(self):
            if name.startswith("on_"):
                event_name = name[3:]
                if isinstance(member, _FilteredMethodT):
                    caching = member.__cache_components__ & cache_components != 0
                    self._consumers[event_name] = _Consumer(member, member.__events_bitmask__, caching)
                else:
                    self._consumers[event_name] = _Consumer(member, -1, cache_components != cache_components.NONE)

    def _increment_listener_group_count(
        self, event_type: type[base_events.Event], count: typing.Literal[-1, 1]
    ) -> None:
        event_bitmask = event_type.bitmask()
        for consumer in self._consumers.values():
            if consumer.events_bitmask & event_bitmask == event_bitmask:
                consumer.listener_group_count += count

    def _increment_waiter_group_count(self, event_type: type[base_events.Event], count: typing.Literal[-1, 1]) -> None:
        event_bitmask = event_type.bitmask()
        for consumer in self._consumers.values():
            if consumer.events_bitmask & event_bitmask == event_bitmask:
                consumer.waiter_group_count += count

    def _enabled_for_event(self, event_type: type[base_events.Event], /) -> bool:
        listeners = self._listeners
        waiters = self._waiters
        for cls in event_type.dispatches():
            if cls in listeners or cls in waiters:
                return True
        return False

    def _check_event(self, event_type: type[object], nested: int) -> None:
        if (origin_type := typing.get_origin(event_type)) is not None:
            event_type = origin_type
        try:
            is_event = issubclass(event_type, base_events.Event)
        except TypeError:
            is_event = False
        if not is_event:
            msg = "'event_type' is a non-Event type"
            raise TypeError(msg)
        event_type = typing.cast("type[base_events.Event]", event_type)
        expected_intent_groups = base_events.get_required_intents_for(event_type)
        if expected_intent_groups:
            for expected_intent_group in expected_intent_groups:
                if self._intents & expected_intent_group == expected_intent_group:
                    break
            else:
                expected_intents_str = ", ".join(map(str, expected_intent_groups))
                warnings.warn(
                    f"You have tried to listen to {event_type.__name__}, but this will only ever be "
                    f"triggered if you enable one of the following intents: {expected_intents_str}.",
                    category=errors.MissingIntentWarning,
                    stacklevel=nested + 3,
                )

    @typing_extensions.override
    def consume_raw_event(
        self, event_name: str, shard: gateway_shard.GatewayShard, payload: data_binding.JSONObject
    ) -> None:
        events_counter = self._events_counter
        if events_counter is not None:
            key = self._event_label_keys.get(event_name)
            if key is None:
                key = ((events_counter.label_names[0], event_name),)
                self._event_label_keys[event_name] = key
            events_counter.inc_key(key)
        if self._enabled_for_event(shard_events.ShardPayloadEvent):
            payload_event = self._event_factory.deserialize_shard_payload_event(shard, payload, name=event_name)
            self.dispatch(payload_event)
        consumer = self._consumers[event_name.lower()]
        if not consumer.is_enabled:
            name = consumer.callback.__name__
            _LOGGER.log(
                ux.TRACE, "Skipping raw dispatch for %s due to lack of any registered listeners or cache need", name
            )
            return
        try:
            consumer.callback(shard, payload)
        except errors.UnrecognisedEntityError:
            _LOGGER.debug("Event referenced an unrecognised entity, discarding")
        except Exception as exc:  # noqa: BLE001
            asyncio.get_running_loop().call_exception_handler(
                {
                    "message": "Exception occurred in raw event dispatch conduit",
                    "payload": payload,
                    "exception": exc,
                    "task": asyncio.current_task(),
                }
            )

    @typing_extensions.override
    def subscribe(
        self,
        event_type: type[base_events.EventT],
        callback: event_manager_.CallbackT[base_events.EventT],
        *,
        _nested: int = 0,
    ) -> None:
        if not (
            inspect.iscoroutinefunction(callback) or inspect.iscoroutinefunction(getattr(callback, "__call__", None))  # noqa: B004
        ):
            msg = "Cannot subscribe a non-coroutine function callback"
            raise TypeError(msg)
        self._check_event(event_type, _nested)
        _LOGGER.debug(
            "subscribing callback 'async def %s%s' to event-type %s.%s",
            getattr(callback, "__name__", "<anon>"),
            inspect.signature(callback),
            event_type.__module__,
            event_type.__qualname__,
        )
        listener = typing.cast("event_manager_.CallbackT[base_events.Event]", callback)
        try:
            self._listeners[event_type].append(listener)
        except KeyError:
            self._listeners[event_type] = [listener]
            self._increment_listener_group_count(event_type, 1)

    @typing_extensions.override
    def get_listeners(
        self, event_type: type[base_events.EventT], /, *, polymorphic: bool = True
    ) -> typing.Collection[event_manager_.CallbackT[base_events.EventT]]:
        if polymorphic:
            listeners: list[event_manager_.CallbackT[base_events.EventT]] = []
            for event in event_type.dispatches():
                if subscribed_listeners := self._listeners.get(event):
                    listeners.extend(subscribed_listeners)
            return listeners
        if items := self._listeners.get(event_type):
            return items.copy()
        return ()

    @typing_extensions.override
    def unsubscribe(
        self, event_type: type[base_events.EventT], callback: event_manager_.CallbackT[base_events.EventT]
    ) -> None:
        if listeners := self._listeners.get(event_type):
            _LOGGER.debug(
                "unsubscribing callback %s%s from event-type %s.%s",
                getattr(callback, "__name__", "<anon>"),
                inspect.signature(callback),
                event_type.__module__,
                event_type.__qualname__,
            )
            listeners.remove(typing.cast("event_manager_.CallbackT[base_events.Event]", callback))
            if not listeners:
                del self._listeners[event_type]
                self._increment_listener_group_count(event_type, -1)

    @typing_extensions.override
    def listen(
        self, *event_types: type[base_events.EventT]
    ) -> typing.Callable[[event_manager_.CallbackT[base_events.EventT]], event_manager_.CallbackT[base_events.EventT]]:
        def decorator(
            callback: event_manager_.CallbackT[base_events.EventT],
        ) -> event_manager_.CallbackT[base_events.EventT]:
            if event_types:
                _assert_is_listener(iter(inspect.signature(callback).parameters.values()))
                resolved_types = event_types
            else:
                signature = inspect.signature(callback, eval_str=True)
                params = signature.parameters.values()
                _assert_is_listener(iter(params))
                event_param = next(iter(params))
                annotation = event_param.annotation
                if annotation is event_param.empty:
                    msg = "Must provide the event type in the @listen decorator or as a type hint!"
                    raise TypeError(msg)
                if typing.get_origin(annotation) in _UNIONS:
                    resolved_types = typing.get_args(annotation)
                else:
                    resolved_types = (annotation,)
            for resolved_type in resolved_types:
                self.subscribe(resolved_type, callback, _nested=1)
            return callback

        return decorator

    @typing.overload
    def dispatch(self, event: base_events.Event, *, return_tasks: typing.Literal[False] = False) -> None: ...

    @typing.overload
    def dispatch(
        self, event: base_events.Event, *, return_tasks: typing.Literal[True] = True
    ) -> asyncio.Future[list[None]]: ...

    @typing.overload
    def dispatch(
        self, event: base_events.Event, *, return_tasks: bool = False
    ) -> asyncio.Future[list[None]] | None: ...

    @typing_extensions.override
    def dispatch(  # noqa: PLR0912
        self, event: base_events.Event, *, return_tasks: bool = False
    ) -> asyncio.Future[list[None]] | None:
        event_type = type(event)
        event_name = event_type.__name__
        received_at = observability.EVENT_RECEIVED_AT.get()
        if received_at is not None:
            self._event_delay_monitor.record(event_name, observability.monotonic() - received_at)
        tasks: list[asyncio.Task[None]] = []
        listeners = self._listeners
        waiters = self._waiters
        dispatched_tasks = self._dispatched_tasks
        create_task = asyncio.create_task
        invoke_callback = self._invoke_callback
        for cls in event.dispatches():
            event_listeners = listeners.get(cls)
            if event_listeners is not None:
                for callback in event_listeners:
                    task = create_task(
                        invoke_callback(callback, event), name=f"handler '{callback.__name__}' for '{event_name}'"
                    )
                    if return_tasks:
                        tasks.append(task)
                    else:
                        dispatched_tasks.add(task)
                        task.add_done_callback(dispatched_tasks.discard)
            waiter_set = waiters.get(cls)
            if not waiter_set:
                continue
            for waiter in tuple(waiter_set):
                predicate, future = waiter
                if not future.done():
                    try:
                        if predicate and not predicate(event):
                            continue
                    except Exception as exc:  # noqa: BLE001
                        future.set_exception(exc)
                    else:
                        future.set_result(event)
                waiter_set.remove(waiter)
            if not waiter_set:
                del waiters[cls]
                self._increment_waiter_group_count(cls, -1)
        if return_tasks:
            return asyncio.gather(*tasks)
        return None

    @typing_extensions.override
    def stream(
        self, event_type: type[base_events.EventT], /, timeout: float | None, limit: int | None = None
    ) -> event_manager_.EventStream[base_events.EventT]:
        self._check_event(event_type, 1)
        return EventStream(self, event_type, timeout=timeout, limit=limit)

    @typing_extensions.override
    async def wait_for(
        self,
        event_type: type[base_events.EventT],
        /,
        timeout: float | None,
        predicate: event_manager_.PredicateT[base_events.EventT] | None = None,
    ) -> base_events.EventT:
        self._check_event(event_type, 1)
        future: asyncio.Future[base_events.EventT] = asyncio.get_running_loop().create_future()
        waiter_set: typing.MutableSet[_WaiterT[base_events.Event]]
        try:
            waiter_set = self._waiters[event_type]
        except KeyError:
            waiter_set = set()
            self._waiters[event_type] = waiter_set
            self._increment_waiter_group_count(event_type, 1)
        pair = typing.cast("_WaiterT[base_events.Event]", (predicate, future))
        waiter_set.add(pair)
        try:
            async with asyncio.timeout(timeout):
                return await future
        except TimeoutError:
            waiter_set.remove(pair)
            if not waiter_set:
                del self._waiters[event_type]
                self._increment_waiter_group_count(event_type, -1)
            raise

    async def _invoke_callback(
        self, callback: event_manager_.CallbackT[base_events.EventT], event: base_events.EventT
    ) -> None:
        try:
            await callback(event)
        except Exception as exc:
            trio: tuple[type[Exception], Exception, types.TracebackType | None] | Exception
            trio = (type(exc), exc, exc.__traceback__.tb_next) if exc.__traceback__ else exc
            if base_events.is_no_recursive_throw_event(event):
                _LOGGER.exception(
                    "an exception occurred handling an event (%s), but it has been ignored", type(event).__name__
                )
            else:
                exception_event = base_events.ExceptionEvent(
                    exception=exc, failed_event=event, failed_callback=callback
                )
                log = _LOGGER.debug if self.get_listeners(type(exception_event), polymorphic=True) else _LOGGER.error
                log("an exception occurred handling an event (%s)", type(event).__name__, exc_info=trio)
                self.dispatch(exception_event)
