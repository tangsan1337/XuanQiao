# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Soundboard sound models."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("SoundboardSound",)

import copy
import typing

from xuanqiao import snowflakes
from xuanqiao import urls
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    from typing import Self

    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import users


class SoundboardSound(snowflakes.Unique):
    """A guild soundboard sound or global default sound."""

    __slots__: typing.Sequence[str] = (
        "available",
        "emoji_id",
        "emoji_name",
        "guild_id",
        "name",
        "sound_id",
        "user",
        "volume",
    )
    __hash__ = None  # type: ignore[assignment]

    def __init__(
        self,
        *,
        sound_id: snowflakes.Snowflake,
        name: str,
        volume: float,
        emoji_id: snowflakes.Snowflake | None,
        emoji_name: str | None,
        guild_id: snowflakes.Snowflake | None,
        available: bool,
        user: users.User | None,
    ) -> None:
        self.sound_id = sound_id
        self.name = name
        self.volume = volume
        self.emoji_id = emoji_id
        self.emoji_name = emoji_name
        self.guild_id = guild_id
        self.available = available
        self.user = user

    @property
    def id(self) -> snowflakes.Snowflake:
        """Alias for :attr:`sound_id` so sounds work as unique entities."""
        return self.sound_id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, SoundboardSound) or other.__class__ is not self.__class__:
            return False
        return self.sound_id == other.sound_id

    def __repr__(self) -> str:
        return (
            f"SoundboardSound(sound_id={self.sound_id!r}, name={self.name!r}, "
            f"volume={self.volume!r}, emoji_id={self.emoji_id!r}, "
            f"emoji_name={self.emoji_name!r}, guild_id={self.guild_id!r}, "
            f"available={self.available!r})"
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
            setattr(clone, name, copy.deepcopy(getattr(self, name), memo))
        return clone

    def make_url(self, *, file_format: typing.Literal["MP3", "OGG"] = "MP3") -> files.URL:
        """Build the CDN URL for this sound in ``MP3`` or ``OGG`` format."""
        return routes.CDN_SOUNDBOARD_SOUND.compile_to_file(
            urls.CDN_URL, sound_id=self.sound_id, file_format=file_format
        )
