# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""AutoMod rule, trigger and action models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "AutoModActionType",
    "AutoModBlockMessage",
    "AutoModEventType",
    "AutoModKeywordPresetType",
    "AutoModRule",
    "AutoModSendAlertMessage",
    "AutoModTimeout",
    "AutoModTriggerType",
    "KeywordPresetTrigger",
    "KeywordTrigger",
    "MemberProfileTrigger",
    "MentionSpamTrigger",
    "PartialAutoModAction",
    "PartialAutoModTrigger",
    "SpamTrigger",
)

import enum
import typing

import attrs

from xuanqiao import snowflakes
from xuanqiao.internal import attrs_extensions

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import traits


class _AutoModIntEnum(enum.IntEnum):
    """Integer enum with pseudo-member fallback for unknown payload values."""

    @classmethod
    def _missing_(cls, value: object) -> typing.Self:
        if isinstance(value, int):
            pseudo = int.__new__(cls, value)
            pseudo._name_ = typing.cast("str", None)
            pseudo._value_ = value
            return pseudo
        msg = f"{value!r} is not a valid {cls.__name__}"
        raise ValueError(msg)

    def __str__(self) -> str:
        name = typing.cast("str | None", self._name_)
        return name if name is not None else str(self._value_)

    def __repr__(self) -> str:
        name = typing.cast("str | None", self._name_)
        if name is None:
            return repr(self._value_)
        return f"<{type(self).__name__}.{name}: {self._value_!r}>"


class AutoModActionType(_AutoModIntEnum):
    """Kind of action executed when an AutoMod rule triggers."""

    BLOCK_MESSAGE = 1
    SEND_ALERT_MESSAGE = 2
    TIMEOUT = 3
    BLOCK_MEMBER_INTERACTION = 4


class AutoModEventType(_AutoModIntEnum):
    """Event category monitored by an AutoMod rule."""

    MESSAGE_SEND = 1
    MEMBER_UPDATE = 2


class AutoModTriggerType(_AutoModIntEnum):
    """Kind of content an AutoMod rule matches."""

    KEYWORD = 1
    SPAM = 3
    KEYWORD_PRESET = 4
    MENTION_SPAM = 5
    MEMBER_PROFILE = 6


class AutoModKeywordPresetType(_AutoModIntEnum):
    """Built-in keyword presets provided by Discord."""

    PROFANITY = 1
    SEXUAL_CONTENT = 2
    SLURS = 3


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class PartialAutoModAction:
    """Base class for AutoMod actions."""

    type: AutoModActionType = attrs.field()


@attrs.define(kw_only=True, weakref_slot=False)
class AutoModBlockMessage(PartialAutoModAction):
    """Block the triggering message."""

    custom_message: str | None = attrs.field()


@attrs.define(kw_only=True, weakref_slot=False)
class AutoModSendAlertMessage(PartialAutoModAction):
    """Post an alert about the triggering content to a channel."""

    channel_id: snowflakes.Snowflake = attrs.field()


@attrs.define(kw_only=True, weakref_slot=False)
class AutoModTimeout(PartialAutoModAction):
    """Time out the member who sent the triggering message."""

    duration: datetime.timedelta = attrs.field()


@attrs.define(kw_only=True, weakref_slot=False)
class AutoModBlockMemberAction(PartialAutoModAction):
    """Block a member from interacting with the guild."""


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class PartialAutoModTrigger:
    """Base class for AutoMod triggers."""

    type: AutoModTriggerType = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(kw_only=True, weakref_slot=False)
class KeywordTrigger(PartialAutoModTrigger):
    """Match message content against keywords and regex patterns."""

    keyword_filter: typing.Sequence[str] = attrs.field(eq=False, hash=False, repr=False)
    regex_patterns: typing.Sequence[str] = attrs.field(eq=False, hash=False, repr=False)
    allow_list: typing.Sequence[str] = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(kw_only=True, weakref_slot=False)
class SpamTrigger(PartialAutoModTrigger):
    """Use Discord's built-in spam detection."""


@attrs.define(kw_only=True, weakref_slot=False)
class KeywordPresetTrigger(PartialAutoModTrigger):
    """Match configured keyword presets."""

    allow_list: typing.Sequence[str] = attrs.field(eq=False, hash=False, repr=False)
    presets: typing.Sequence[AutoModKeywordPresetType | int] = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(kw_only=True, weakref_slot=False)
class MentionSpamTrigger(PartialAutoModTrigger):
    """Match messages exceeding the mention limit."""

    mention_total_limit: int = attrs.field(eq=False, hash=False, repr=False)
    mention_raid_protection_enabled: bool = attrs.field(eq=False, hash=False, repr=False)


@attrs.define(kw_only=True, weakref_slot=False)
class MemberProfileTrigger(PartialAutoModTrigger):
    """Match member profile fields against keywords and regex patterns."""

    keyword_filter: typing.Sequence[str] = attrs.field(eq=False, hash=False, repr=False)
    regex_patterns: typing.Sequence[str] = attrs.field(eq=False, hash=False, repr=False)
    allow_list: typing.Sequence[str] = attrs.field(eq=False, hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(hash=True, kw_only=True, weakref_slot=False)
class AutoModRule(snowflakes.Unique):
    """An AutoMod rule configured for a guild."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _id: snowflakes.Snowflake = attrs.field(alias="id", eq=True, hash=True, repr=True)
    guild_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=True)
    creator_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    event_type: AutoModEventType = attrs.field(eq=False, hash=False, repr=True)
    trigger: PartialAutoModTrigger = attrs.field(eq=False, hash=False, repr=False)
    actions: typing.Sequence[PartialAutoModAction] = attrs.field(eq=False, hash=False, repr=False)
    is_enabled: bool = attrs.field(eq=False, hash=False, repr=False)
    exempt_role_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(eq=False, hash=False, repr=False)
    exempt_channel_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(eq=False, hash=False, repr=False)

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value
