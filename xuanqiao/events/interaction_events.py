# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Interaction creation events."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "AutocompleteInteractionCreateEvent",
    "CommandInteractionCreateEvent",
    "ComponentInteractionCreateEvent",
    "InteractionCreateEvent",
    "ModalInteractionCreateEvent",
)

import typing

import attrs
import typing_extensions

from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import base_interactions
    from xuanqiao._typing_facade import command_interactions
    from xuanqiao._typing_facade import component_interactions
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import modal_interactions
    from xuanqiao._typing_facade import traits


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class InteractionCreateEvent(shard_events.ShardEvent):
    """An interaction was created."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _interaction: base_interactions.PartialInteraction = attrs.field(alias="interaction", repr=True)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.interaction.app

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def interaction(self) -> base_interactions.PartialInteraction:
        return self._interaction

    @interaction.setter
    def interaction(self, value: base_interactions.PartialInteraction) -> None:
        self._interaction = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class CommandInteractionCreateEvent(InteractionCreateEvent):
    """A command interaction was created."""

    @property
    def interaction(self) -> command_interactions.CommandInteraction:
        return typing.cast("command_interactions.CommandInteraction", self._interaction)

    @interaction.setter
    def interaction(self, value: base_interactions.PartialInteraction) -> None:
        self._interaction = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ComponentInteractionCreateEvent(InteractionCreateEvent):
    """A component interaction was created."""

    @property
    def interaction(self) -> component_interactions.ComponentInteraction:
        return typing.cast("component_interactions.ComponentInteraction", self._interaction)

    @interaction.setter
    def interaction(self, value: base_interactions.PartialInteraction) -> None:
        self._interaction = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutocompleteInteractionCreateEvent(InteractionCreateEvent):
    """An autocomplete interaction was created."""

    @property
    def interaction(self) -> command_interactions.AutocompleteInteraction:
        return typing.cast("command_interactions.AutocompleteInteraction", self._interaction)

    @interaction.setter
    def interaction(self, value: base_interactions.PartialInteraction) -> None:
        self._interaction = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ModalInteractionCreateEvent(InteractionCreateEvent):
    """A modal submit interaction was created."""

    @property
    def interaction(self) -> modal_interactions.ModalInteraction:
        return typing.cast("modal_interactions.ModalInteraction", self._interaction)

    @interaction.setter
    def interaction(self, value: base_interactions.PartialInteraction) -> None:
        self._interaction = value
