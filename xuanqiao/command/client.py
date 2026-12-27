# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: client."""

from __future__ import annotations

import logging
import typing as t

import xuanqiao
from xuanqiao.command.abc.client import Client
from xuanqiao.command.context import Context
from xuanqiao.command.errors import NoResponseIssuedError
from xuanqiao.command.events import CommandErrorEvent
from xuanqiao.command.events import StartedEvent
from xuanqiao.command.events import StoppingEvent
from xuanqiao.command.internal.sigparse import parse_event_signature
from xuanqiao.command.internal.types import GatewayBotT
from xuanqiao.command.internal.types import RESTBotT
from xuanqiao.command.plugin import GatewayPluginBase
from xuanqiao.command.plugin import RESTPluginBase

if t.TYPE_CHECKING:
    import typing_extensions as te

    from xuanqiao import di
    from xuanqiao.command import AutodeferMode
    from xuanqiao.command.internal.types import EventCallbackT
    from xuanqiao.command.internal.types import EventT
    from xuanqiao.command.internal.types import ResponseBuilderT
__all__ = (
    "GatewayClient",
    "GatewayClientBase",
    "GatewayContext",
    "GatewayPlugin",
    "RESTClient",
    "RESTClientBase",
    "RESTContext",
    "RESTPlugin",
)
T = t.TypeVar("T")
P = t.ParamSpec("P")
logger = logging.getLogger(__name__)


