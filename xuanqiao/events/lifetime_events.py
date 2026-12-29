# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Application lifecycle events."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("StartedEvent", "StartingEvent", "StoppedEvent", "StoppingEvent")

import typing

import attrs

from xuanqiao.events import base_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import traits


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class StartingEvent(base_events.Event):
    """Application is starting."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class StartedEvent(base_events.Event):
    """Application has started."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class StoppingEvent(base_events.Event):
    """Application is stopping."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class StoppedEvent(base_events.Event):
    """Application has stopped."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value
