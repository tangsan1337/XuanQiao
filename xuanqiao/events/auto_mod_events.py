# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""AutoMod gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "AutoModActionExecutionEvent",
    "AutoModEvent",
    "AutoModRuleCreateEvent",
    "AutoModRuleDeleteEvent",
    "AutoModRuleUpdateEvent",
)

import abc
import typing

import attrs
import typing_extensions

from xuanqiao import intents
from xuanqiao.events import base_events
from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao import auto_mod
    from xuanqiao import snowflakes
    from xuanqiao import traits
    from xuanqiao.api import shard as gateway_shard


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_CONFIGURATION, intents.Intents.AUTO_MODERATION_EXECUTION)
class AutoModEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for AutoMod events."""

    __slots__: typing.Sequence[str] = ()


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_CONFIGURATION)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutoModRuleCreateEvent(AutoModEvent):
    """An AutoMod rule was created."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    rule: auto_mod.AutoModRule = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.rule.app


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_CONFIGURATION)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutoModRuleUpdateEvent(AutoModEvent):
    """An AutoMod rule was updated."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    rule: auto_mod.AutoModRule = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.rule.app


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_CONFIGURATION)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutoModRuleDeleteEvent(AutoModEvent):
    """An AutoMod rule was deleted."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    rule: auto_mod.AutoModRule = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.rule.app


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_EXECUTION)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutoModActionExecutionEvent(AutoModEvent):
    """An AutoMod action was executed."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    guild_id: snowflakes.Snowflake = attrs.field(repr=True)
    action: auto_mod.PartialAutoModAction = attrs.field(repr=False)
    rule_id: snowflakes.Snowflake = attrs.field()
    rule_trigger_type: int | auto_mod.AutoModTriggerType | None = attrs.field(repr=False)
    user_id: snowflakes.Snowflake = attrs.field(repr=False)
    channel_id: snowflakes.Snowflake | None = attrs.field(repr=False)
    message_id: snowflakes.Snowflake | None = attrs.field(repr=False)
    alert_system_message_id: snowflakes.Snowflake | None = attrs.field(repr=False)
    content: str | None = attrs.field(repr=False)
    matched_keyword: str | None = attrs.field(repr=False)
    matched_content: str | None = attrs.field(repr=False)
