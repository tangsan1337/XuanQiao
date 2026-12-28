# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Gateway intent flags selecting which events an application receives."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("Intents",)

import enum
import typing

if typing.TYPE_CHECKING:
    from typing import Self


_MISSING_FLAG_CACHE: dict[tuple[type[enum.IntFlag], int], enum.IntFlag] = {}


class _FlagMethods(enum.IntFlag):
    """Common helpers shared by XuanQiao's public flag enums."""

    @classmethod
    def _known_bits(cls) -> int:
        mask = 0
        for member in cls.__members__.values():
            mask |= int(member)
        return mask

    @classmethod
    def _missing_(cls, value: object) -> Self | None:
        flag_value = value if isinstance(value, int) else int(typing.cast("typing.SupportsInt | str", value))
        if flag_value < 0:
            flag_value &= cls._known_bits()
        cache_key = (cls, flag_value)
        cached = _MISSING_FLAG_CACHE.get(cache_key)
        if cached is not None:
            return typing.cast("Self", cached)
        result = super()._missing_(flag_value)
        if result is not None:
            _MISSING_FLAG_CACHE[cache_key] = result
        return typing.cast("Self | None", result)

    def __invert__(self) -> Self:
        return self.__class__(self._known_bits() & ~self.value)

    def split(self) -> list[Self]:
        """Return the set single-bit flags sorted by member name.

        Composite aliases and unknown bits are omitted.
        """
        members: list[Self] = []
        for member in type(self):
            value = member.value
            if value and value & (value - 1) == 0 and (self.value & value) == value:
                members.append(member)
        members.sort(key=lambda member: member.name or "")
        return members

    def all(self, *flags: Self | int) -> bool:
        """Return whether every given flag is present in this value."""
        current = self.value
        return all((int(flag) & current) == int(flag) for flag in flags)

    def any(self, *flags: Self | int) -> bool:
        """Return whether at least one given flag is present in this value."""
        current = self.value
        return any((int(flag) & current) == int(flag) for flag in flags)

    def none(self, *flags: Self | int) -> bool:
        """Return whether none of the given flags are present in this value."""
        return not self.any(*flags)

    def invert(self) -> Self:
        """Return every known flag not present in this value."""
        return ~self

    def union(self, other: Self | int) -> Self:
        """Return the combination of this value and ``other``."""
        return self.__class__(self.value | int(other))

    def intersection(self, other: Self | int) -> Self:
        """Return the flags present in both this value and ``other``."""
        return self.__class__(self.value & int(other))

    def difference(self, other: Self | int) -> Self:
        """Return the flags in this value that are not present in ``other``."""
        return self.__class__(self.value & ~int(other))

    def symmetric_difference(self, other: Self | int) -> Self:
        """Return the flags present in exactly one of the two values."""
        return self.__class__(self.value ^ int(other))

    def is_disjoint(self, other: Self | int) -> bool:
        """Return whether this value shares no flags with ``other``."""
        return not (self.value & int(other))

    def is_subset(self, other: Self | int) -> bool:
        """Return whether all flags in this value are also in ``other``."""
        return (self.value & int(other)) == self.value

    def is_superset(self, other: Self | int) -> bool:
        """Return whether this value contains all flags in ``other``."""
        return (int(other) & self.value) == int(other)

    def isdisjoint(self, other: Self | int) -> bool:
        """Alias for :meth:`is_disjoint`."""
        return self.is_disjoint(other)

    def issubset(self, other: Self | int) -> bool:
        """Alias for :meth:`is_subset`."""
        return self.is_subset(other)

    def issuperset(self, other: Self | int) -> bool:
        """Alias for :meth:`is_superset`."""
        return self.is_superset(other)

    def symmetricdifference(self, other: Self | int) -> Self:
        """Alias for :meth:`symmetric_difference`."""
        return self.symmetric_difference(other)


