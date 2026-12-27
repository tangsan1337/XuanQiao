# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: events."""

from __future__ import annotations

import typing as t

import xuanqiao
from xuanqiao.command.internal.types import GatewayClientT

if t.TYPE_CHECKING:
    from xuanqiao.command.context import Context
__all__ = ("CommandErrorEvent", "FrameworkEvent", "StartedEvent", "StoppingEvent")


class FrameworkEvent(xuanqiao.Event):
    """Base class for all Command events."""

    __slots__: t.Sequence[str] = ()


class StartedEvent(FrameworkEvent, t.Generic[GatewayClientT]):
    """Event dispatched when the client has started.

    This is notably different from xuanqiao's `StartedEvent`
    because it fires after all command syncing was completed and the client has finished its startup process.
    """

    __slots__: t.Sequence[str] = ("_client",)

    def __init__(self, client: GatewayClientT) -> None:
        self._client = client

    @property
    def client(self) -> GatewayClientT:
        """The client instance that started."""
        return self._client

    @property
    def app(self) -> xuanqiao.RESTAware:
        """App instance for this application."""
        return t.cast("xuanqiao.RESTAware", self._client.app)


class StoppingEvent(FrameworkEvent, t.Generic[GatewayClientT]):
    """Event dispatched when the client is stopping.

    This event is fired after the shutdown hook has been processed.
    """

    __slots__: t.Sequence[str] = ("_client",)

    def __init__(self, client: GatewayClientT) -> None:
        self._client = client

    @property
    def client(self) -> GatewayClientT:
        """The client instance that is stopping."""
        return self._client

    @property
    def app(self) -> xuanqiao.RESTAware:
        """App instance for this application."""
        return t.cast("xuanqiao.RESTAware", self._client.app)


class CommandErrorEvent(FrameworkEvent, t.Generic[GatewayClientT]):
    """Event dispatched when a command raises an exception that is not handled by any error handlers.

    !!! warning
        Creating any listeners for this event will disable the client error handler completely.
    """

    __slots__: t.Sequence[str] = ("_client", "_context", "_exception")

    def __init__(self, client: GatewayClientT, context: Context[GatewayClientT], exception: Exception) -> None:
        self._context = context
        self._client = client
        self._exception = exception

    @property
    def client(self) -> GatewayClientT:
        """The client instance that raised the exception."""
        return self._client

    @property
    def app(self) -> xuanqiao.RESTAware:
        """App instance for this application."""
        return t.cast("xuanqiao.RESTAware", self._client.app)

    @property
    def context(self) -> Context[GatewayClientT]:
        """The invocation context that raised the exception."""
        return self._context

    @property
    def exception(self) -> Exception:
        """The exception that was raised."""
        return self._exception
