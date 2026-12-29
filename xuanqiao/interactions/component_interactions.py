# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Component interaction models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "COMPONENT_RESPONSE_TYPES",
    "ComponentInteraction",
    "ComponentInteractionMetadata",
    "ComponentResponseTypesT",
)

import typing

import attrs

from xuanqiao.interactions import base_interactions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import components_
    from xuanqiao._typing_facade import messages
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import special_endpoints

_DEFERRED_TYPES: typing.AbstractSet[_DeferredTypesT] = frozenset(
    [base_interactions.ResponseType.DEFERRED_MESSAGE_CREATE, base_interactions.ResponseType.DEFERRED_MESSAGE_UPDATE]
)
_DeferredTypesT = typing.Literal[
    base_interactions.ResponseType.DEFERRED_MESSAGE_CREATE, 5, base_interactions.ResponseType.DEFERRED_MESSAGE_UPDATE, 6
]
_IMMEDIATE_TYPES: typing.AbstractSet[_ImmediateTypesT] = frozenset(
    [base_interactions.ResponseType.MESSAGE_CREATE, base_interactions.ResponseType.MESSAGE_UPDATE]
)
_ImmediateTypesT = typing.Literal[
    base_interactions.ResponseType.MESSAGE_CREATE, 4, base_interactions.ResponseType.MESSAGE_UPDATE, 7
]
COMPONENT_RESPONSE_TYPES: typing.Final[typing.AbstractSet[ComponentResponseTypesT]] = frozenset(
    [*_DEFERRED_TYPES, *_IMMEDIATE_TYPES]
)
ComponentResponseTypesT = _ImmediateTypesT | _DeferredTypesT


@attrs.define(unsafe_hash=True, weakref_slot=False)
class ComponentInteraction(
    base_interactions.MessageResponseMixin[ComponentResponseTypesT], base_interactions.ModalResponseMixin
):
    """An interaction triggered by a message component."""

    component_type: components_.ComponentType | int = attrs.field(eq=False)
    custom_id: str = attrs.field(eq=False)
    values: typing.Sequence[str] = attrs.field(eq=False)
    resolved: base_interactions.ResolvedOptionData | None = attrs.field(eq=False, hash=False, repr=False)
    message: messages.Message = attrs.field(eq=False, repr=False)

    def build_response(self, type_: _ImmediateTypesT, /) -> special_endpoints.InteractionMessageBuilder:
        """Create an immediate message response builder."""
        if type_ not in _IMMEDIATE_TYPES:
            msg = "Invalid type passed for an immediate response"
            raise ValueError(msg)
        return self.app.rest.interaction_message_builder(type_)

    def build_deferred_response(self, type_: _DeferredTypesT, /) -> special_endpoints.InteractionDeferredBuilder:
        """Create a deferred message response builder."""
        if type_ not in _DEFERRED_TYPES:
            msg = "Invalid type passed for a deferred response"
            raise ValueError(msg)
        return self.app.rest.interaction_deferred_builder(type_)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ComponentInteractionMetadata(base_interactions.PartialInteractionMetadata):
    """Metadata for messages produced by component interactions."""

    original_response_message_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    interacted_message_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
