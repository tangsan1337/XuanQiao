# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Guild role gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("RoleCreateEvent", "RoleDeleteEvent", "RoleEvent", "RoleUpdateEvent")

import abc
import typing

import attrs
import typing_extensions

from xuanqiao import intents
from xuanqiao.events import base_events
from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import traits


@base_events.requires_intents(intents.Intents.GUILDS)
class RoleEvent(shard_events.ShardEvent, abc.ABC):
    """Base class for guild role events."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def guild_id(self) -> snowflakes.Snowflake:
        """Guild containing the affected role."""

    @property
    @abc.abstractmethod
    def role_id(self) -> snowflakes.Snowflake:
        """ID of the affected role."""


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class RoleCreateEvent(RoleEvent):
    """Role was created."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    role: guilds.Role = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.role.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.role.guild_id

    @property
    @typing_extensions.override
    def role_id(self) -> snowflakes.Snowflake:
        return self.role.id

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class RoleUpdateEvent(RoleEvent):
    """Role was updated."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    old_role: guilds.Role | None = attrs.field()
    role: guilds.Role = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.role.app

    @property
    @typing_extensions.override
    def guild_id(self) -> snowflakes.Snowflake:
        return self.role.guild_id

    @property
    @typing_extensions.override
    def role_id(self) -> snowflakes.Snowflake:
        return self.role.id

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
@base_events.requires_intents(intents.Intents.GUILDS)
class RoleDeleteEvent(RoleEvent):
    """Role was deleted."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _guild_id: snowflakes.Snowflake = attrs.field(alias="guild_id")
    _role_id: snowflakes.Snowflake = attrs.field(alias="role_id")
    old_role: guilds.Role | None = attrs.field()

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def role_id(self) -> snowflakes.Snowflake:
        return self._role_id

    @role_id.setter
    def role_id(self, value: snowflakes.Snowflake) -> None:
        self._role_id = value

    @property
    def guild_id(self) -> snowflakes.Snowflake:
        return self._guild_id

    @guild_id.setter
    def guild_id(self, value: snowflakes.Snowflake) -> None:
        self._guild_id = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value