class GatewayClientBase(Client[GatewayBotT]):
    """The base class for an command client with Gateway support.
    This class primarily exists to allow for the creation of custom client types.

    For the default implementation of a Gateway client, see [`GatewayClient`][xuanqiao.command.client.GatewayClient].

    Parameters
    ----------
    app : xuanqiao.GatewayBotAware
        The application this client is for.
    default_enabled_guilds : t.Sequence[xuanqiao.Snowflakeish] | None
        The guilds that commands will be registered in by default
    autosync : bool
        Whether to automatically sync commands on startup
    autodefer : bool | AutodeferMode
        Whether to automatically defer responses
        This applies to all commands, and can be overridden on a per-command basis.
    default_permissions : xuanqiao.Permissions | xuanqiao.UndefinedType
        The default permissions for commands
        This applies to all commands, and can be overridden on a per-command basis.
    is_nsfw : bool
        Whether commands are NSFW
        This applies to all commands, and can be overridden on a per-command basis.
    integration_types : t.Sequence[xuanqiao.ApplicationIntegrationType]
        The integration types that commands will support the installation of
        This applies to all commands, and can be overridden on a per-command basis.
    invocation_contexts : t.Sequence[xuanqiao.ApplicationContextType]
        The context types that commands can be invoked in
        This applies to all commands, and can be overridden on a per-command basis
    provided_locales : t.Sequence[xuanqiao.Locale] | None
        The locales that will be provided to the client by locale provider callbacks
    injector : di.Client | None
        If you already have an injector instance, you may pass it here.
        Otherwise, a new one will be created by default.
    """

    __slots__: t.Sequence[str] = ()

    def __init__(
        self,
        app: GatewayBotT,
        *,
        default_enabled_guilds: t.Sequence[xuanqiao.Snowflakeish | xuanqiao.PartialGuild]
        | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
        autosync: bool = True,
        autodefer: bool | AutodeferMode = True,
        default_permissions: xuanqiao.Permissions | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
        is_nsfw: bool = False,
        integration_types: t.Sequence[xuanqiao.ApplicationIntegrationType] = [
            xuanqiao.ApplicationIntegrationType.GUILD_INSTALL
        ],
        invocation_contexts: t.Sequence[xuanqiao.ApplicationContextType] = [
            xuanqiao.ApplicationContextType.GUILD,
            xuanqiao.ApplicationContextType.PRIVATE_CHANNEL,
            xuanqiao.ApplicationContextType.BOT_DM,
        ],
        provided_locales: t.Sequence[xuanqiao.Locale] | None = None,
        injector: di.abc.Client | None = None,
    ) -> None:
        super().__init__(
            app,
            default_enabled_guilds=default_enabled_guilds,
            autosync=autosync,
            autodefer=autodefer,
            default_permissions=default_permissions,
            is_nsfw=is_nsfw,
            integration_types=integration_types,
            invocation_contexts=invocation_contexts,
            provided_locales=provided_locales,
            injector=injector,
        )
        self.app.event_manager.subscribe(xuanqiao.StartedEvent, self._on_gatewaybot_startup)
        self.app.event_manager.subscribe(xuanqiao.StoppingEvent, self._on_gatewaybot_shutdown)
        self.app.event_manager.subscribe(xuanqiao.InteractionCreateEvent, self._on_gatewaybot_interaction_create)

    @property
    def is_rest(self) -> bool:
        """Whether this client is a REST client."""
        return False

    @property
    def cache(self) -> xuanqiao.api.Cache:
        """The cache for this client."""
        return self.app.cache

    async def _on_gatewaybot_startup(self, event: xuanqiao.StartedEvent) -> None:
        await self._on_startup()
        self.app.event_manager.dispatch(StartedEvent(self), return_tasks=False)

    async def _on_gatewaybot_shutdown(self, event: xuanqiao.StoppingEvent) -> None:
        await self._on_shutdown()
        self.app.event_manager.dispatch(StoppingEvent(self), return_tasks=False)

    async def _on_gatewaybot_interaction_create(self, event: xuanqiao.InteractionCreateEvent) -> None:
        if isinstance(event.interaction, xuanqiao.CommandInteraction):
            await self.on_command_interaction(event.interaction)
        elif isinstance(event.interaction, xuanqiao.AutocompleteInteraction):
            await self.on_autocomplete_interaction(event.interaction)

    async def _on_error(self, ctx: Context[te.Self], exception: Exception) -> None:
        if not self.app.event_manager.get_listeners(CommandErrorEvent):
            return await super()._on_error(ctx, exception)
        self.app.event_manager.dispatch(CommandErrorEvent(self, ctx, exception), return_tasks=False)
        return None

    def subscribe(self, event_type: type[EventT], callback: EventCallbackT[EventT]) -> None:
        """Subscribe to an event.

        Parameters
        ----------
        event_type : type[EventT]
            The event type to subscribe to.

            `EventT` must be a subclass of `xuanqiao.events.base_events.Event`.
        callback : t.Callable[EventT], t.Awaitable[None]]
            The callback to call when the event is dispatched.
        """
        self.app.event_manager.subscribe(event_type, callback)
        self._track_subscription(lambda: self.unsubscribe(event_type, callback))

    def unsubscribe(self, event_type: type[EventT], callback: EventCallbackT[EventT]) -> None:
        """Unsubscribe from an event.

        Parameters
        ----------
        event_type : type[EventT]
            The event type to unsubscribe from.
        callback : t.Callable[[EventT], t.Awaitable[None]]
            The callback to unsubscribe.
        """
        self.app.event_manager.unsubscribe(event_type, callback)

    def listen(self, *event_types: type[EventT]) -> t.Callable[[EventCallbackT[EventT]], EventCallbackT[EventT]]:
        """Generate a decorator to subscribe a callback to an event type.

        This is a second-order decorator.

        Parameters
        ----------
        *event_types : type[EventT]
            The event types to subscribe to. If not provided, the event type will be inferred
            instead from the type hints on the function signature.

            `EventT` must be a subclass of `xuanqiao.events.base_events.Event`.

        Returns
        -------
        t.Callable[t.Callable[[EventT], t.Awaitable[None]]], t.Callable[[EventT], t.Awaitable[None]]]
            A decorator for a coroutine function that passes it to
            `EventManager.subscribe` before returning the function
            reference.
        """

        def decorator(func: EventCallbackT[EventT]) -> EventCallbackT[EventT]:
            types = event_types or parse_event_signature(func)
            for event_type in types:
                self.subscribe(event_type, func)
            return func

        return decorator


