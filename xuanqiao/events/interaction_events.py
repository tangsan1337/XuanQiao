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
    from xuanqiao import traits
    from xuanqiao.api import shard as gateway_shard
    from xuanqiao.interactions import base_interactions
    from xuanqiao.interactions import command_interactions
    from xuanqiao.interactions import component_interactions
    from xuanqiao.interactions import modal_interactions


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class InteractionCreateEvent(shard_events.ShardEvent):
    """An interaction was created."""

    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    interaction: base_interactions.PartialInteraction = attrs.field(repr=True)

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.interaction.app


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class CommandInteractionCreateEvent(InteractionCreateEvent):
    """A command interaction was created."""

    interaction: command_interactions.CommandInteraction = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ComponentInteractionCreateEvent(InteractionCreateEvent):
    """A component interaction was created."""

    interaction: component_interactions.ComponentInteraction = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class AutocompleteInteractionCreateEvent(InteractionCreateEvent):
    """An autocomplete interaction was created."""

    interaction: command_interactions.AutocompleteInteraction = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ModalInteractionCreateEvent(InteractionCreateEvent):
    """A modal submit interaction was created."""

    interaction: modal_interactions.ModalInteraction = attrs.field(repr=True)
