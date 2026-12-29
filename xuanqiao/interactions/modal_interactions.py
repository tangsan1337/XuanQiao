# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Modal submit interaction models."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("ModalInteraction", "ModalInteractionMetadata", "ModalResponseTypesT")

import typing

import attrs

from xuanqiao.interactions import base_interactions
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import components_
    from xuanqiao._typing_facade import messages
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import special_endpoints

ModalResponseTypesT = typing.Literal[
    base_interactions.ResponseType.MESSAGE_CREATE,
    4,
    base_interactions.ResponseType.DEFERRED_MESSAGE_CREATE,
    5,
    base_interactions.ResponseType.MESSAGE_UPDATE,
    7,
    base_interactions.ResponseType.DEFERRED_MESSAGE_UPDATE,
    6,
]


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ModalInteraction(base_interactions.MessageResponseMixin[ModalResponseTypesT]):
    """An interaction triggered by submitting a modal."""

    custom_id: str = attrs.field(eq=False, hash=False, repr=True)
    message: messages.Message | None = attrs.field(eq=False, repr=False)
    components: typing.Sequence[components_.ModalTopLevelComponentTypesT] = attrs.field(eq=False, hash=False, repr=True)

    def build_response(self) -> special_endpoints.InteractionMessageBuilder:
        """Create a message response builder."""
        return self.app.rest.interaction_message_builder(base_interactions.ResponseType.MESSAGE_CREATE)

    def build_deferred_response(self) -> special_endpoints.InteractionDeferredBuilder:
        """Create a deferred message response builder."""
        return self.app.rest.interaction_deferred_builder(base_interactions.ResponseType.DEFERRED_MESSAGE_CREATE)


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ModalInteractionMetadata(base_interactions.PartialInteractionMetadata):
    """Metadata for messages produced by modal interactions."""

    original_response_message_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=True)
    triggering_interaction_metadata: base_interactions.PartialInteractionMetadata = attrs.field(
        eq=False, hash=False, repr=True
    )
