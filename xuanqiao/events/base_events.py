# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Base event types and decorators."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "Event",
    "EventT",
    "ExceptionEvent",
    "get_required_intents_for",
    "is_no_recursive_throw_event",
    "no_recursive_throw",
    "requires_intents",
)

import abc
import inspect
import typing

import attrs
import typing_extensions

from xuanqiao.api import shard as gateway_shard
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    import types

    from xuanqiao._typing_facade import intents
    from xuanqiao._typing_facade import traits

REQUIRED_INTENTS_attrs: typing.Final[str] = "___requiresintents___"
NO_RECURSIVE_THROW_attrs: typing.Final[str] = "___norecursivethrow___"

_id_counter = 1
_T = typing.TypeVar("_T")


class Event(abc.ABC):
    """Base class for all gateway and lifecycle events."""

    __slots__: typing.Sequence[str] = ()
    _dispatches: typing.ClassVar[tuple[type[Event], ...]] = ()
    _bitmask: typing.ClassVar[int] = 0

    @typing_extensions.override
    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        global _id_counter  # noqa: PLW0603
        cls._dispatches = tuple(sub_cls for sub_cls in cls.mro() if issubclass(sub_cls, Event))
        cls._bitmask = 1 << _id_counter
        _id_counter += 1

    @property
    @abc.abstractmethod
    def app(self) -> traits.RESTAware:
        """Application that received this event."""

    @classmethod
    def dispatches(cls) -> typing.Sequence[type[Event]]:
        """Event classes this event should be dispatched as."""
        return cls._dispatches

    @classmethod
    def bitmask(cls) -> int:
        """Bitmask identifying this event class."""
        return cls._bitmask


setattr(Event, "_dispatches", (Event,))  # noqa: B010
setattr(Event, "_bitmask", 1 << 0)  # noqa: B010


def get_required_intents_for(event_type: type[Event]) -> typing.Collection[intents.Intents]:
    """Return intent combinations accepted for an event type."""
    result = getattr(event_type, REQUIRED_INTENTS_attrs, ())
    assert isinstance(result, typing.Collection)
    return typing.cast("typing.Collection[intents.Intents]", result)


def requires_intents(first: intents.Intents, *rest: intents.Intents) -> typing.Callable[[_T], _T]:
    """Annotate an event type with acceptable intent combinations."""

    def decorator(cls: _T) -> _T:
        required_intents = [first, *rest]
        setattr(cls, REQUIRED_INTENTS_attrs, required_intents)
        doc = inspect.getdoc(cls) or ""
        doc += "\n\nThis requires one of the following combinations of intents in order to be dispatched:\n\n"
        for intent_group in required_intents:
            preview = " + ".join(
                f"`{type(intent).__module__}.{type(intent).__qualname__}.{intent.name}`"
                for intent in intent_group.split()
            )
            doc += f" - {preview}\n"
        cls.__doc__ = doc
        return cls

    return decorator


def no_recursive_throw() -> typing.Callable[[_T], _T]:
    """Mark an event so handler exceptions are logged without recursion."""

    def decorator(cls: _T) -> _T:
        setattr(cls, NO_RECURSIVE_THROW_attrs, True)
        doc = inspect.getdoc(cls) or ""
        doc += (
            "\n!!! warning\n"
            "    Any exceptions raised by handlers for this event will be dumped to the\n"
            "    application logger and silently discarded, preventing recursive loops\n"
            "    produced by faulty exception event handling. Thus, it is imperative\n"
            "    that you ensure any exceptions are explicitly caught within handlers\n"
            "    for this event if they may occur.\n"
        )
        cls.__doc__ = doc
        return cls

    return decorator


def is_no_recursive_throw_event(obj: _T | type[_T]) -> bool:
    """Return whether an event is marked as non-recursive-throw."""
    result = getattr(obj, NO_RECURSIVE_THROW_attrs, False)
    assert isinstance(result, bool)
    return result


EventT = typing.TypeVar("EventT", bound=Event)
FailedCallbackT = typing.Callable[[EventT], typing.Coroutine[object, object, None]]


@no_recursive_throw()
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ExceptionEvent(Event, typing.Generic[EventT]):
    """Event wrapping an exception raised while handling another event."""

    exception: Exception = attrs.field()
    failed_event: EventT = attrs.field()
    failed_callback: FailedCallbackT[EventT] = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.failed_event.app

    @property
    def shard(self) -> gateway_shard.GatewayShard | None:
        """Shard associated with the failed event, if any."""
        shard = getattr(self.failed_event, "shard", None)
        if isinstance(shard, gateway_shard.GatewayShard):
            return shard
        return None

    @property
    def exc_info(self) -> tuple[type[Exception], Exception, types.TracebackType | None]:
        """Exception info tuple matching ``sys.exc_info`` style."""
        return (type(self.exception), self.exception, self.exception.__traceback__)

    async def retry(self) -> None:
        """Invoke the failed callback again with the original event."""
        await self.failed_callback(self.failed_event)
