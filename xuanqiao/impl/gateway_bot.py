# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Gateway bot client implementation."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("GatewayBot",)

import asyncio
import logging
import math
import sys
import types
import typing
import warnings

import typing_extensions

from xuanqiao import applications
from xuanqiao import capabilities as capabilities_
from xuanqiao import errors
from xuanqiao import intents as intents_
from xuanqiao import observability
from xuanqiao import presences
from xuanqiao import snowflakes
from xuanqiao import traits
from xuanqiao import undefined
from xuanqiao.impl import cache as cache_impl
from xuanqiao.impl import config as config_impl
from xuanqiao.impl import entity_factory as entity_factory_impl
from xuanqiao.impl import event_factory as event_factory_impl
from xuanqiao.impl import event_manager as event_manager_impl
from xuanqiao.impl import rest as rest_impl
from xuanqiao.impl import shard as shard_impl
from xuanqiao.impl import voice as voice_impl
from xuanqiao.internal import aio
from xuanqiao.internal import data_binding
from xuanqiao.internal import signals
from xuanqiao.internal import time
from xuanqiao.internal import ux

if typing.TYPE_CHECKING:
    import concurrent.futures
    import datetime
    import os

    from xuanqiao._typing_facade import base_events
    from xuanqiao._typing_facade import cache_
    from xuanqiao._typing_facade import channels
    from xuanqiao._typing_facade import entity_factory_
    from xuanqiao._typing_facade import event_factory_
    from xuanqiao._typing_facade import event_manager_
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import rest_
    from xuanqiao._typing_facade import users_
    from xuanqiao._typing_facade import voice_

_LOGGER: typing.Final[logging.Logger] = logging.getLogger("xuanqiao.bot")


def _validate_activity(activity: undefined.UndefinedNoneOr[presences.Activity]) -> None:
    if not activity:
        return
    if activity.type is presences.ActivityType.STREAMING and activity.url is None:
        warnings.warn(
            "The STREAMING activity type requires a 'url' parameter pointing to a valid Twitch or "
            "YouTube video URL to be specified on the activity for the presence update to have any effect.",
            category=errors.XuanQiaoWarning,
            stacklevel=3,
        )


async def _close_resource(name: str, awaitable: typing.Awaitable[object]) -> None:
    future = asyncio.ensure_future(awaitable)
    try:
        await future
    except Exception as exc:  # noqa: BLE001
        asyncio.get_running_loop().call_exception_handler(
            {"message": f"{name} raised an exception during shut down", "future": future, "exception": exc}
        )


