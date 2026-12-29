# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""HTTP interaction server protocol and response interface."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("InteractionServer", "ListenerT", "Response")
import abc
import typing

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import base_interactions
    from xuanqiao._typing_facade import command_interactions
    from xuanqiao._typing_facade import component_interactions
    from xuanqiao._typing_facade import files_
    from xuanqiao._typing_facade import modal_interactions
    from xuanqiao._typing_facade import special_endpoints

    _InteractionT_co = typing.TypeVar("_InteractionT_co", bound=base_interactions.PartialInteraction, covariant=True)
    _ResponseT_co = typing.TypeVar("_ResponseT_co", bound=special_endpoints.InteractionResponseBuilder, covariant=True)
    _MessageResponseBuilderT = (
        special_endpoints.InteractionDeferredBuilder | special_endpoints.InteractionMessageBuilder
    )
    _ModalOrMessageResponseBuilder = _MessageResponseBuilderT | special_endpoints.InteractionModalBuilder
ListenerT = (
    typing.Callable[["_InteractionT_co"], typing.Awaitable[typing.Union["_ResponseT_co", None]]]
    | typing.Callable[["_InteractionT_co"], typing.AsyncGenerator[typing.Union["_ResponseT_co", None], None]]
)


class Response(typing.Protocol):
    """Response protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    def content_type(self) -> str | None:
        raise NotImplementedError

    @property
    def charset(self) -> str | None:
        raise NotImplementedError

    @property
    def files(self) -> typing.Sequence[files_.Resource[files_.AsyncReader]]:
        raise NotImplementedError

    @property
    def headers(self) -> typing.MutableMapping[str, str] | None:
        raise NotImplementedError

    @property
    def payload(self) -> bytes | None:
        raise NotImplementedError

    @property
    def status_code(self) -> int:
        raise NotImplementedError


class InteractionServer(abc.ABC):
    """InteractionServer protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @abc.abstractmethod
    async def on_interaction(self, body: bytes, signature: bytes, timestamp: bytes) -> Response:
        pass

    @abc.abstractmethod
    def get_listener(
        self, interaction_type: type[_InteractionT_co], /
    ) -> ListenerT[_InteractionT_co, special_endpoints.InteractionResponseBuilder] | None:
        pass

    @typing.overload
    @abc.abstractmethod
    def set_listener(
        self,
        interaction_type: type[command_interactions.CommandInteraction],
        listener: ListenerT[command_interactions.CommandInteraction, _ModalOrMessageResponseBuilder] | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @typing.overload
    @abc.abstractmethod
    def set_listener(
        self,
        interaction_type: type[component_interactions.ComponentInteraction],
        listener: ListenerT[component_interactions.ComponentInteraction, _ModalOrMessageResponseBuilder] | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @typing.overload
    @abc.abstractmethod
    def set_listener(
        self,
        interaction_type: type[command_interactions.AutocompleteInteraction],
        listener: ListenerT[
            command_interactions.AutocompleteInteraction, special_endpoints.InteractionAutocompleteBuilder
        ]
        | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @typing.overload
    @abc.abstractmethod
    def set_listener(
        self,
        interaction_type: type[modal_interactions.ModalInteraction],
        listener: ListenerT[modal_interactions.ModalInteraction, _MessageResponseBuilderT] | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @typing.overload
    @abc.abstractmethod
    def set_listener(
        self,
        interaction_type: type[_InteractionT_co],
        listener: ListenerT[_InteractionT_co, special_endpoints.InteractionResponseBuilder] | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @abc.abstractmethod
    def set_listener(
        self,
        interaction_type: type[_InteractionT_co],
        listener: ListenerT[_InteractionT_co, special_endpoints.InteractionResponseBuilder] | None,
        /,
        *,
        replace: bool = False,
    ) -> None:
        pass
