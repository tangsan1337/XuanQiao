# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Local dependency registry implementation."""

from __future__ import annotations

__all__ = [
    "auto_inject",
    "auto_inject_async",
    "call_with_async_di",
    "call_with_di",
    "get",
    "initialize",
    "scope_client",
]
import contextlib
import contextvars
import enum
import functools
import typing

import typing_extensions

import xuanqiao.di.abc as di_abc
import xuanqiao.di.client as di_client

if typing.TYPE_CHECKING:
    from collections import abc as collections

    _DefaultT = typing.TypeVar("_DefaultT")
    _P = typing.ParamSpec("_P")
    _T = typing.TypeVar("_T")
    _CoroT = collections.Coroutine[typing.Any, typing.Any, _T]
_CLIENT_CVAR_NAME: typing.Final[str] = "xuanqiao_di_injector"
_injector = contextvars.ContextVar[di_abc.Client](_CLIENT_CVAR_NAME)
_CONTEXT_CVAR_NAME: typing.Final[str] = "xuanqiao_di_context"
_context = contextvars.ContextVar[di_abc.Context](_CONTEXT_CVAR_NAME)


class _NoValueEnum(enum.Enum):
    VALUE = object()


_NO_VALUE: typing.Literal[_NoValueEnum.VALUE] = _NoValueEnum.VALUE
_NoValue = typing.Literal[_NoValueEnum.VALUE]


def initialize(client: di_abc.Client | None = None, /) -> di_abc.Client:
    """Link or initialise an injection client for the current scope.

    This uses [contextvars][] to store the client and therefore will not be
    inherited by child threads.

    [scope_client][di.local.scope_client] and
    [scope_context][di.local.scope_context] are recommended over this.

    Parameters
    ----------
    client
        If provided, this will be set as the client for the current scope.
        If not provided, a new client will be created.

    Returns
    -------
    di.di_abc.Client
        The created di client.

    Raises
    ------
    RuntimeError
        If the local client is already set for the current scope.
    """
    if _injector.get(None) is not None:
        msg = "DI client already set for the current scope"
        raise RuntimeError(msg)
    client = client or di_client.Client()
    _injector.set(client)
    return client


initialise = initialize
"Alias of [initialize][di.local.initialize]."


@contextlib.contextmanager
def scope_client(client: di_abc.Client | None = None, /) -> collections.Generator[di_abc.Client, None, None]:
    """Set the DI client for the scope within a context manager.

    This uses [contextvars][] to store the client and therefore will not be
    inherited by child threads.

    !!! note
        The client attached to a context set with
        [scope_context][di.local.scope_context] will take priority.

    Examples
    --------
    ```py
    def uses_di() -> None:
        di.local.call_with_di(other_callback)


    with di.local.scope_client() as client:
        client.set_type_dependency(Type, value)
        uses_di()

    client = di.Client()
    client.set_type_dependency(Type, value)

    with di.local.scope_client(client):
        uses_local_di()
    ```

    Parameters
    ----------
    client
        The client to set for the context manager's scope.

        If not provided then a new client will be created.

    Returns
    -------
    contextlib.AbstractContextManager[di.di_abc.Client]
        Context manager which returns the scoped client.
    """
    client = client or di_client.Client()
    token = _injector.set(client)
    yield client
    _injector.reset(token)


@contextlib.contextmanager
def scope_context(context: di_abc.Context | None = None, /) -> collections.Generator[di_abc.Context, None, None]:
    """Set the DI context for the scope within a context manager.

    This uses [contextvars][] to store the context and therefore will not be
    inherited by child threads.

    Examples
    --------
    ```py
    context = di.OverridingContext(di.local.get_context()).set_type_dependency(
        TypeA, value_a
    )

    with di.local.scope_context(context):
        uses_local_di()
    ```

    Parameters
    ----------
    context
        The context to set for the context manager's scope.

        If not provided then the in-scope DI client is used to generate
        a new context.

    Returns
    -------
    contextlib.AbstractContextManager[di.di_abc.Context]
        Context manager which returns the scoped Context.

    Raises
    ------
    RuntimeError
        When `context` isn't provided and no DI client has been set for the
        current scope.
    """
    if context is None:
        context = get_client().make_context()
    token = _context.set(context)
    yield context
    _context.reset(token)


@typing.overload
def get_client() -> di_abc.Client: ...


@typing.overload
def get_client(*, default: _DefaultT) -> di_abc.Client | _DefaultT: ...


def get_client(*, default: _DefaultT | _NoValue = _NO_VALUE) -> di_abc.Client | _DefaultT:
    """Get the local client for the current scope.

    Parameters
    ----------
    default
        The value to return if no client is set for the current scope.

        If not provided, a RuntimeError will be raised instead.

    Returns
    -------
    di.di_abc.Client | _DefaultT
        The client for the local scope, or the default value if no client
        is set for the current scope.

    Raises
    ------
    RuntimeError
        If no client is present in the current scope and no default value was
        provided.
    """
    try:
        return get_context(from_client=False).injection_client
    except RuntimeError:
        pass
    client = _injector.get(None)
    if client is None:
        if default is _NO_VALUE:
            msg = "No DI client set for the current scope"
            raise RuntimeError(msg)
        return default
    return client


