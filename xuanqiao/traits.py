# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Structural protocols describing application capabilities."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "CacheAware",
    "EntityFactoryAware",
    "EventFactoryAware",
    "EventManagerAware",
    "ExecutorAware",
    "GatewayBotAware",
    "IntentsAware",
    "InteractionServerAware",
    "NetworkSettingsAware",
    "RESTAware",
    "RESTBotAware",
    "Runnable",
    "ShardAware",
    "VoiceAware",
)

import abc
import typing

from xuanqiao import presences
from xuanqiao import undefined
from xuanqiao.internal import fast_protocol

if typing.TYPE_CHECKING:
    import datetime
    from concurrent import futures
    from typing import Self

    from xuanqiao._typing_facade import cache_
    from xuanqiao._typing_facade import channels
    from xuanqiao._typing_facade import config
    from xuanqiao._typing_facade import entity_factory_
    from xuanqiao._typing_facade import event_factory_
    from xuanqiao._typing_facade import event_manager_
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import intents_
    from xuanqiao._typing_facade import interaction_server_
    from xuanqiao._typing_facade import rest_
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import users_
    from xuanqiao._typing_facade import voice_


@typing.runtime_checkable
class NetworkSettingsAware(fast_protocol.FastProtocolChecking, typing.Protocol):
    """Component exposing network configuration."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def http_settings(self) -> config.HTTPSettings:
        """HTTP client settings."""
        raise NotImplementedError

    @property
    @abc.abstractmethod
    def proxy_settings(self) -> config.ProxySettings:
        """Proxy settings."""
        raise NotImplementedError


@typing.runtime_checkable
class EventManagerAware(fast_protocol.FastProtocolChecking, typing.Protocol):
    """Component exposing an event manager."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def event_manager(self) -> event_manager_.EventManager:
        """Event manager used to register listeners and waiters."""
        raise NotImplementedError


@typing.runtime_checkable
class EntityFactoryAware(fast_protocol.FastProtocolChecking, typing.Protocol):
    """Component exposing an entity factory."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def entity_factory(self) -> entity_factory_.EntityFactory:
        """Factory used to build entity models from payloads."""
        raise NotImplementedError


@typing.runtime_checkable
class ExecutorAware(fast_protocol.FastProtocolChecking, typing.Protocol):
    """Component exposing an optional thread-pool executor."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def executor(self) -> futures.Executor | None:
        """Executor for blocking work, or ``None`` for the loop default."""
        raise NotImplementedError


@typing.runtime_checkable
class EventFactoryAware(fast_protocol.FastProtocolChecking, typing.Protocol):
    """Component exposing an event factory."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def event_factory(self) -> event_factory_.EventFactory:
        """Factory used to build event objects."""
        raise NotImplementedError


@typing.runtime_checkable
class IntentsAware(fast_protocol.FastProtocolChecking, typing.Protocol):
    """Component exposing gateway intents."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def intents(self) -> intents_.Intents:
        """Intents configured for the application."""
        raise NotImplementedError


@typing.runtime_checkable
class RESTAware(
    EntityFactoryAware, NetworkSettingsAware, ExecutorAware, fast_protocol.FastProtocolChecking, typing.Protocol
):
    """Component that can make REST requests."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def rest(self) -> rest_.RESTClient:
        """REST client used for HTTP requests."""
        raise NotImplementedError


@typing.runtime_checkable
class VoiceAware(fast_protocol.FastProtocolChecking, typing.Protocol):
    """Component exposing a voice manager."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def voice(self) -> voice_.VoiceComponent:
        """Voice connection manager."""
        raise NotImplementedError


