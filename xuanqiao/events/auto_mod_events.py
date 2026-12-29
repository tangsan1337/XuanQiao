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
    from xuanqiao._typing_facade import auto_mod
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import traits


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_CONFIGURATION, intents.Intents.AUTO_MODERATION_EXECUTION)
class AutoModEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for AutoMod events."""

    __slots__: typing.Sequence[str] = ()


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_CONFIGURATION)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutoModRuleCreateEvent(AutoModEvent):
    """An AutoMod rule was created."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    rule: auto_mod.AutoModRule = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.rule.app

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_CONFIGURATION)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutoModRuleUpdateEvent(AutoModEvent):
    """An AutoMod rule was updated."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    rule: auto_mod.AutoModRule = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.rule.app

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_CONFIGURATION)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutoModRuleDeleteEvent(AutoModEvent):
    """An AutoMod rule was deleted."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    rule: auto_mod.AutoModRule = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.rule.app

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value


@base_events.requires_intents(intents.Intents.AUTO_MODERATION_EXECUTION)
@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutoModActionExecutionEvent(AutoModEvent):
    """An AutoMod action was executed."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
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
