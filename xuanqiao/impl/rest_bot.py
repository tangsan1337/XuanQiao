# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""REST-only bot client implementation."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("RESTBot",)

import asyncio
import logging
import sys
import typing

import typing_extensions

from xuanqiao import applications
from xuanqiao import errors
from xuanqiao import observability
from xuanqiao import traits
from xuanqiao.api import interaction_server as interaction_server_
from xuanqiao.impl import config as config_impl
from xuanqiao.impl import entity_factory as entity_factory_impl
from xuanqiao.impl import interaction_server as interaction_server_impl
from xuanqiao.impl import rest as rest_impl
from xuanqiao.internal import aio
from xuanqiao.internal import signals
from xuanqiao.internal import ux

if typing.TYPE_CHECKING:
    import concurrent.futures
    import os
    import socket as socket_
    import ssl

    from xuanqiao.api import entity_factory as entity_factory_api
    from xuanqiao.api import rest as rest_api
    from xuanqiao.api import special_endpoints
    from xuanqiao.interactions import base_interactions
    from xuanqiao.interactions import command_interactions
    from xuanqiao.interactions import component_interactions
    from xuanqiao.interactions import modal_interactions

    _InteractionT_co = typing.TypeVar("_InteractionT_co", bound=base_interactions.PartialInteraction, covariant=True)
    _MessageResponseBuilderT = (
        special_endpoints.InteractionDeferredBuilder | special_endpoints.InteractionMessageBuilder
    )
    _ModalOrMessageResponseBuilderT = _MessageResponseBuilderT | special_endpoints.InteractionModalBuilder

_LOGGER: typing.Final[logging.Logger] = logging.getLogger("xuanqiao.rest_bot")


