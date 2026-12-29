# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
# pyright: reportDeprecated=false

"""Dependency injection client and injection decorator."""

from __future__ import annotations

__all__: list[str] = ["Client", "inject"]
import asyncio
import enum
import typing
import warnings
import weakref
from collections import abc as collections

import typing_extensions

import xuanqiao.di.abc as di
import xuanqiao.di.context as di_context
import xuanqiao.di.errors as di_errors
import xuanqiao.di.injected as di_injected
import xuanqiao.di.self_injecting as di_self_injecting
import xuanqiao.di.visitor as di_visitor

if typing.TYPE_CHECKING:
    from typing import Self
_T = typing.TypeVar("_T")
_AnyCoro = collections.Coroutine[typing.Any, typing.Any, typing.Any]
_CallbackSigT = typing.TypeVar("_CallbackSigT", bound=di.CallbackSig[typing.Any])
_DefaultT = typing.TypeVar("_DefaultT")
_SyncCallbackSigT = typing.TypeVar("_SyncCallbackSigT", bound=collections.Callable[..., typing.Any])
_TypeT = type[_T]


class _NoValueEnum(enum.Enum):
    VALUE = object()


_NO_VALUE: typing.Literal[_NoValueEnum.VALUE] = _NoValueEnum.VALUE
_NoValue = typing.Literal[_NoValueEnum.VALUE]


@typing.overload
def inject(*, callback: di.CallbackSig[_T]) -> _T: ...


@typing.overload
def inject(*, type: _TypeT[_T]) -> _T: ...


@typing.overload
def inject(*, type: typing.Any = None) -> typing.Any: ...


def inject(*, callback: di.CallbackSig[_T] | None = None, type: typing.Any = None) -> typing.Any:
    """Declare a keyword-argument as requiring an injected dependency.

    This may be assigned to an argument's default value to declare injection
    or as a part of its Annotated metadata.

    !!! note
        If neither `type` nor `callback` is provided, an injected type
        will be inferred from the argument's annotation.

    Examples
    --------
    ```py
    async def callback(
        # Here we require an implementation of the type `Component` to be
        # di_injected.
        injected_type: Component = di.inject(type=Component)
        # Here we inject an out-of-scope callback which itself is taking
        # advantage of type injection.
        callback_result: ResultT = di.inject(callback=injected_callback)
    ) -> None:
        raise NotImplementedError

    ...
    # where client is an `di.Client` instance.
    result = await client.call_with_async_di(callback)
    ```

    Parameters
    ----------
    callback
        The callback to use to resolve the dependency.

        If this callback has no type dependencies then this will still work
        without an injection context but this can be overridden using
        `di.abc.Client.set_callback_override`.
    type
        The type of the dependency to resolve.

        If a union (e.g. `typing.Union[A, B]`, `A | B`, `typing.Optional[A]`)
        is passed for `type` then each type in the union will be tried
        separately rather than the literal type, allowing for resolving
        `A | B` to the value set by `set_type_dependency(B, ...)`.

        If a union has `None` as one of its types (including `Optional[T]`)
        then `None` will be passed for the parameter if none of the types could
        be resolved using the linked client.

    Raises
    ------
    ValueError
        If both `type` and `callback` are provided.
    """
    return typing.cast("_T", di_injected.InjectedDescriptor(callback=callback, type=type))


