# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Own-user update events."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("OwnUserUpdateEvent",)

import typing

import attrs
import typing_extensions

from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class OwnUserUpdateEvent(shard_events.ShardEvent):
    """The current user's profile was updated."""

    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    old_user: users.OwnUser | None = attrs.field()
    user: users.OwnUser = attrs.field()

    @property
    @typing_extensions.override
    def app(self) -> traits.RESTAware:
        return self.user.app

    @property
    def shard(self) -> gateway_shard.GatewayShard:
        return self._shard

    @shard.setter
    def shard(self, value: gateway_shard.GatewayShard) -> None:
        self._shard = value
