# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Voice state and voice region models."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("VoiceRegion", "VoiceState")

import copy
import typing

if typing.TYPE_CHECKING:
    import datetime
    from typing import Self

    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import traits


class VoiceState:
    """A user's current voice connection state in a guild."""

    __slots__: typing.Sequence[str] = (
        "app",
        "channel_id",
        "guild_id",
        "is_guild_deafened",
        "is_guild_muted",
        "is_self_deafened",
        "is_self_muted",
        "is_streaming",
        "is_suppressed",
        "is_video_enabled",
        "member",
        "requested_to_speak_at",
        "session_id",
        "user_id",
    )

    def __init__(
        self,
        *,
        app: traits.RESTAware,
        channel_id: snowflakes.Snowflake | None,
        guild_id: snowflakes.Snowflake,
        is_guild_deafened: bool,
        is_guild_muted: bool,
        is_self_deafened: bool,
        is_self_muted: bool,
        is_streaming: bool,
        is_suppressed: bool,
        is_video_enabled: bool,
        user_id: snowflakes.Snowflake,
        member: guilds.Member | None,
        session_id: str,
        requested_to_speak_at: datetime.datetime | None,
    ) -> None:
        self.app = app
        self.channel_id = channel_id
        self.guild_id = guild_id
        self.is_guild_deafened = is_guild_deafened
        self.is_guild_muted = is_guild_muted
        self.is_self_deafened = is_self_deafened
        self.is_self_muted = is_self_muted
        self.is_streaming = is_streaming
        self.is_suppressed = is_suppressed
        self.is_video_enabled = is_video_enabled
        self.user_id = user_id
        self.member = member
        self.session_id = session_id
        self.requested_to_speak_at = requested_to_speak_at

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, VoiceState) or other.__class__ is not self.__class__:
            return False
        return self.session_id == other.session_id

    def __hash__(self) -> int:
        return hash(self.session_id)

    def __repr__(self) -> str:
        return (
            f"VoiceState(channel_id={self.channel_id!r}, guild_id={self.guild_id!r}, "
            f"user_id={self.user_id!r}, session_id={self.session_id!r}, "
            f"requested_to_speak_at={self.requested_to_speak_at!r})"
        )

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


class VoiceRegion:
    """A Discord voice server region."""

    __slots__: typing.Sequence[str] = ("id", "is_custom", "is_deprecated", "is_optimal_location", "name")

    def __init__(self, *, id: str, name: str, is_optimal_location: bool, is_deprecated: bool, is_custom: bool) -> None:
        self.id = id
        self.name = name
        self.is_optimal_location = is_optimal_location
        self.is_deprecated = is_deprecated
        self.is_custom = is_custom

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, VoiceRegion) or other.__class__ is not self.__class__:
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return f"VoiceRegion(id={self.id!r}, name={self.name!r})"

    def __str__(self) -> str:
        return self.id

    def __copy__(self) -> Self:
        clone = type(self).__new__(type(self))
        for name in self.__slots__:
            setattr(clone, name, getattr(self, name))
        return clone

    def __deepcopy__(self, memo: dict[int, object]) -> Self:
        clone = type(self).__new__(type(self))
        memo[id(self)] = clone
        for name in self.__slots__:
            setattr(clone, name, copy.deepcopy(getattr(self, name), memo))
        return clone
