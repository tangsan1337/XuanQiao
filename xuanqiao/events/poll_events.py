# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Poll vote gateway events."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("PollVoteCreateEvent", "PollVoteDeleteEvent")

import typing

import attrs

from xuanqiao.events import shard_events
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import gateway_shard
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import traits


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class BasePollVoteEvent(shard_events.ShardEvent):
    """Common fields of poll vote events."""

    _app: traits.RESTAware = attrs.field(alias="app", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    _shard: gateway_shard.GatewayShard = attrs.field(alias="shard", metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    user_id: snowflakes.Snowflake = attrs.field()
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake | None = attrs.field()
    answer_id: int = attrs.field()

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


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class PollVoteCreateEvent(BasePollVoteEvent):
    """A user voted in a poll."""


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class PollVoteDeleteEvent(BasePollVoteEvent):
    """A user removed their vote from a poll."""