@typing.final
class Intents(_FlagMethods):
    """Bitfield describing which gateway events an application subscribes to.

    Combine flags with ``|`` and test for them with ``&``. Events that are not
    gated by an intent are delivered regardless of this value.

    Privileged intents (``GUILD_MEMBERS``, ``GUILD_PRESENCES`` and
    ``MESSAGE_CONTENT``) must be enabled in the Discord Developer Portal before
    connecting.
    """

    NONE = 0
    """No intents."""

    GUILDS = 1 << 0
    """Guild, channel, thread, role and related lifecycle events."""

    GUILD_MEMBERS = 1 << 1
    """Guild member add/update/remove events. Privileged."""

    GUILD_MODERATION = 1 << 2
    """Guild audit-log and ban events."""

    GUILD_EMOJIS = 1 << 3
    """Emoji, sticker and soundboard events (called ``GUILD_EXPRESSIONS`` by Discord)."""

    GUILD_INTEGRATIONS = 1 << 4
    """Guild integration create/update/delete events."""

    GUILD_WEBHOOKS = 1 << 5
    """Guild webhook update events."""

    GUILD_INVITES = 1 << 6
    """Guild invite create/delete events."""

    GUILD_VOICE_STATES = 1 << 7
    """Voice state and voice channel effect events."""

    GUILD_PRESENCES = 1 << 8
    """Presence update events. Privileged."""

    GUILD_MESSAGES = 1 << 9
    """Message create/update/delete and bulk-delete events in guilds."""

    GUILD_MESSAGE_REACTIONS = 1 << 10
    """Reaction events on guild messages."""

    GUILD_MESSAGE_TYPING = 1 << 11
    """Typing start events in guilds."""

    DM_MESSAGES = 1 << 12
    """Message events in direct message channels."""

    DM_MESSAGE_REACTIONS = 1 << 13
    """Reaction events on direct messages."""

    DM_MESSAGE_TYPING = 1 << 14
    """Typing start events in direct messages."""

    MESSAGE_CONTENT = 1 << 15
    """Receive message content outside mentions and DMs. Privileged."""

    GUILD_SCHEDULED_EVENTS = 1 << 16
    """Scheduled event and scheduled event user events."""

    AUTO_MODERATION_CONFIGURATION = 1 << 20
    """AutoMod rule create/update/delete events."""

    AUTO_MODERATION_EXECUTION = 1 << 21
    """AutoMod action execution events."""

    GUILD_MESSAGE_POLLS = 1 << 24
    """Poll vote events for guild messages."""

    DIRECT_MESSAGE_POLLS = 1 << 25
    """Poll vote events for direct messages."""

    ALL_GUILDS_UNPRIVILEGED = (
        GUILDS
        | GUILD_EMOJIS
        | GUILD_INTEGRATIONS
        | GUILD_WEBHOOKS
        | GUILD_INVITES
        | GUILD_VOICE_STATES
        | GUILD_MESSAGES
        | GUILD_MESSAGE_REACTIONS
        | GUILD_MESSAGE_TYPING
        | GUILD_MODERATION
        | GUILD_SCHEDULED_EVENTS
        | GUILD_MESSAGE_POLLS
    )
    """Every unprivileged guild-related intent."""

    ALL_GUILDS_PRIVILEGED = GUILD_MEMBERS | GUILD_PRESENCES
    """Every privileged guild intent."""

    ALL_GUILDS = ALL_GUILDS_UNPRIVILEGED | ALL_GUILDS_PRIVILEGED
    """Every guild intent, both unprivileged and privileged."""

    ALL_DMS = DM_MESSAGES | DM_MESSAGE_TYPING | DM_MESSAGE_REACTIONS | DIRECT_MESSAGE_POLLS
    """Every direct-message intent."""

    ALL_MESSAGES = DM_MESSAGES | GUILD_MESSAGES
    """Message events in both guilds and direct messages."""

    ALL_POLLS = GUILD_MESSAGE_POLLS | DIRECT_MESSAGE_POLLS
    """Poll vote events in both guilds and direct messages."""

    ALL_MESSAGE_REACTIONS = DM_MESSAGE_REACTIONS | GUILD_MESSAGE_REACTIONS
    """Reaction events in both guilds and direct messages."""

    ALL_MESSAGE_TYPING = DM_MESSAGE_TYPING | GUILD_MESSAGE_TYPING
    """Typing events in both guilds and direct messages."""

    ALL_AUTO_MODERATION = AUTO_MODERATION_CONFIGURATION | AUTO_MODERATION_EXECUTION
    """Every AutoMod intent."""

    ALL_UNPRIVILEGED = ALL_GUILDS_UNPRIVILEGED | ALL_DMS | ALL_AUTO_MODERATION
    """Every non-privileged intent."""

    ALL_PRIVILEGED = ALL_GUILDS_PRIVILEGED | MESSAGE_CONTENT
    """Every privileged intent."""

    ALL = ALL_UNPRIVILEGED | ALL_PRIVILEGED
    """Every known intent."""

    @property
    def is_privileged(self) -> bool:
        """Whether any privileged intent is enabled."""
        return bool(self & Intents.ALL_PRIVILEGED)

    def __str__(self) -> str:
        return self.name or str(self.value)
