# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: internal.types."""

from __future__ import annotations

import typing as t

if t.TYPE_CHECKING:
    import xuanqiao
    from xuanqiao import di
    from xuanqiao.command.abc import Client
    from xuanqiao.command.abc import Hookable
    from xuanqiao.command.abc import HookResult
    from xuanqiao.command.abc import OptionParams
    from xuanqiao.command.abc.concurrency_limiting import HasConcurrencyLimiter
    from xuanqiao.command.client import GatewayClientBase
    from xuanqiao.command.client import RESTClientBase
    from xuanqiao.command.command import SlashCommand
    from xuanqiao.command.command import SlashGroup
    from xuanqiao.command.context import AutocompleteData
    from xuanqiao.command.context import Context
    from xuanqiao.command.locale import CommandLocaleRequest
    from xuanqiao.command.locale import CustomLocaleRequest
    from xuanqiao.command.locale import LocaleResponse
    from xuanqiao.command.locale import OptionLocaleRequest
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