class RESTClientBase(Client[RESTBotT]):
    """The base class for an command client with REST support.
    This class primarily exists to allow for the creation of custom client types.

    For the default implementation of a REST client, see [`RESTClient`][xuanqiao.command.client.RESTClient].

    !!! warning
        The client will take over the `xuanqiao.CommandInteraction` and `xuanqiao.AutocompleteInteraction` listeners of the passed bot.

    Parameters
    ----------
    app : xuanqiao.GatewayBotAware
        The application this client is for.
    default_enabled_guilds : t.Sequence[xuanqiao.Snowflakeish | xuanqiao.PartialGuild] | None
        The guilds that commands will be registered in by default
    autosync : bool
        Whether to automatically sync commands on startup
    autodefer : bool | AutodeferMode
        Whether to automatically defer responses
        This applies to all commands, and can be overridden on a per-command basis.
    default_permissions : xuanqiao.Permissions | xuanqiao.UndefinedType
        The default permissions for commands
        This applies to all commands, and can be overridden on a per-command basis.
    is_nsfw : bool
        Whether commands are NSFW
        This applies to all commands, and can be overridden on a per-command basis.
    integration_types : t.Sequence[xuanqiao.ApplicationIntegrationType]
        The integration types that commands will support the installation of
        This applies to all commands, and can be overridden on a per-command basis.
    invocation_contexts : t.Sequence[xuanqiao.ApplicationContextType]
        The context types that commands can be invoked in
        This applies to all commands, and can be overridden on a per-command basis
    provided_locales : t.Sequence[xuanqiao.Locale] | None
        The locales that will be provided to the client by locale provider callbacks
    injector : di.abc.Client | None
        If you already have an injector instance, you may pass it here.
        Otherwise, a new one will be created by default.
    """

    __slots__: t.Sequence[str] = ()

    def __init__(
        self,
        app: RESTBotT,
        *,
        default_enabled_guilds: t.Sequence[xuanqiao.Snowflakeish | xuanqiao.PartialGuild]
        | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
        autosync: bool = True,
        autodefer: bool | AutodeferMode = True,
        default_permissions: xuanqiao.Permissions | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
        integration_types: t.Sequence[xuanqiao.ApplicationIntegrationType] = [
            xuanqiao.ApplicationIntegrationType.GUILD_INSTALL
        ],
        invocation_contexts: t.Sequence[xuanqiao.ApplicationContextType] = [
            xuanqiao.ApplicationContextType.GUILD,
            xuanqiao.ApplicationContextType.PRIVATE_CHANNEL,
            xuanqiao.ApplicationContextType.BOT_DM,
        ],
        is_nsfw: bool = False,
        provided_locales: t.Sequence[xuanqiao.Locale] | None = None,
        injector: di.abc.Client | None = None,
    ) -> None:
        super().__init__(
            app,
            default_enabled_guilds=default_enabled_guilds,
            autosync=autosync,
            autodefer=autodefer,
            default_permissions=default_permissions,
            is_nsfw=is_nsfw,
            integration_types=integration_types,
            invocation_contexts=invocation_contexts,
            provided_locales=provided_locales,
            injector=injector,
        )
        self.app.add_startup_callback(self._on_restbot_startup)
        self.app.add_shutdown_callback(self._on_restbot_shutdown)
        self.app.interaction_server.set_listener(
            xuanqiao.CommandInteraction, self._on_restbot_interaction_create, replace=True
        )
        self.app.interaction_server.set_listener(
            xuanqiao.AutocompleteInteraction, self._on_restbot_autocomplete_interaction_create, replace=True
        )

    @property
    def is_rest(self) -> bool:
        """Whether this client is a REST client."""
        return True

    async def _on_restbot_startup(self, bot: xuanqiao.RESTBotAware) -> None:
        await self._on_startup()
        await self.on_restbot_startup(bot)

    async def on_restbot_startup(self, bot: xuanqiao.RESTBotAware) -> None:
        """A function that is called when the client is started.

        Parameters
        ----------
        bot : xuanqiao.RESTBotAware
            The bot that was started.
        """

    async def _on_restbot_shutdown(self, bot: xuanqiao.RESTBotAware) -> None:
        await self._on_shutdown()
        await self.on_restbot_shutdown(bot)

    async def on_restbot_shutdown(self, bot: xuanqiao.RESTBotAware) -> None:
        """A function that is called when the client is shut down.

        Parameters
        ----------
        bot : xuanqiao.RESTBotAware
            The bot that was shut down.
        """

    async def _on_restbot_interaction_create(self, interaction: xuanqiao.CommandInteraction) -> ResponseBuilderT:
        builder = await self.on_command_interaction(interaction)
        if builder is None:
            msg = f"No response was issued to interaction for command: {interaction.command_name} ({interaction.command_type})."
            raise NoResponseIssuedError(msg)
        return builder

    async def _on_restbot_autocomplete_interaction_create(
        self, interaction: xuanqiao.AutocompleteInteraction
    ) -> xuanqiao.api.InteractionAutocompleteBuilder:
        builder = await self.on_autocomplete_interaction(interaction)
        if builder is None:
            msg = f"No response was issued to autocomplete request for command: {interaction.command_name} ({interaction.command_type})."
            raise NoResponseIssuedError(msg)
        return builder


