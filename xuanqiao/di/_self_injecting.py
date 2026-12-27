# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
# pyright: reportDeprecated=false

"""Self-injecting dependency descriptors."""

from __future__ import annotations

__all__: list[str] = ["AsyncSelfInjecting", "SelfInjecting"]
import typing
import warnings
from collections import abc as collections

import typing_extensions

from . import abc as di

_CallbackSigT = typing.TypeVar("_CallbackSigT", bound=di.CallbackSig[typing.Any])
_SyncCallbackT = typing.TypeVar("_SyncCallbackT", bound=collections.Callable[..., typing.Any])
_T = typing.TypeVar("_T")
_CoroT = collections.Coroutine[typing.Any, typing.Any, _T]
with warnings.catch_warnings():
    warnings.filterwarnings("ignore", category=DeprecationWarning)

    @typing_extensions.deprecated("Use Client.auto_inject_async")
    class AsyncSelfInjecting(di.AsyncSelfInjecting[_CallbackSigT]):
        """Deprecated class for marking async functions as self-injecting.

        !!! warning "deprecated"
            This is deprecated as of `v0.2.0`,
            Use [Client.auto_inject_async][di.abc.Client.auto_inject_async].
        """

        __slots__ = ("_callback", "_client")

        def __init__(self, client: di.Client, callback: _CallbackSigT, /) -> None:
            """Initialise a self injecting callback.

            Parameters
            ----------
            client
                The injection client to use to resolve dependencies.
            callback : di.abc.CallbackSig
                The callback to make self-injecting.

                This may be sync or async.

            Raises
            ------
            ValueError
                If `callback` has any injected arguments which can only be passed
                positionally.
            """
            self._callback = callback
            self._client = client

        @typing.overload
        async def __call__(
            self: AsyncSelfInjecting[collections.Callable[..., _CoroT[_T]]], *args: typing.Any, **kwargs: typing.Any
        ) -> _T: ...

        @typing.overload
        async def __call__(
            self: AsyncSelfInjecting[collections.Callable[..., _T]], *args: typing.Any, **kwargs: typing.Any
        ) -> _T: ...

        async def __call__(
            self: AsyncSelfInjecting[collections.Callable[..., _T]]
            | AsyncSelfInjecting[collections.Callable[..., _CoroT[_T]]],
            *args: typing.Any,
            **kwargs: typing.Any,
        ) -> _T:
            return await self._client.call_with_async_di(self._callback, *args, **kwargs)

        @property
        def callback(self) -> _CallbackSigT:
            return self._callback

    @typing_extensions.deprecated("Use Client.inject_async")
    class SelfInjecting(di.SelfInjecting[_SyncCallbackT]):
        """Deprecated class for marking functions as self-injecting.

        !!! warning "deprecated"
            This is deprecated as of `v0.2.0`,
            Use [Client.auto_inject][di.abc.Client.auto_inject].
        """

        __slots__ = ("_callback", "_client")

        def __init__(self, client: di.Client, callback: _SyncCallbackT, /) -> None:
            """Initialise a sync self injecting callback.

            Parameters
            ----------
            client
                The injection client to use to resolve dependencies.
            callback : collections.abc.Callable
                The callback to make self-injecting.

            Raises
            ------
            ValueError
                If `callback` has any injected arguments which can only be passed
                positionally.
            """
            self._callback = callback
            self._client = client

        def __call__(self: SelfInjecting[collections.Callable[..., _T]], *args: typing.Any, **kwargs: typing.Any) -> _T:
            return self._client.call_with_di(self._callback, *args, **kwargs)

        @property
        def callback(self) -> _SyncCallbackT:
            return self._callback
