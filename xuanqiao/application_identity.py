# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Application identity and game-stat profile models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "ApplicationIdentity",
    "ApplicationIdentityProfile",
    "DynamicField",
    "DynamicFieldType",
    "DynamicMediaField",
    "DynamicNumberField",
    "DynamicStringField",
    "Media",
    "PrimaryProfileData",
    "ProfileData",
)

import enum
import typing

import attrs

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import snowflakes


@typing.final
class DynamicFieldType(enum.IntEnum):
    """Value format of a dynamic profile field."""

    STRING = 1
    NUMBER = 2
    MEDIA = 3

    def __str__(self) -> str:
        return self.name


@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class Media:
    """Image URL displayed in a game stats widget."""

    url: str = attrs.field()
    """Publicly reachable image URL."""


@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class PrimaryProfileData:
    """Common built-in game stats fields."""

    season: str | None = attrs.field(default=None)
    rank_name: str | None = attrs.field(default=None)
    rank_image: Media | None = attrs.field(default=None)
    highest_rank: str | None = attrs.field(default=None)
    highest_rank_image: Media | None = attrs.field(default=None)
    featured_played_character: str | None = attrs.field(default=None)
    featured_played_character_image: Media | None = attrs.field(default=None)
    playtime_hours: float | None = attrs.field(default=None)
    total_wins: int | None = attrs.field(default=None)
    current_period_wins: int | None = attrs.field(default=None)
    total_games: int | None = attrs.field(default=None)
    current_period_games: int | None = attrs.field(default=None)
    total_kills: int | None = attrs.field(default=None)
    current_period_kills: int | None = attrs.field(default=None)
    total_assists: int | None = attrs.field(default=None)
    current_period_assists: int | None = attrs.field(default=None)
    total_deaths: int | None = attrs.field(default=None)
    current_period_deaths: int | None = attrs.field(default=None)


@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class DynamicStringField:
    """Custom string field in a profile."""

    name: str = attrs.field()
    value: str = attrs.field()


@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class DynamicNumberField:
    """Custom numeric field in a profile."""

    name: str = attrs.field()
    value: float = attrs.field()


@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class DynamicMediaField:
    """Custom media field in a profile."""

    name: str = attrs.field()
    value: Media = attrs.field()


DynamicField = DynamicStringField | DynamicNumberField | DynamicMediaField
"""Any supported custom profile field."""


@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class ProfileData:
    """Game stats stored on an application identity."""

    primary: PrimaryProfileData | None = attrs.field(default=None)
    dynamic: typing.Sequence[DynamicField] = attrs.field(default=())


@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class ApplicationIdentityProfile:
    """Profile details linked to an application identity."""

    username: str | None = attrs.field(default=None)
    metadata: typing.Mapping[str, object] | None = attrs.field(default=None)
    data: ProfileData | None = attrs.field(default=None)


@attrs.define(kw_only=True, frozen=True, weakref_slot=False)
class ApplicationIdentity:
    """External account identity linked to a Discord user."""

    user_id: snowflakes.Snowflake = attrs.field()
    provider_type: str = attrs.field()
    provider_issued_user_id: str = attrs.field()
    provider_id: str | None = attrs.field(default=None)
