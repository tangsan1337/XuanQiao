# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: internal.types."""

from __future__ import annotations

import typing as t

if t.TYPE_CHECKING:
    import xuanqiao
    from xuanqiao._typing_facade import AutocompleteData
    from xuanqiao._typing_facade import Client
    from xuanqiao._typing_facade import CommandLocaleRequest
    from xuanqiao._typing_facade import Context
    from xuanqiao._typing_facade import CustomLocaleRequest
    from xuanqiao._typing_facade import GatewayClientBase
    from xuanqiao._typing_facade import HasConcurrencyLimiter
    from xuanqiao._typing_facade import Hookable
    from xuanqiao._typing_facade import HookResult
    from xuanqiao._typing_facade import LocaleResponse
    from xuanqiao._typing_facade import OptionLocaleRequest
    from xuanqiao._typing_facade import OptionParams
    from xuanqiao._typing_facade import RESTClientBase
    from xuanqiao._typing_facade import SlashCommand
    from xuanqiao._typing_facade import SlashGroup
    from xuanqiao._typing_facade import di
AppT = t.TypeVar("AppT", bound="xuanqiao.RESTAware")
ChoiceT = t.TypeVar("ChoiceT", bound="int | float | str")
ClientT = t.TypeVar("ClientT", bound="Client[t.Any]")
GatewayBotT = t.TypeVar("GatewayBotT", bound="xuanqiao.GatewayBotAware")
RESTBotT = t.TypeVar("RESTBotT", bound="xuanqiao.RESTBotAware")
GatewayClientT = t.TypeVar("GatewayClientT", bound="GatewayClientBase[t.Any]")
RESTClientT = t.TypeVar("RESTClientT", bound="RESTClientBase[t.Any]")
EventT = t.TypeVar("EventT", bound="xuanqiao.Event")
BuilderT = t.TypeVar("BuilderT", bound="xuanqiao.api.SlashCommandBuilder | xuanqiao.api.ContextMenuCommandBuilder")
ParamsT = t.TypeVar("ParamsT", bound="OptionParams[t.Any]")
HookableT = t.TypeVar("HookableT", bound="Hookable[t.Any]")
HasConcurrencyLimiterT = t.TypeVar("HasConcurrencyLimiterT", bound="HasConcurrencyLimiter[t.Any]")
EventCallbackT: t.TypeAlias = "t.Callable[[EventT], t.Coroutine[object, object, None]]"
ErrorHandlerCallbackT: t.TypeAlias = "t.Callable[[Context[ClientT], Exception], t.Awaitable[None]]"
SlashCommandLike: t.TypeAlias = "SlashCommand[ClientT] | SlashGroup[ClientT]"
CommandCallbackT: t.TypeAlias = "t.Callable[t.Concatenate[Context[ClientT], ...], t.Awaitable[None]]"
MessageCommandCallbackT: t.TypeAlias = "t.Callable[[Context[ClientT], xuanqiao.Message], t.Awaitable[None]]"
UserCommandCallbackT: t.TypeAlias = "t.Callable[[Context[ClientT], xuanqiao.User], t.Awaitable[None]]"
AutocompleteCallbackT: t.TypeAlias = "t.Callable[[AutocompleteData[ClientT, ChoiceT]], t.Awaitable[t.Sequence[ChoiceT]]] | t.Callable[[AutocompleteData[ClientT, ChoiceT]], t.Awaitable[t.Mapping[str, ChoiceT]]] | t.Callable[[AutocompleteData[ClientT, ChoiceT]], t.Awaitable[t.Sequence[xuanqiao.api.AutocompleteChoiceBuilder]]]"
ResponseBuilderT: t.TypeAlias = "xuanqiao.api.InteractionMessageBuilder | xuanqiao.api.InteractionDeferredBuilder | xuanqiao.api.InteractionModalBuilder"
HookT: t.TypeAlias = "t.Callable[[Context[ClientT]], t.Awaitable[HookResult]] | t.Callable[[Context[ClientT]], HookResult] | t.Callable[[Context[ClientT]], None] | t.Callable[[Context[ClientT]], t.Awaitable[None]]"
PostHookT: t.TypeAlias = "t.Callable[[Context[ClientT]], None] | t.Callable[[Context[ClientT]], t.Awaitable[None]]"
InjectionHookT: t.TypeAlias = "t.Callable[[Context[ClientT], di.OverridingContext], None] | t.Callable[[Context[ClientT], di.OverridingContext], t.Awaitable[None]]"
LifeCycleHookT: t.TypeAlias = "t.Callable[[ClientT], t.Awaitable[None]]"
CommandLocaleRequestT: t.TypeAlias = "t.Callable[[CommandLocaleRequest], LocaleResponse]"
OptionLocaleRequestT: t.TypeAlias = "t.Callable[[OptionLocaleRequest], LocaleResponse]"
CustomLocaleRequestT: t.TypeAlias = "t.Callable[[CustomLocaleRequest], str]"
