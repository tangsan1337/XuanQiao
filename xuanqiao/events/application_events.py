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
    from xuanqiao import commands
    from xuanqiao import traits
    from xuanqiao.api import shard as gateway_shard


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ApplicationCommandPermissionsUpdateEvent(shard_events.ShardEvent):
    """Application command permissions were updated for a guild."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    permissions: commands.GuildCommandPermissions = attrs.field(repr=False)