class Client(di.Client):
    """Standard implementation of a dependency injection client.

    This is used to track type dependencies and execute callbacks.
    """

    __slots__ = (
        "_callback_overrides",
        "_descriptors",
        "_introspect_annotations",
        "_make_context",
        "_type_dependencies",
    )

    def __init__(self, *, introspect_annotations: bool = True) -> None:
        """Initialise an injector client."""
        self._callback_overrides: dict[di.CallbackSig[typing.Any], di.CallbackSig[typing.Any]] = {}
        self._descriptors: weakref.WeakKeyDictionary[
            di.CallbackSig[typing.Any], dict[str, di_injected.InjectedTuple]
        ] = weakref.WeakKeyDictionary()
        self._introspect_annotations = introspect_annotations
        static_context = di_context.Context(self)
        self._make_context: collections.Callable[[Client], di.Context] = lambda _: static_context
        self._type_dependencies: dict[type[typing.Any], typing.Any] = {di.Client: self, Client: self}

    def _build_descriptors(self, callback: di.CallbackSig[typing.Any], /) -> dict[str, di_injected.InjectedTuple]:
        try:
            return self._descriptors[callback]
        except KeyError:
            pass
        descriptors = self._descriptors[callback] = di_visitor.Callback(callback).accept(di_visitor.ParameterVisitor())
        return descriptors

    def set_make_context(self, make_context: collections.Callable[[Self], di.Context], /) -> Self:
        """Set the callback used to make DI contexts for this client.

        Parameters
        ----------
        make_context
            Callback to use to create DI contexts.

        Returns
        -------
        Self
            The client to enable chained calls.
        """
        self._make_context = typing.cast("collections.Callable[[Client], di.Context]", make_context)
        return self

    def make_context(self) -> di.Context:
        return self._make_context(self)

    @typing_extensions.deprecated("Use .auto_inject")
    def as_async_self_injecting(self, callback: _CallbackSigT, /) -> di.AsyncSelfInjecting[_CallbackSigT]:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=DeprecationWarning)
            return di_self_injecting.AsyncSelfInjecting(self, callback)

    @typing_extensions.deprecated("Use .auto_inject_async")
    def as_self_injecting(self, callback: _SyncCallbackSigT, /) -> di.SelfInjecting[_SyncCallbackSigT]:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=DeprecationWarning)
            return di_self_injecting.SelfInjecting(self, callback)

    @typing.overload
    def call_with_ctx(
        self, ctx: di.Context, callback: collections.Callable[..., _AnyCoro], /, *args: typing.Any, **kwargs: typing.Any
    ) -> typing.NoReturn: ...

    @typing.overload
    def call_with_ctx(
        self, ctx: di.Context, callback: collections.Callable[..., _T], /, *args: typing.Any, **kwargs: typing.Any
    ) -> _T: ...

    def call_with_ctx(
        self, ctx: di.Context, callback: collections.Callable[..., _T], /, *args: typing.Any, **kwargs: typing.Any
    ) -> _T:
        descriptors = self._build_descriptors(callback)
        if descriptors:
            kwargs = {n: v.resolve(ctx) for n, (_, v) in descriptors.items()} | kwargs
        result = callback(*args, **kwargs)
        if asyncio.iscoroutine(result):
            raise di_errors.SyncOnlyError
        return result

    async def call_with_ctx_async(
        self, ctx: di.Context, callback: di.CallbackSig[_T], /, *args: typing.Any, **kwargs: typing.Any
    ) -> _T:
        if descriptors := self._build_descriptors(callback):
            kwargs = {
                n: v[1].resolve(ctx) if v[0] == di_injected.InjectedTypes.TYPE else await v[1].resolve_async(ctx)
                for n, v in descriptors.items()
            } | kwargs
        result = callback(*args, **kwargs)
        if asyncio.iscoroutine(result):
            return typing.cast("_T", await result)
        return result

    def set_type_dependency(self, type_: type[_T], value: _T, /) -> Self:
        self._type_dependencies[type_] = value
        return self

    @typing.overload
    def get_type_dependency(self, type_: type[_T], /) -> _T: ...

    @typing.overload
    def get_type_dependency(self, type_: type[_T], /, *, default: _DefaultT) -> _T | _DefaultT: ...

    def get_type_dependency(self, type_: type[_T], /, *, default: _DefaultT | _NoValue = _NO_VALUE) -> _T | _DefaultT:
        result = self._type_dependencies.get(type_, default)
        if result is _NO_VALUE:
            raise KeyError
        return typing.cast("_T | _DefaultT", result)

    def remove_type_dependency(self, type_: type[typing.Any], /) -> Self:
        del self._type_dependencies[type_]
        return self

    def set_callback_override(self, callback: di.CallbackSig[_T], override: di.CallbackSig[_T], /) -> Self:
        self._callback_overrides[callback] = override
        return self

    def get_callback_override(self, callback: di.CallbackSig[_T], /) -> di.CallbackSig[_T] | None:
        return self._callback_overrides.get(callback)

    def remove_callback_override(self, callback: di.CallbackSig[_T], /) -> Self:
        del self._callback_overrides[callback]
        return self
