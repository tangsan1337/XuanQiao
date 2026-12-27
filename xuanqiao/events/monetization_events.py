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
    from xuanqiao import monetization
    from xuanqiao import traits
    from xuanqiao.api import shard as gateway_shard


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class EntitlementEvent(shard_events.ShardEvent):
    """Base entitlement event."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    entitlement: monetization.Entitlement = attrs.field()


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

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    subscription: monetization.Subscription = attrs.field()


class SubscriptionCreateEvent(SubscriptionEvent):
    """Subscription was created."""

    __slots__: typing.Sequence[str] = ()


class SubscriptionUpdateEvent(SubscriptionEvent):
    """Subscription was updated."""

    __slots__: typing.Sequence[str] = ()


class SubscriptionDeleteEvent(SubscriptionEvent):
    """Subscription was deleted."""

    __slots__: typing.Sequence[str] = ()