@typing.overload
@typing_extensions.deprecated("Use get_client or get_context")
def get() -> di_abc.Client: ...


@typing.overload
@typing_extensions.deprecated("Use get_client or get_context")
def get(*, default: _DefaultT) -> di_abc.Client | _DefaultT: ...


@typing_extensions.deprecated("Use get_client or get_context")
def get(*, default: _DefaultT | _NoValue = _NO_VALUE) -> di_abc.Client | _DefaultT:
    """Return the client for the current scope (deprecated alias)."""
    if default is _NO_VALUE:
        return get_client()
    return get_client(default=default)


@typing.overload
def get_context(*, from_client: bool = True) -> di_abc.Context: ...


@typing.overload
def get_context(*, default: _DefaultT, from_client: bool = True) -> di_abc.Context | _DefaultT: ...


def get_context(*, default: _DefaultT | _NoValue = _NO_VALUE, from_client: bool = True) -> di_abc.Context | _DefaultT:
    """Get the local context for the current scope.

    Parameters
    ----------
    default
        The value to return if no context is set for the current scope.

        If not provided, a RuntimeError will be raised instead.
    from_client
        Whether to try to make a context from the in-scope DI client
        when no context is set for the current scope.

    Returns
    -------
    di.di_abc.Context | _DefaultT
        The context for the local scope, or the default value if no context is
        set for the current context.

    Raises
    ------
    RuntimeError
        If the context is not set for the current context and no default value
        was provided.
    """
    context = _context.get(None)
    if context is not None:
        return context
    if from_client:
        try:
            return get_client().make_context()
        except RuntimeError:
            pass
    if default is _NO_VALUE:
        msg = "DI context not set for the current scope"
        raise RuntimeError(msg)
    return default


def call_with_di(callback: collections.Callable[..., _T], *args: typing.Any, **kwargs: typing.Any) -> _T:
    """Use the local context/client to call a callback with DI.

    Parameters
    ----------
    callback
        The callback to call.
    *args
        Positional arguments to passthrough to the callback.
    **kwargs
        Keyword arguments to passthrough to the callback.

    Returns
    -------
    _T
        The result of the call.
    """
    return get_context().call_with_di(callback, *args, **kwargs)


@typing.overload
async def call_with_async_di(
    callback: collections.Callable[..., collections.Coroutine[typing.Any, typing.Any, _T]],
    *args: typing.Any,
    **kwargs: typing.Any,
) -> _T: ...


@typing.overload
async def call_with_async_di(
    callback: collections.Callable[..., _T], *args: typing.Any, **kwargs: typing.Any
) -> _T: ...


async def call_with_async_di(callback: di_abc.CallbackSig[_T], *args: typing.Any, **kwargs: typing.Any) -> _T:
    """Use the local context/client to call a callback with async DI.

    Parameters
    ----------
    callback
        The callback to call.
    *args
        Positional arguments to passthrough to the callback.
    **kwargs
        Keyword arguments to passthrough to the callback.

    Returns
    -------
    _T
        The result of the call.
    """
    return await get_context().call_with_async_di(callback, *args, **kwargs)


def auto_inject_async(callback: collections.Callable[_P, _CoroT[_T]], /) -> collections.Callable[_P, _CoroT[_T]]:
    """Wrap an async function to make calls to it always inject dependencies.

    Examples
    --------
    ```py
    @di.local.auto_inject_async
    async def callback(dep: Injected[Type]) -> None: ...


    await callback()  # The requested dependencies will be passed.
    ```

    Parameters
    ----------
    callback
        The callback to wrap with DI.

    Returns
    -------
    collections.Callable
        The wrapped auto injecting callback.
    """

    @functools.wraps(callback)
    async def wrapped_callback(*args: _P.args, **kwargs: _P.kwargs) -> _T:
        return await get_context().call_with_async_di(callback, *args, **kwargs)

    return wrapped_callback


def auto_inject(callback: collections.Callable[_P, _T], /) -> collections.Callable[_P, _T]:
    """Wrap a function to make calls to it always inject dependencies.

    Examples
    --------
    ```py
    @di.local.auto_inject
    def callback(dep: Injected[Type]) -> None: ...


    callback()  # The requested dependencies will be passed.
    ```

    Parameters
    ----------
    callback
        The callback to wrap with DI.

    Returns
    -------
    collections.Callable
        The wrapped auto injecting callback.
    """

    @functools.wraps(callback)
    def wrapped_callback(*args: _P.args, **kwargs: _P.kwargs) -> _T:
        return get_context().call_with_di(callback, *args, **kwargs)

    return wrapped_callback
