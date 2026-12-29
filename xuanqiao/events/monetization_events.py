# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Entitlement and subscription gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "EntitlementCreateEvent",
    "EntitlementDeleteEvent",
    "EntitlementEvent",
    "EntitlementUpdateEvent",
    "SubscriptionCreateEvent",
    "SubscriptionDeleteEvent",
    "SubscriptionEvent",
    "SubscriptionUpdateEvent",
)

import typing

import attrs

from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import monetization
    from xuanqiao._typing_facade import traits


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class EntitlementEvent(shard_events.ShardEvent):
    """Base entitlement event."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    entitlement: monetization.Entitlement = attrs.field()

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


class EntitlementCreateEvent(EntitlementEvent):
    """Entitlement was created."""

    __slots__: typing.Sequence[str] = ()


class EntitlementUpdateEvent(EntitlementEvent):
    """Entitlement was updated."""

    __slots__: typing.Sequence[str] = ()


class EntitlementDeleteEvent(EntitlementEvent):
    """Entitlement was deleted."""

    __slots__: typing.Sequence[str] = ()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class SubscriptionEvent(shard_events.ShardEvent):
    """Base subscription event."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    subscription: monetization.Subscription = attrs.field()

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value


class SubscriptionCreateEvent(SubscriptionEvent):
    """Subscription was created."""

    __slots__: typing.Sequence[str] = ()


class SubscriptionUpdateEvent(SubscriptionEvent):
    """Subscription was updated."""

    __slots__: typing.Sequence[str] = ()


class SubscriptionDeleteEvent(SubscriptionEvent):
    """Subscription was deleted."""

    __slots__: typing.Sequence[str] = ()