class GatewayBot(traits.GatewayBotAware):
    """Discord bot managing gateway shards, cache, REST and voice."""

    __slots__: typing.Sequence[str] = (
        "_cache",
        "_capabilities",
        "_closed_event",
        "_closing_event",
        "_dumps",
        "_entity_factory",
        "_event_factory",
        "_event_manager",
        "_executor",
        "_http_settings",
        "_intents",
        "_loads",
        "_loop_monitor",
        "_metrics",
        "_proxy_settings",
        "_rest",
        "_shards",
        "_token",
        "_token_id",
        "_voice",
    )

    def __init__(
        self,
        token: str,
        *,
        allow_color: bool = True,
        banner: str | None = "xuanqiao",
        suppress_optimization_warning: bool = False,
        executor: concurrent.futures.Executor | None = None,
        force_color: bool = False,
        cache_settings: config_impl.CacheSettings | None = None,
        http_settings: config_impl.HTTPSettings | None = None,
        dumps: data_binding.JSONEncoder = data_binding.default_json_dumps,
        loads: data_binding.JSONDecoder = data_binding.default_json_loads,
        intents: intents_.Intents = intents_.Intents.ALL_UNPRIVILEGED,
        capabilities: capabilities_.GatewayCapabilities = capabilities_.GatewayCapabilities.NONE,
        auto_chunk_members: bool = True,
        logs: str | int | dict[str, object] | os.PathLike[str] | None = "INFO",
        max_rate_limit: float = 300.0,
        max_retries: int = 3,
        proxy_settings: config_impl.ProxySettings | None = None,
        rest_url: str | None = None,
    ) -> None:
        ux.init_logging(logs, allow_color=allow_color, force_color=force_color)
        self.print_banner(banner, allow_color=allow_color, force_color=force_color)
        ux.warn_if_not_optimized(suppress=suppress_optimization_warning)
        self._closed_event: asyncio.Event | None = None
        self._closing_event: asyncio.Event | None = None
        self._executor = executor
        self._http_settings = http_settings if http_settings is not None else config_impl.HTTPSettings()
        self._intents = intents
        self._capabilities = capabilities
        self._proxy_settings = proxy_settings if proxy_settings is not None else config_impl.ProxySettings()
        self._token = token.strip()
        self._token_id = applications.get_token_id(self._token)
        self._dumps = dumps
        self._loads = loads
        cache_settings = cache_settings if cache_settings is not None else config_impl.CacheSettings()
        self._cache = cache_impl.CacheImpl(self, cache_settings)
        self._entity_factory = entity_factory_impl.EntityFactoryImpl(self)
        self._event_factory = event_factory_impl.EventFactoryImpl(self)
        self._metrics = observability.MetricsRegistry()
        self._loop_monitor = observability.LoopMonitor(metrics=self._metrics)
        self._event_manager = event_manager_impl.EventManagerImpl(
            self._entity_factory,
            self._event_factory,
            self._intents,
            auto_chunk_members=auto_chunk_members,
            cache=self._cache,
            metrics=self._metrics,
        )
        self._voice = voice_impl.VoiceComponentImpl(self)
        self._rest = rest_impl.RESTClientImpl(
            cache=self._cache,
            entity_factory=self._entity_factory,
            executor=self._executor,
            http_settings=self._http_settings,
            max_rate_limit=max_rate_limit,
            metrics=self._metrics,
            proxy_settings=self._proxy_settings,
            dumps=dumps,
            loads=loads,
            rest_url=rest_url,
            max_retries=max_retries,
            token=token,
            token_type=applications.TokenType.BOT,
        )
        self._shards: dict[int, gateway_shard.GatewayShard] = {}

    @property
    def token_id(self) -> snowflakes.Snowflake:
        """Bot user ID encoded in the token."""
        return self._token_id

    @property
    @typing_extensions.override
    def shards(self) -> typing.Mapping[int, gateway_shard.GatewayShard]:
        """Running shards keyed by shard ID."""
        return types.MappingProxyType(self._shards)

    @property
    @typing_extensions.override
    def cache(self) -> cache_.Cache:
        return self._cache

    @property
    @typing_extensions.override
    def event_manager(self) -> event_manager_.EventManager:
        return self._event_manager

    @property
    def metrics(self) -> observability.MetricsRegistry:
        return self._metrics

    @property
    def loop_monitor(self) -> observability.LoopMonitor:
        return self._loop_monitor

    @property
    @typing_extensions.override
    def entity_factory(self) -> entity_factory_.EntityFactory:
        return self._entity_factory

    @property
    @typing_extensions.override
    def event_factory(self) -> event_factory_.EventFactory:
        return self._event_factory

    @property
    @typing_extensions.override
    def executor(self) -> concurrent.futures.Executor | None:
        return self._executor

    @property
    @typing_extensions.override
    def heartbeat_latencies(self) -> typing.Mapping[int, float]:
        return {shard.id: shard.heartbeat_latency for shard in self._shards.values()}

    @property
    @typing_extensions.override
    def heartbeat_latency(self) -> float:
        latencies = [
            shard.heartbeat_latency for shard in self._shards.values() if not math.isnan(shard.heartbeat_latency)
        ]
        return sum(latencies) / len(latencies) if latencies else float("nan")

    @property
    @typing_extensions.override
    def http_settings(self) -> config_impl.HTTPSettings:
        return self._http_settings

    @property
    @typing_extensions.override
    def intents(self) -> intents_.Intents:
        return self._intents

    @property
    def capabilities(self) -> capabilities_.GatewayCapabilities:
        return self._capabilities

    @property
    @typing_extensions.override
    def proxy_settings(self) -> config_impl.ProxySettings:
        return self._proxy_settings

    @property
    @typing_extensions.override
    def shard_count(self) -> int:
        return next(iter(self._shards.values())).shard_count if self._shards else 0

    @property
    @typing_extensions.override
    def voice(self) -> voice_.VoiceComponent:
        return self._voice

    @property
    @typing_extensions.override
    def rest(self) -> rest_.RESTClient:
        return self._rest

    @property
    @typing_extensions.override
    def is_alive(self) -> bool:
        return self._closed_event is not None

    def _check_if_alive(self) -> None:
        if not self._closed_event:
            msg = "bot is not running so it cannot be interacted with"
            raise errors.ComponentStateConflictError(msg)

    @typing_extensions.override
    def get_me(self) -> users_.OwnUser | None:
        return self._cache.get_me()

    @typing_extensions.override
    async def close(self) -> None:
        if not self._closed_event or not self._closing_event:
            msg = "Cannot close an inactive bot"
            raise errors.ComponentStateConflictError(msg)
        if self._closing_event.is_set():
            await self.join()
            return
        _LOGGER.info("bot requested to shut down")
        self._closing_event.set()
        self._loop_monitor.stop()
        await self._event_manager.dispatch(self._event_factory.deserialize_stopping_event(), return_tasks=True)
        _LOGGER.log(ux.TRACE, "StoppingEvent dispatch completed, now beginning termination")
        await _close_resource("voice handler", self._voice.close())
        shards = tuple(
            _close_resource(f"shard {shard.id}", shard.close()) for shard in self._shards.values() if shard.is_alive
        )
        for coro in asyncio.as_completed(shards):
            await coro
        await _close_resource("rest", self._rest.close())
        self._cache.clear()
        self._shards.clear()
        await self._event_manager.dispatch(self._event_factory.deserialize_stopped_event(), return_tasks=True)
        self._closed_event.set()
        self._closed_event = None
        self._closing_event = None
        _LOGGER.info("bot shut down successfully")

    @typing.overload
    def dispatch(self, event: base_events.Event, *, return_tasks: typing.Literal[False] = False) -> None: ...

    @typing.overload
    def dispatch(
        self, event: base_events.Event, *, return_tasks: typing.Literal[True]
    ) -> asyncio.Future[list[None]]: ...

    @typing.overload
    def dispatch(
        self, event: base_events.Event, *, return_tasks: bool = False
    ) -> asyncio.Future[list[None]] | None: ...

    def dispatch(self, event: base_events.Event, *, return_tasks: bool = False) -> asyncio.Future[list[None]] | None:
        return self._event_manager.dispatch(event, return_tasks=return_tasks)

    def get_listeners(
        self, event_type: type[base_events.EventT], /, *, polymorphic: bool = True
    ) -> typing.Collection[event_manager_.CallbackT[base_events.EventT]]:
        return self._event_manager.get_listeners(event_type, polymorphic=polymorphic)

    @typing_extensions.override
    async def join(self) -> None:
        if not self._closed_event:
            msg = "Cannot wait for an inactive bot to join"
            raise errors.ComponentStateConflictError(msg)
        await aio.first_completed(self._closed_event.wait(), *(shard.join() for shard in self._shards.values()))

    def listen(
        self, *event_types: type[base_events.EventT]
    ) -> typing.Callable[[event_manager_.CallbackT[base_events.EventT]], event_manager_.CallbackT[base_events.EventT]]:
        return self._event_manager.listen(*event_types)

    @staticmethod
    def print_banner(
        banner: str | None, *, allow_color: bool, force_color: bool, extra_args: dict[str, str] | None = None
    ) -> None:
        """Print the startup banner if configured."""
        ux.print_banner(banner, allow_color=allow_color, force_color=force_color, extra_args=extra_args)

    @typing_extensions.override
    def run(  # noqa: PLR0912
        self,
        *,
        activity: presences.Activity | None = None,
        afk: bool = False,
        asyncio_debug: bool | None = None,
        check_for_updates: bool = True,
        close_passed_executor: bool = False,
        close_loop: bool = True,
        coroutine_tracking_depth: int | None = None,
        enable_signal_handlers: bool | None = None,
        idle_since: datetime.datetime | None = None,
        ignore_session_start_limit: bool = False,
        large_threshold: int = 250,
        loop_factory: typing.Callable[[], asyncio.AbstractEventLoop] | None = None,
        propagate_interrupts: bool = False,
        status: presences.Status = presences.Status.ONLINE,
        shard_ids: typing.Sequence[int] | None = None,
        shard_count: int | None = None,
        startup_window_delay: int = 5,
    ) -> None:
        """Run the bot until interrupted."""
        if self._closed_event:
            msg = "bot is already running"
            raise errors.ComponentStateConflictError(msg)
        if shard_ids is not None and shard_count is None:
            msg = "'shard_ids' must be passed with 'shard_count'"
            raise TypeError(msg)
        if startup_window_delay < 5:
            msg = "'startup_window_delay' must be at least 5 seconds"
            raise ValueError(msg)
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
                        activity=activity,
                        afk=afk,
                        check_for_updates=check_for_updates,
                        idle_since=idle_since,
                        ignore_session_start_limit=ignore_session_start_limit,
                        large_threshold=large_threshold,
                        shard_ids=shard_ids,
                        shard_count=shard_count,
                        status=status,
                        startup_window_delay=startup_window_delay,
                    )
                )
                loop.run_until_complete(self.join())
            finally:
                try:
                    if self._closing_event:
                        if self._closing_event.is_set():
                            loop.run_until_complete(self._closing_event.wait())
                        else:
                            loop.run_until_complete(self.close())
                    if close_passed_executor and self._executor is not None:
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
        activity: presences.Activity | None = None,
        afk: bool = False,
        check_for_updates: bool = True,
        idle_since: datetime.datetime | None = None,
        ignore_session_start_limit: bool = False,
        large_threshold: int = 250,
        shard_ids: typing.Sequence[int] | None = None,
        shard_count: int | None = None,
        status: presences.Status = presences.Status.ONLINE,
        startup_window_delay: int = 5,
    ) -> None:
        """Start the bot's gateway shards."""
        if self._closed_event:
            msg = "bot is already running"
            raise errors.ComponentStateConflictError(msg)
        if shard_ids is not None and shard_count is None:
            msg = "'shard_ids' must be passed with 'shard_count'"
            raise TypeError(msg)
        if startup_window_delay < 5:
            msg = "'startup_window_delay' must be at least 5 seconds"
            raise ValueError(msg)
        _validate_activity(activity)
        start_time = time.time()
        self._closed_event = asyncio.Event()
        self._closing_event = asyncio.Event()
        self._loop_monitor.start()
        if check_for_updates:
            _ = asyncio.create_task(  # noqa: RUF006
                ux.check_for_updates(self._http_settings, self._proxy_settings), name="check for package updates"
            )
        self._rest.start()
        self._voice.start()
        await self._event_manager.dispatch(self._event_factory.deserialize_starting_event(), return_tasks=True)
        requirements = await self._rest.fetch_gateway_bot_info()
        if shard_count is None:
            shard_count = requirements.shard_count
        shard_ids = tuple(range(shard_count) if shard_ids is None else dict.fromkeys(shard_ids))
        if requirements.session_start_limit.remaining < len(shard_ids) and (not ignore_session_start_limit):
            _LOGGER.critical(
                "would have started %s session%s, but you only have %s session%s remaining until %s. "
                "Starting more sessions than you are allowed to start may result in your token being reset. "
                "To skip this message, use bot.run(..., ignore_session_start_limit=True) or "
                "bot.start(..., ignore_session_start_limit=True)",
                len(shard_ids),
                "s" if len(shard_ids) != 1 else "",
                requirements.session_start_limit.remaining,
                "s" if requirements.session_start_limit.remaining != 1 else "",
                requirements.session_start_limit.reset_at,
            )
            msg = "Attempted to start more sessions than were allowed in the given time-window"
            raise RuntimeError(msg)
        _LOGGER.info(
            "you can start %s session%s before the next window which starts at %s; planning to start %s session%s... ",
            requirements.session_start_limit.remaining,
            "s" if requirements.session_start_limit.remaining != 1 else "",
            requirements.session_start_limit.reset_at,
            len(shard_ids),
            "s" if len(shard_ids) != 1 else "",
        )
        max_concurrency = requirements.session_start_limit.max_concurrency
        while shard_ids:
            window = shard_ids[:max_concurrency]
            shard_ids = shard_ids[max_concurrency:]
            if self._shards:
                _LOGGER.info("the next startup window is in %d seconds, please wait...", startup_window_delay)
                try:
                    async with asyncio.timeout(startup_window_delay):
                        await aio.first_completed(
                            self._closing_event.wait(), *(shard.join() for shard in self._shards.values())
                        )
                    if self._closing_event.is_set():
                        return
                    _LOGGER.critical("one or more shards closed while starting; shutting down")
                    msg = "One or more shards closed while starting"
                    raise RuntimeError(msg)
                except TimeoutError:
                    pass
            gather = asyncio.gather(
                *(
                    self._start_one_shard(
                        activity=activity,
                        afk=afk,
                        idle_since=idle_since,
                        status=status,
                        large_threshold=large_threshold,
                        shard_id=shard_id,
                        shard_count=shard_count,
                        url=requirements.url,
                    )
                    for shard_id in window
                )
            )
            await aio.first_completed(self._closing_event.wait(), gather)
        await self._event_manager.dispatch(self._event_factory.deserialize_started_event(), return_tasks=True)
        _LOGGER.info("started successfully in approx %.2f seconds", time.time() - start_time)

    def stream(
        self, event_type: type[base_events.EventT], /, timeout: float | None, limit: int | None = None
    ) -> event_manager_.EventStream[base_events.EventT]:
        self._check_if_alive()
        return self._event_manager.stream(event_type, timeout=timeout, limit=limit)

    def subscribe(
        self, event_type: type[base_events.EventT], callback: event_manager_.CallbackT[base_events.EventT]
    ) -> None:
        self._event_manager.subscribe(event_type, callback)

    def unsubscribe(
        self, event_type: type[base_events.EventT], callback: event_manager_.CallbackT[base_events.EventT]
    ) -> None:
        self._event_manager.unsubscribe(event_type, callback)

    async def wait_for(
        self,
        event_type: type[base_events.EventT],
        /,
        timeout: float | None,  # noqa: ASYNC109
        predicate: event_manager_.PredicateT[base_events.EventT] | None = None,
    ) -> base_events.EventT:
        self._check_if_alive()
        return await self._event_manager.wait_for(event_type, timeout=timeout, predicate=predicate)

    def _get_shard(self, guild: snowflakes.SnowflakeishOr[guilds.PartialGuild]) -> gateway_shard.GatewayShard:
        guild = snowflakes.Snowflake(guild)
        if shard := self._shards.get(snowflakes.calculate_shard_id(self.shard_count, guild)):
            return shard
        msg = f"Guild {guild} isn't covered by any of the shards in this client"
        raise RuntimeError(msg)

    @typing_extensions.override
    async def update_presence(
        self,
        *,
        status: undefined.UndefinedOr[presences.Status] = undefined.UNDEFINED,
        idle_since: undefined.UndefinedNoneOr[datetime.datetime] = undefined.UNDEFINED,
        activity: undefined.UndefinedNoneOr[presences.Activity] = undefined.UNDEFINED,
        afk: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
    ) -> None:
        self._check_if_alive()
        _validate_activity(activity)
        coros = [
            shard.update_presence(status=status, activity=activity, idle_since=idle_since, afk=afk)
            for shard in self._shards.values()
        ]
        await aio.all_of(*coros)

    @typing_extensions.override
    async def update_voice_state(
        self,
        guild: snowflakes.SnowflakeishOr[guilds.PartialGuild],
        channel: snowflakes.SnowflakeishOr[channels.GuildVoiceChannel] | None,
        *,
        self_mute: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        self_deaf: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
    ) -> None:
        self._check_if_alive()
        shard = self._get_shard(guild)
        await shard.update_voice_state(guild=guild, channel=channel, self_mute=self_mute, self_deaf=self_deaf)

    @typing_extensions.override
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
        self._check_if_alive()
        shard = self._get_shard(guild)
        await shard.request_guild_members(
            guild=guild, include_presences=include_presences, query=query, limit=limit, users=users, nonce=nonce
        )

    @typing_extensions.override
    async def request_channel_info(
        self,
        guild: snowflakes.SnowflakeishOr[guilds.PartialGuild],
        *,
        fields: typing.Sequence[gateway_shard.ChannelInfoField],
    ) -> None:
        self._check_if_alive()
        shard = self._get_shard(guild)
        await shard.request_channel_info(guild=guild, fields=fields)

    async def _start_one_shard(
        self,
        *,
        activity: presences.Activity | None,
        afk: bool,
        idle_since: datetime.datetime | None,
        status: presences.Status,
        large_threshold: int,
        shard_id: int,
        shard_count: int,
        url: str,
    ) -> None:
        new_shard = shard_impl.GatewayShardImpl(
            http_settings=self._http_settings,
            proxy_settings=self._proxy_settings,
            event_manager=self._event_manager,
            event_factory=self._event_factory,
            intents=self._intents,
            capabilities=self._capabilities,
            dumps=self._dumps,
            loads=self._loads,
            initial_activity=activity,
            initial_is_afk=afk,
            initial_idle_since=idle_since,
            initial_status=status,
            large_threshold=large_threshold,
            shard_id=shard_id,
            shard_count=shard_count,
            token=self._token,
            url=url,
        )
        try:
            start = time.time()
            await new_shard.start()
            end = time.time()
        except Exception:
            if new_shard.is_alive:
                await new_shard.close()
            raise
        if not new_shard.is_alive:
            msg = f"shard {shard_id} shut down immediately when starting"
            raise RuntimeError(msg)
        _LOGGER.debug("shard %s started successfully in %.1fms", shard_id, (end - start) * 1000)
        self._shards[shard_id] = new_shard
