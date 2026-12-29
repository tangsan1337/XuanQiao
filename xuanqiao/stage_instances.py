# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Stage instance models."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("StageInstance", "StageInstancePrivacyLevel")

import copy
import enum
import typing

from xuanqiao import snowflakes

if typing.TYPE_CHECKING:
    from typing import Self

    from xuanqiao._typing_facade import scheduled_event_models
    from xuanqiao._typing_facade import traits


@typing.final
class StageInstancePrivacyLevel(enum.IntEnum):
    """Privacy level of a stage instance."""

    PUBLIC = 1
    GUILD_ONLY = 2

    def __str__(self) -> str:
        return self.name


class StageInstance(snowflakes.Unique):
    """An active stage channel instance."""

    _id: snowflakes.Snowflake

    __slots__: typing.Sequence[str] = (
        "_id",
        "app",
        "channel_id",
        "discoverable_disabled",
        "guild_id",
        "privacy_level",
        "scheduled_event_id",
        "topic",
    )

    def __init__(
        self,
        *,
        id: snowflakes.Snowflake,
        app: traits.RESTAware,
        channel_id: snowflakes.Snowflake,
        guild_id: snowflakes.Snowflake,
        topic: str,
        privacy_level: StageInstancePrivacyLevel,
        discoverable_disabled: bool,
        scheduled_event_id: snowflakes.SnowflakeishOr[scheduled_event_models.ScheduledEvent] | None,
    ) -> None:
        self._id = id
        self.app = app
        self.channel_id = channel_id
        self.guild_id = guild_id
        self.topic = topic
        self.privacy_level = privacy_level
        self.discoverable_disabled = discoverable_disabled
        self.scheduled_event_id = scheduled_event_id

    @property
    def id(self) -> snowflakes.Snowflake:
        """Unique snowflake identifier of this stage instance."""
        return self._id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, StageInstance) or other.__class__ is not self.__class__:
            return False
        return (self.channel_id, self.guild_id) == (other.channel_id, other.guild_id)

    def __hash__(self) -> int:
        return hash((self.channel_id, self.guild_id))

    def __repr__(self) -> str:
        return f"StageInstance(id={self.id!r})"

    def __copy__(self) -> Self:
        clone = type(self).__new__(type(self))
        for name in self.__slots__:
            setattr(clone, name, getattr(self, name))
        return clone

    def __deepcopy__(self, memo: dict[int, object]) -> Self:
        clone = type(self).__new__(type(self))
        memo[id(self)] = clone
        for name in self.__slots__:
            if name == "app":
                setattr(clone, name, self.app)
            else:
                setattr(clone, name, copy.deepcopy(getattr(self, name), memo))
        return clone