class RESTBot(traits.RESTBotAware, interaction_server_.InteractionServer):
    """Application client without a gateway connection."""

    __slots__: typing.Sequence[str] = (
        "_close_event",
        "_entity_factory",
        "_executor",
        "_http_settings",
        "_is_closing",
        "_metrics",
        "_on_shutdown",
        "_on_startup",
        "_proxy_settings",
        "_rest",
        "_server",
    )

    @typing.overload
    def __init__(
        self,
        token: rest_api.TokenStrategy,
        *,
        public_key: bytes | str | None = None,
        allow_color: bool = True,
        banner: str | None = "xuanqiao",
        suppress_optimization_warning: bool = False,
        executor: concurrent.futures.Executor | None = None,
        force_color: bool = False,
        http_settings: config_impl.HTTPSettings | None = None,
        logs: str | int | dict[str, object] | os.PathLike[str] | None = "INFO",
        max_rate_limit: float = 300.0,
        max_retries: int = 3,
        proxy_settings: config_impl.ProxySettings | None = None,
        rest_url: str | None = None,
    ) -> None: ...

    @typing.overload
    def __init__(
        self,
        token: str,
        token_type: str | applications.TokenType = applications.TokenType.BOT,
        public_key: bytes | str | None = None,
        *,
        allow_color: bool = True,
        banner: str | None = "xuanqiao",
        suppress_optimization_warning: bool = False,
        executor: concurrent.futures.Executor | None = None,
        force_color: bool = False,
        http_settings: config_impl.HTTPSettings | None = None,
        logs: str | int | dict[str, object] | os.PathLike[str] | None = "INFO",
        max_rate_limit: float = 300.0,
        max_retries: int = 3,
        proxy_settings: config_impl.ProxySettings | None = None,
        rest_url: str | None = None,
    ) -> None: ...

    def __init__(
        self,
        token: str | rest_api.TokenStrategy,
        token_type: applications.TokenType | str | None = None,
        public_key: bytes | str | None = None,
        *,
        allow_color: bool = True,
        banner: str | None = "xuanqiao",
        suppress_optimization_warning: bool = False,
        executor: concurrent.futures.Executor | None = None,
        force_color: bool = False,
        http_settings: config_impl.HTTPSettings | None = None,
        logs: str | int | dict[str, object] | os.PathLike[str] | None = "INFO",
        max_rate_limit: float = 300.0,
        max_retries: int = 3,
        proxy_settings: config_impl.ProxySettings | None = None,
        rest_url: str | None = None,
    ) -> None:
        if isinstance(public_key, str):
            public_key = bytes.fromhex(public_key)
        if isinstance(token, str):
            token = token.strip()
            if token_type is None:
                token_type = applications.TokenType.BOT
        ux.init_logging(logs, allow_color=allow_color, force_color=force_color)
        self.print_banner(banner, allow_color=allow_color, force_color=force_color)
        ux.warn_if_not_optimized(suppress=suppress_optimization_warning)
        self._close_event: asyncio.Event | None = None
        self._executor = executor
        self._http_settings = http_settings if http_settings is not None else config_impl.HTTPSettings()
        self._is_closing = False
        self._on_shutdown: list[typing.Callable[[RESTBot], typing.Coroutine[object, object, None]]] = []
        self._on_startup: list[typing.Callable[[RESTBot], typing.Coroutine[object, object, None]]] = []
        self._proxy_settings = proxy_settings if proxy_settings is not None else config_impl.ProxySettings()
        self._entity_factory = entity_factory_impl.EntityFactoryImpl(self)
        self._metrics = observability.MetricsRegistry()
        self._rest = rest_impl.RESTClientImpl(
            cache=None,
            entity_factory=self._entity_factory,
            executor=self._executor,
            http_settings=self._http_settings,
            max_rate_limit=max_rate_limit,
            max_retries=max_retries,
            metrics=self._metrics,
            proxy_settings=self._proxy_settings,
            rest_url=rest_url,
            token=token,
            token_type=token_type,
        )
        self._server = interaction_server_impl.InteractionServer(
            entity_factory=self._entity_factory, public_key=public_key, rest_client=self._rest
        )

    @property
    @typing_extensions.override
    def is_alive(self) -> bool:
        return self._close_event is not None

    @property
    @typing_extensions.override
    def interaction_server(self) -> interaction_server_.InteractionServer:
        return self._server

    @property
    def metrics(self) -> observability.MetricsRegistry:
        return self._metrics

    @property
    @typing_extensions.override
    def on_shutdown(self) -> typing.Sequence[typing.Callable[[RESTBot], typing.Coroutine[object, object, None]]]:
        return self._on_shutdown.copy()

    @property
    @typing_extensions.override
    def on_startup(self) -> typing.Sequence[typing.Callable[[RESTBot], typing.Coroutine[object, object, None]]]:
        return self._on_startup.copy()

    @property
    @typing_extensions.override
    def rest(self) -> rest_api.RESTClient:
        return self._rest

    @property
    @typing_extensions.override
    def entity_factory(self) -> entity_factory_api.EntityFactory:
        return self._entity_factory

    @property
    @typing_extensions.override
    def http_settings(self) -> config_impl.HTTPSettings:
        return self._http_settings

    @property
    @typing_extensions.override
    def proxy_settings(self) -> config_impl.ProxySettings:
        return self._proxy_settings

    @property
    @typing_extensions.override
    def executor(self) -> concurrent.futures.Executor | None:
        return self._executor

    @staticmethod
    def print_banner(
        banner: str | None, *, allow_color: bool, force_color: bool, extra_args: dict[str, str] | None = None
    ) -> None:
        """Print the startup banner if configured."""
        ux.print_banner(banner, allow_color=allow_color, force_color=force_color, extra_args=extra_args)

    @typing_extensions.override
    def add_shutdown_callback(
        self, callback: typing.Callable[[RESTBot], typing.Coroutine[object, object, None]], /
    ) -> None:
        self._on_shutdown.append(callback)

    @typing_extensions.override
    def remove_shutdown_callback(
        self, callback: typing.Callable[[RESTBot], typing.Coroutine[object, object, None]], /
    ) -> None:
        self._on_shutdown.remove(callback)

    @typing_extensions.override
    def add_startup_callback(
        self, callback: typing.Callable[[RESTBot], typing.Coroutine[object, object, None]], /
    ) -> None:
        self._on_startup.append(callback)

    @typing_extensions.override
    def remove_startup_callback(
        self, callback: typing.Callable[[RESTBot], typing.Coroutine[object, object, None]], /
    ) -> None:
        self._on_startup.remove(callback)

    @typing_extensions.override
    async def close(self) -> None:
        if not self._close_event:
            msg = "Cannot close an inactive bot"
            raise errors.ComponentStateConflictError(msg)
        if self._is_closing:
            await self.join()
            return
        _LOGGER.info("bot requested to shut down")
        self._is_closing = True
        await self._server.close()
        try:
            for callback in self._on_shutdown:
                await callback(self)
        finally:
            await self._rest.close()
            self._close_event.set()
            self._close_event = None
            self._is_closing = False
            _LOGGER.info("bot shut down")

    @typing_extensions.override
    async def join(self) -> None:
        if not self._close_event:
            msg = "Cannot wait for an inactive bot to join"
            raise errors.ComponentStateConflictError(msg)
        await self._close_event.wait()

    @typing_extensions.override
    async def on_interaction(self, body: bytes, signature: bytes, timestamp: bytes) -> interaction_server_.Response:
        return await self._server.on_interaction(body, signature, timestamp)

    @typing_extensions.override
    def run(
        self,
        *,
        asyncio_debug: bool = False,
        backlog: int = 128,
        check_for_updates: bool = True,
        close_loop: bool = True,
        close_passed_executor: bool = False,
        coroutine_tracking_depth: int | None = None,
        enable_signal_handlers: bool | None = None,
        host: str | typing.Sequence[str] | None = None,
        loop_factory: typing.Callable[[], asyncio.AbstractEventLoop] | None = None,
        path: str | None = None,
        port: int | None = None,
        propagate_interrupts: bool = False,
        reuse_address: bool | None = None,
        reuse_port: bool | None = None,
        shutdown_timeout: float = 60.0,
        socket: socket_.socket | None = None,
        ssl_context: ssl.SSLContext | None = None,
    ) -> None:
        """Run the bot until interrupted."""
        if self.is_alive:
            msg = "Cannot start a bot that's already active"
            raise errors.ComponentStateConflictError(msg)
        loop = aio.get_or_make_loop(loop_factory=loop_factory)
        if asyncio_debug:
            loop.set_debug(True)
        if coroutine_tracking_depth is not None:
            try:
                sys.set_coroutine_origin_tracking_depth(coroutine_tracking_depth)
            except AttributeError:
                _LOGGER.log(ux.TRACE, "cannot set coroutine tracking depth for sys, no functionality exists for this")
        with signals.handle_interrupts(
            enabled=enable_signal_handlers, loop=loop, propagate_interrupts=propagate_interrupts
        ):
            try:
                loop.run_until_complete(
                    self.start(
                        backlog=backlog,
                        check_for_updates=check_for_updates,
                        host=host,
                        port=port,
                        path=path,
                        reuse_address=reuse_address,
                        reuse_port=reuse_port,
                        socket=socket,
                        shutdown_timeout=shutdown_timeout,
                        ssl_context=ssl_context,
                    )
                )
                loop.run_until_complete(self.join())
            finally:
                try:
                    if self._close_event:
                        if self._is_closing:
                            loop.run_until_complete(self._close_event.wait())
                        else:
                            loop.run_until_complete(self.close())
                    if close_passed_executor and self._executor:
                        _LOGGER.debug("shutting down executor %s", self._executor)
                        self._executor.shutdown(wait=True)
                        self._executor = None
                    if close_loop:
                        aio.destroy_loop(loop, _LOGGER)
                    _LOGGER.info("successfully terminated")
                except errors.XuanQiaoInterrupt:
                    _LOGGER.warning("forcefully terminated")
                    raise

    @typing_extensions.override
    async def start(
        self,
        *,
        backlog: int = 128,
        check_for_updates: bool = True,
        host: str | typing.Sequence[str] | None = None,
        port: int | None = None,
        path: str | None = None,
        reuse_address: bool | None = None,
        reuse_port: bool | None = None,
        socket: socket_.socket | None = None,
        shutdown_timeout: float = 60.0,
        ssl_context: ssl.SSLContext | None = None,
    ) -> None:
        """Start the REST bot and its interaction server."""
        if self.is_alive:
            msg = "Cannot start an already active interaction server"
            raise errors.ComponentStateConflictError(msg)
        self._is_closing = False
        self._close_event = asyncio.Event()
        if check_for_updates:
            _ = asyncio.create_task(  # noqa: RUF006
                ux.check_for_updates(self._http_settings, self._proxy_settings), name="check for package updates"
            )
        self._rest.start()
        try:
            for callback in self._on_startup:
                await callback(self)
        except Exception:
            await self._rest.close()
            raise
        await self._server.start(
            backlog=backlog,
            host=host,
            port=port,
            path=path,
            reuse_address=reuse_address,
            reuse_port=reuse_port,
            socket=socket,
            shutdown_timeout=shutdown_timeout,
            ssl_context=ssl_context,
        )

    @typing_extensions.override
    def get_listener(
        self, interaction_type: type[_InteractionT_co], /
    ) -> interaction_server_.ListenerT[_InteractionT_co, special_endpoints.InteractionResponseBuilder] | None:
        return self._server.get_listener(interaction_type)

    @typing.overload
    def set_listener(
        self,
        interaction_type: type[command_interactions.CommandInteraction],
        listener: interaction_server_.ListenerT[
            command_interactions.CommandInteraction, _ModalOrMessageResponseBuilderT
        ]
        | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @typing.overload
    def set_listener(
        self,
        interaction_type: type[component_interactions.ComponentInteraction],
        listener: interaction_server_.ListenerT[
            component_interactions.ComponentInteraction, _ModalOrMessageResponseBuilderT
        ]
        | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @typing.overload
    def set_listener(
        self,
        interaction_type: type[command_interactions.AutocompleteInteraction],
        listener: interaction_server_.ListenerT[
            command_interactions.AutocompleteInteraction, special_endpoints.InteractionAutocompleteBuilder
        ]
        | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @typing.overload
    def set_listener(
        self,
        interaction_type: type[modal_interactions.ModalInteraction],
        listener: interaction_server_.ListenerT[modal_interactions.ModalInteraction, _MessageResponseBuilderT] | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @typing.overload
    def set_listener(
        self,
        interaction_type: type[_InteractionT_co],
        listener: interaction_server_.ListenerT[_InteractionT_co, special_endpoints.InteractionResponseBuilder] | None,
        /,
        *,
        replace: bool = False,
    ) -> None: ...

    @typing_extensions.override
    def set_listener(
        self,
        interaction_type: type[_InteractionT_co],
        listener: interaction_server_.ListenerT[_InteractionT_co, special_endpoints.InteractionResponseBuilder] | None,
        /,
        *,
        replace: bool = False,
    ) -> None:
        self._server.set_listener(interaction_type, listener, replace=replace)
