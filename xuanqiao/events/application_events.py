# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Application permission-related events."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("ApplicationCommandPermissionsUpdateEvent",)

import typing

import attrs

from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import commands
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import traits


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ApplicationCommandPermissionsUpdateEvent(shard_events.ShardEvent):
    """Application command permissions were updated for a guild."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    permissions: commands.GuildCommandPermissions = attrs.field(repr=False)

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value

    @property
    def app(self) -> traits.RESTAware:
        return self._app

    @app.setter
    def app(self, value: traits.RESTAware) -> None:
        self._app = value