@typing.runtime_checkable
class ShardAware(
    IntentsAware, NetworkSettingsAware, ExecutorAware, VoiceAware, fast_protocol.FastProtocolChecking, typing.Protocol
):
    """Component managing gateway shards and bot-level state."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def heartbeat_latencies(self) -> typing.Mapping[int, float]:
        """Heartbeat latency per shard, using ``nan`` for unstarted shards."""
        raise NotImplementedError

    @property
    @abc.abstractmethod
    def heartbeat_latency(self) -> float:
        """Average heartbeat latency, or ``nan`` when no shard is running."""
        raise NotImplementedError

    @property
    @abc.abstractmethod
    def shards(self) -> typing.Mapping[int, gateway_shard.GatewayShard]:
        """Running shards keyed by shard ID."""
        raise NotImplementedError

    @property
    @abc.abstractmethod
    def shard_count(self) -> int:
        """Total number of shards, or ``0`` before auto-sharding resolves it."""
        raise NotImplementedError

    @abc.abstractmethod
    def get_me(self) -> users_.OwnUser | None:
        """Return the bot user if it has been received."""
        raise NotImplementedError

    @abc.abstractmethod
    async def update_presence(
        self,
        *,
        idle_since: undefined.UndefinedNoneOr[datetime.datetime] = undefined.UNDEFINED,
        status: undefined.UndefinedOr[presences.Status] = undefined.UNDEFINED,
        activity: undefined.UndefinedNoneOr[presences.Activity] = undefined.UNDEFINED,
        afk: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
    ) -> None:
        """Patch the bot presence across all live shards."""
        raise NotImplementedError

    @abc.abstractmethod
    async def update_voice_state(
        self,
        guild: snowflakes.SnowflakeishOr[guilds.PartialGuild],
        channel: snowflakes.SnowflakeishOr[channels.GuildVoiceChannel] | None,
        *,
        self_mute: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        self_deaf: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
    ) -> None:
        """Change the bot voice state in a guild."""
        raise NotImplementedError

    @abc.abstractmethod
    async def request_guild_members(
        self,
        guild: snowflakes.SnowflakeishOr[guilds.PartialGuild],
        *,
        include_presences: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        query: str = "",
        limit: int = 0,
        users: undefined.UndefinedOr[snowflakes.SnowflakeishSequence[users_.User]] = undefined.UNDEFINED,
        nonce: undefined.UndefinedOr[str] = undefined.UNDEFINED,
    ) -> None:
        """Request a guild member chunk from the owning shard."""
        raise NotImplementedError

    @abc.abstractmethod
    async def request_channel_info(
        self,
        guild: snowflakes.SnowflakeishOr[guilds.PartialGuild],
        *,
        fields: typing.Sequence[gateway_shard.ChannelInfoField],
    ) -> None:
        """Request ephemeral channel information for a guild."""
        raise NotImplementedError


@typing.runtime_checkable
class InteractionServerAware(RESTAware, EntityFactoryAware, fast_protocol.FastProtocolChecking, typing.Protocol):
    """Component that handles incoming interactions over HTTP."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def interaction_server(self) -> interaction_server_.InteractionServer:
        """Interaction HTTP server bound to the bot."""
        raise NotImplementedError


@typing.runtime_checkable
class CacheAware(fast_protocol.FastProtocolChecking, typing.Protocol):
    """Component exposing the application cache."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def cache(self) -> cache_.Cache:
        """Read-only cache interface."""
        raise NotImplementedError


@typing.runtime_checkable
class Runnable(fast_protocol.FastProtocolChecking, typing.Protocol):
    """Application-like component with a managed lifecycle."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def is_alive(self) -> bool:
        """Whether the application is currently running."""
        raise NotImplementedError

    @abc.abstractmethod
    async def close(self) -> None:
        """Shut down all components."""
        raise NotImplementedError

    @abc.abstractmethod
    async def join(self) -> None:
        """Wait until the application closes."""
        raise NotImplementedError

    @abc.abstractmethod
    def run(self) -> None:
        """Start the application and block until it stops."""
        raise NotImplementedError

    @abc.abstractmethod
    async def start(self) -> None:
        """Start the application without blocking."""
        raise NotImplementedError


@typing.runtime_checkable
class GatewayBotAware(
    RESTAware,
    Runnable,
    ShardAware,
    EventFactoryAware,
    EventManagerAware,
    CacheAware,
    fast_protocol.FastProtocolChecking,
    typing.Protocol,
):
    """Full gateway bot application interface."""

    __slots__: typing.Sequence[str] = ()


@typing.runtime_checkable
class RESTBotAware(InteractionServerAware, Runnable, fast_protocol.FastProtocolChecking, typing.Protocol):
    """Full REST-only bot application interface."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def on_shutdown(self) -> typing.Sequence[typing.Callable[[Self], typing.Coroutine[object, object, None]]]:
        """Callbacks invoked while shutting the bot down."""
        raise NotImplementedError

    @property
    @abc.abstractmethod
    def on_startup(self) -> typing.Sequence[typing.Callable[[Self], typing.Coroutine[object, object, None]]]:
        """Callbacks invoked when the bot starts up."""
        raise NotImplementedError

    @abc.abstractmethod
    def add_shutdown_callback(
        self, callback: typing.Callable[[RESTBotAware], typing.Coroutine[object, object, None]], /
    ) -> None:
        """Register an async shutdown callback."""
        raise NotImplementedError

    @abc.abstractmethod
    def remove_shutdown_callback(
        self, callback: typing.Callable[[RESTBotAware], typing.Coroutine[object, object, None]], /
    ) -> None:
        """Unregister a shutdown callback."""
        raise NotImplementedError

    @abc.abstractmethod
    def add_startup_callback(
        self, callback: typing.Callable[[RESTBotAware], typing.Coroutine[object, object, None]], /
    ) -> None:
        """Register an async startup callback."""
        raise NotImplementedError

    @abc.abstractmethod
    def remove_startup_callback(
        self, callback: typing.Callable[[RESTBotAware], typing.Coroutine[object, object, None]], /
    ) -> None:
        """Unregister a startup callback."""
        raise NotImplementedError
