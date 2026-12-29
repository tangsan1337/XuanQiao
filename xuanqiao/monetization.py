# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Models for monetized applications, SKUs, entitlements and subscriptions."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "SKU",
    "Entitlement",
    "EntitlementOwnerType",
    "EntitlementType",
    "SKUFlags",
    "SKUType",
    "Subscription",
    "SubscriptionStatus",
)

import enum
import typing

import attrs

from xuanqiao import snowflakes

if typing.TYPE_CHECKING:
    import datetime


@typing.final
class SKUType(enum.IntEnum):
    """Type of a stock-keeping unit."""

    DURABLE = 2
    CONSUMABLE = 3
    SUBSCRIPTION = 5
    SUBSCRIPTION_GROUP = 6

    def __str__(self) -> str:
        return self.name


@typing.final
class SKUFlags(enum.IntFlag):
    """Flags describing availability and scope of a SKU."""

    NONE = 0
    AVAILABLE = 1 << 2
    GUILD_SUBSCRIPTION = 1 << 7
    USER_SUBSCRIPTION = 1 << 8

    def __str__(self) -> str:
        return self.name or str(self.value)


@typing.final
class EntitlementType(enum.IntEnum):
    """How an entitlement was obtained."""

    PURCHASE = 1
    PREMIUM_SUBSCRIPTION = 2
    DEVELOPER_GIFT = 3
    TEST_MODE_PURCHASE = 4
    FREE_PURCHASE = 5
    USER_GIFT = 6
    PREMIUM_PURCHASE = 7
    APPLICATION_SUBSCRIPTION = 8

    def __str__(self) -> str:
        return self.name


@typing.final
class EntitlementOwnerType(enum.IntEnum):
    """Type of entity that owns an entitlement."""

    GUILD = 1
    USER = 2

    def __str__(self) -> str:
        return self.name


@typing.final
class SubscriptionStatus(enum.IntEnum):
    """Billing status of a subscription."""

    ACTIVE = 0
    INACTIVE = 1
    ENDING = 2

    def __str__(self) -> str:
        return self.name


@attrs.define(kw_only=True, weakref_slot=False)
class SKU(snowflakes.Unique):
    """A purchasable or subscription product."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    """The SKU ID."""

    type: SKUType | int = attrs.field(eq=False, hash=False, repr=True)
    """The SKU type."""

    application_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    """The parent application ID."""

    name: str = attrs.field(eq=False, hash=False, repr=True)
    """Customer-facing SKU name."""

    slug: str = attrs.field(eq=False, hash=False, repr=True)
    """URL slug generated from the SKU name."""

    flags: SKUFlags = attrs.field(eq=False, hash=False, repr=True)
    """Availability flags."""

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs.define(kw_only=True, weakref_slot=False)
class Entitlement(snowflakes.Unique):
    """Access granted to a user or guild for a premium SKU."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    """The entitlement ID."""

    sku_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    """The SKU ID."""

    application_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    """The parent application ID."""

    user_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    """User ID granted access, when applicable."""

    type: EntitlementType | int = attrs.field(eq=False, hash=False, repr=True)
    """How the entitlement was obtained."""

    is_deleted: bool = attrs.field(eq=False, hash=False, repr=False)
    """Whether the entitlement was deleted."""

    is_consumed: bool = attrs.field(eq=False, hash=False, repr=False)
    """Whether a consumable entitlement was consumed."""

    starts_at: datetime.datetime | None = attrs.field(eq=False, hash=False, repr=False)
    """Start of the validity period."""

    ends_at: datetime.datetime | None = attrs.field(eq=False, hash=False, repr=False)
    """End of the validity period."""

    guild_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    """Guild ID granted access, when applicable."""

    subscription_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    """Associated subscription ID, when applicable."""

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs.define(kw_only=True, weakref_slot=False)
class Subscription(snowflakes.Unique):
    """A user's recurring payment for one or more SKUs."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    """The subscription ID."""

    user_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    """The subscribed user's ID."""

    sku_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(eq=False, hash=False, repr=True)
    """SKUs included in the subscription."""

    entitlement_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(eq=False, hash=False, repr=True)
    """Entitlements granted by the subscription."""

    renewal_sku_ids: typing.Sequence[snowflakes.Snowflake] | None = attrs.field(eq=False, hash=False, repr=True)
    """SKUs the user will receive after renewal."""

    current_period_start: datetime.datetime = attrs.field(eq=False, hash=False, repr=True)
    """Start of the current billing period."""

    current_period_end: datetime.datetime = attrs.field(eq=False, hash=False, repr=True)
    """End of the current billing period."""

    status: SubscriptionStatus | int = attrs.field(eq=False, hash=False, repr=True)
    """Current billing status."""

    canceled_at: datetime.datetime | None = attrs.field(eq=False, hash=False, repr=True)
    """When the subscription was canceled."""

    country: str | None = attrs.field(eq=False, hash=False, repr=True)
    """ISO 3166-1 alpha-2 billing country, when available."""

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value