class GatewayClient(GatewayClientBase[xuanqiao.GatewayBotAware]):
    """The default gateway client implementation. Effectively an alias for [`command.GatewayClientBase[xuanqiao.GatewayBotAware]`][xuanqiao.command.client.GatewayClientBase].

    If you want to use a RESTBot, use [`RESTClient`][xuanqiao.command.client.RESTClient] instead.

    Parameters
    ----------
    app : xuanqiao.GatewayBotAware
        The application this client is for.
    default_enabled_guilds : t.Sequence[xuanqiao.Snowflakeish] | None
        The guilds that commands will be registered in by default
    autosync : bool
        Whether to automatically sync commands on startup
    autodefer : bool | AutodeferMode
        Whether to automatically defer responses
        This applies to all commands, and can be overridden on a per-command basis.
    default_permissions : xuanqiao.Permissions | xuanqiao.UndefinedType
        The default permissions for commands
        This applies to all commands, and can be overridden on a per-command basis.
    is_nsfw : bool
        Whether commands are NSFW
        This applies to all commands, and can be overridden on a per-command basis.
    integration_types : t.Sequence[xuanqiao.ApplicationIntegrationType]
        The integration types that commands will support the installation of
        This applies to all commands, and can be overridden on a per-command basis.
    invocation_contexts : t.Sequence[xuanqiao.ApplicationContextType]
        The context types that commands can be invoked in
        This applies to all commands, and can be overridden on a per-command basis
    provided_locales : t.Sequence[xuanqiao.Locale] | None
        The locales that will be provided to the client by locale provider callbacks
    injector : di.Client | None
        If you already have an injector instance, you may pass it here.
        Otherwise, a new one will be created by default.

    Example
    --------
    ```py
    import xuanqiao
    from xuanqiao import command

    bot = xuanqiao.GatewayBot("TOKEN")
    client = command.GatewayClient(bot)
    ```
    """

    __slots__: t.Sequence[str] = ()


class RESTClient(RESTClientBase[xuanqiao.RESTBotAware]):
    """The default REST client implementation. Effectively an alias for [`command.RESTClientBase[xuanqiao.RESTBotAware]`][xuanqiao.command.client.RESTClientBase].

    If you want to use GatewayBot, use [`GatewayClient`][xuanqiao.command.client.GatewayClient] instead.

    Parameters
    ----------
    app : xuanqiao.GatewayBotAware
        The application this client is for.
    default_enabled_guilds : t.Sequence[xuanqiao.Snowflakeish | xuanqiao.PartialGuild] | None
        The guilds that commands will be registered in by default
    autosync : bool
        Whether to automatically sync commands on startup
    autodefer : bool | AutodeferMode
        Whether to automatically defer responses
        This applies to all commands, and can be overridden on a per-command basis.
    default_permissions : xuanqiao.Permissions | xuanqiao.UndefinedType
        The default permissions for commands
        This applies to all commands, and can be overridden on a per-command basis.
    is_nsfw : bool
        Whether commands are NSFW
        This applies to all commands, and can be overridden on a per-command basis.
    integration_types : t.Sequence[xuanqiao.ApplicationIntegrationType]
        The integration types that commands will support the installation of
        This applies to all commands, and can be overridden on a per-command basis.
    invocation_contexts : t.Sequence[xuanqiao.ApplicationContextType]
        The context types that commands can be invoked in
        This applies to all commands, and can be overridden on a per-command basis
    provided_locales : t.Sequence[xuanqiao.Locale] | None
        The locales that will be provided to the client by locale provider callbacks
    injector : di.abc.Client | None
        If you already have an injector instance, you may pass it here.
        Otherwise, a new one will be created by default.


    Example
    --------
    ```py
    import xuanqiao
    from xuanqiao import command

    bot = xuanqiao.RESTBot("TOKEN")
    client = command.RESTClient(bot)
    ```

    !!! warning
        The client will take over the `xuanqiao.CommandInteraction` and `xuanqiao.AutocompleteInteraction` listeners of the passed bot.
    """

    __slots__: t.Sequence[str] = ()


GatewayContext = Context[GatewayClient]
"A context using the default gateway client implementation. An alias for [`command.Context[command.GatewayClient]`][xuanqiao.command.context.base.Context]."
RESTContext = Context[RESTClient]
"A context using the default REST client implementation. An alias for [`command.Context[command.RESTClient]`][xuanqiao.command.context.base.Context]."
RESTPlugin = RESTPluginBase[RESTClient]
"A plugin using the default REST client implementation. An alias for [`command.RESTPluginBase[command.RESTClient]`][xuanqiao.command.plugin.RESTPluginBase]."
GatewayPlugin = GatewayPluginBase[GatewayClient]
"An alias for [`command.GatewayPluginBase[command.GatewayClient]`][xuanqiao.command.plugin.GatewayPluginBase]."
