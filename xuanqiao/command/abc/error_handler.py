# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: abc.error_handler."""

from __future__ import annotations

import abc
import typing as t

from xuanqiao.command.internal.types import ClientT
from xuanqiao.command.internal.types import ErrorHandlerCallbackT

if t.TYPE_CHECKING:
    from xuanqiao._typing_facade import Context


class HasErrorHandler(abc.ABC, t.Generic[ClientT]):
    """A trait for objects that can have an error handler set on them."""

    __slots__: t.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def error_handler(self) -> ErrorHandlerCallbackT[ClientT] | None:
        """The error handler for this object."""

    @error_handler.setter
    @abc.abstractmethod
    def error_handler(self, callback: ErrorHandlerCallbackT[ClientT] | None) -> None:
        """Set the error handler for this object."""

    @t.overload
    def set_error_handler(
        self, callback: None = ...
    ) -> t.Callable[[ErrorHandlerCallbackT[ClientT]], ErrorHandlerCallbackT[ClientT]]: ...

    @t.overload
    def set_error_handler(self, callback: ErrorHandlerCallbackT[ClientT]) -> ErrorHandlerCallbackT[ClientT]: ...

    def set_error_handler(
        self, callback: ErrorHandlerCallbackT[ClientT] | None = None
    ) -> ErrorHandlerCallbackT[ClientT] | t.Callable[[ErrorHandlerCallbackT[ClientT]], ErrorHandlerCallbackT[ClientT]]:
        """Decorator to set an error handler for this object. This can be added to commands, groups, or plugins.

        This function will be called when an exception is raised during the invocation of a command.

        Example
        --------
        ```py
        @client.include
        @command.slash_command("foo", "Foo command description")
        async def foo(ctx: command.GatewayContext) -> None:
            raise RuntimeError("foo")


        @foo.set_error_handler
        async def foo_error_handler(
            ctx: command.GatewayContext, exc: Exception
        ) -> None:
            if isinstance(exc, RuntimeError):
                await ctx.respond("foo failed")
                return

            raise exc
        ```

        !!! warning
            Errors that cannot be handled by the error handler should be re-raised.
            Otherwise they will not propagate to the next error handler.
        """

        def decorator(func: ErrorHandlerCallbackT[ClientT]) -> ErrorHandlerCallbackT[ClientT]:
            self.error_handler = func
            return func

        if callback is not None:
            return decorator(callback)
        return decorator

    @abc.abstractmethod
    async def handle_exception(self, ctx: Context[ClientT], exc: Exception) -> None:
        """Handle an exception or propagate it to the next error handler if it cannot be handled."""
