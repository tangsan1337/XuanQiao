# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Stage instance gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "StageInstanceCreateEvent",
    "StageInstanceDeleteEvent",
    "StageInstanceEvent",
    "StageInstanceUpdateEvent",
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
    from xuanqiao._typing_facade import StageInstance
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import traits


@base_events.requires_intents(intents.Intents.GUILDS)
class StageInstanceEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for stage instance events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.stage_instance.app

    @property
    @abc.abstractmethod
    def stage_instance(self) -> StageInstance:
        """Stage instance affected by this event."""


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class StageInstanceCreateEvent(StageInstanceEvent):
    """Stage instance was created."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _stage_instance: StageInstance = attrs.field(alias="stage_instance")

    @property
    def stage_instance(self) -> StageInstance:
        return self._stage_instance

    @stage_instance.setter
    def stage_instance(self, value: StageInstance) -> None:
        self._stage_instance = value

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class StageInstanceUpdateEvent(StageInstanceEvent):
    """Stage instance was updated."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _stage_instance: StageInstance = attrs.field(alias="stage_instance")

    @property
    def stage_instance(self) -> StageInstance:
        return self._stage_instance

    @stage_instance.setter
    def stage_instance(self, value: StageInstance) -> None:
        self._stage_instance = value

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class StageInstanceDeleteEvent(StageInstanceEvent):
    """Stage instance was deleted."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _stage_instance: StageInstance = attrs.field(alias="stage_instance")

    @property
    def stage_instance(self) -> StageInstance:
        return self._stage_instance

    @stage_instance.setter
    def stage_instance(self, value: StageInstance) -> None:
        self._stage_instance = value

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value
