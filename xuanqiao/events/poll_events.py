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
    from xuanqiao import snowflakes
    from xuanqiao import traits
    from xuanqiao.api import shard as gateway_shard


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class BasePollVoteEvent(shard_events.ShardEvent):
    """Common fields of poll vote events."""

    app: traits.RESTAware = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    shard: gateway_shard.GatewayShard = attrs.field(metadata={attrs_extensions.SKIP_DEEP_COPY: True})
    user_id: snowflakes.Snowflake = attrs.field()
    channel_id: snowflakes.Snowflake = attrs.field()
    message_id: snowflakes.Snowflake = attrs.field()
    guild_id: snowflakes.Snowflake | None = attrs.field()
    answer_id: int = attrs.field()


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class PollVoteCreateEvent(BasePollVoteEvent):
    """A user voted in a poll."""


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class PollVoteDeleteEvent(BasePollVoteEvent):
    """A user removed their vote from a poll."""
