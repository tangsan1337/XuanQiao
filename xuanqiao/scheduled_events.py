# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Guild scheduled event models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "EventPrivacyLevel",
    "ScheduledEvent",
    "ScheduledEventRecurrenceFrequency",
    "ScheduledEventRecurrenceMonth",
    "ScheduledEventRecurrenceNWeekday",
    "ScheduledEventRecurrenceRule",
    "ScheduledEventRecurrenceWeekday",
    "ScheduledEventStatus",
    "ScheduledEventType",
    "ScheduledEventUser",
    "ScheduledExternalEvent",
    "ScheduledStageEvent",
    "ScheduledVoiceEvent",
)

import enum
import typing

import attrs

from xuanqiao import snowflakes
from xuanqiao import urls
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users


class _ScheduledIntEnum(enum.IntEnum):
    """Int enum preserving unknown values as pseudo-members."""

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


class EventPrivacyLevel(_ScheduledIntEnum):
    """Privacy level of a scheduled event."""

    GUILD_ONLY = 2


class ScheduledEventType(_ScheduledIntEnum):
    """Entity type associated with a scheduled event."""

    STAGE_INSTANCE = 1
    VOICE = 2
    EXTERNAL = 3


class ScheduledEventStatus(_ScheduledIntEnum):
    """Lifecycle status of a scheduled event."""

    SCHEDULED = 1
    ACTIVE = 2
    COMPLETED = 3
    CANCELED = 4
    CANCELLED = 4


class ScheduledEventRecurrenceFrequency(_ScheduledIntEnum):
    """Frequency of a recurring scheduled event."""

    YEARLY = 0
    MONTHLY = 1
    WEEKLY = 2
    DAILY = 3


class ScheduledEventRecurrenceWeekday(_ScheduledIntEnum):
    """Weekday on which a scheduled event may recur."""

    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6


class ScheduledEventRecurrenceMonth(_ScheduledIntEnum):
    """Month in which a scheduled event may recur."""

    JANUARY = 1
    FEBRUARY = 2
    MARCH = 3
    APRIL = 4
    MAY = 5
    JUNE = 6
    JULY = 7
    AUGUST = 8
    SEPTEMBER = 9
    OCTOBER = 10
    NOVEMBER = 11
    DECEMBER = 12


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ScheduledEventRecurrenceNWeekday:
    """A specific weekday within a specific week of a month."""

    n: int = attrs.field(repr=True)
    day: ScheduledEventRecurrenceWeekday | int = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ScheduledEventRecurrenceRule:
    """Recurrence rule for a scheduled event."""

    start: datetime.datetime = attrs.field(repr=True)
    frequency: ScheduledEventRecurrenceFrequency | int = attrs.field(repr=True)
    interval: int = attrs.field(default=1, repr=True)
    by_weekday: typing.Sequence[ScheduledEventRecurrenceWeekday | int] | None = attrs.field(default=None, repr=False)
    by_n_weekday: typing.Sequence[ScheduledEventRecurrenceNWeekday] | None = attrs.field(default=None, repr=False)
    by_month: typing.Sequence[ScheduledEventRecurrenceMonth | int] | None = attrs.field(default=None, repr=False)
    by_month_day: typing.Sequence[int] | None = attrs.field(default=None, repr=False)
    end: datetime.datetime | None = attrs.field(default=None, repr=False)
    by_year_day: typing.Sequence[int] | None = attrs.field(default=None, repr=False)
    count: int | None = attrs.field(default=None, repr=False)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ScheduledEvent(snowflakes.Unique):
    """Base model for a guild scheduled event."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    guild_id: snowflakes.Snowflake = attrs.field(hash=False, repr=True)
    name: str = attrs.field(hash=False, repr=True)
    description: str | None = attrs.field(hash=False, repr=False)
    start_time: datetime.datetime = attrs.field(hash=False, repr=False)
    _end_time: datetime.datetime | None = attrs.field(alias="end_time", hash=False, repr=False)
    privacy_level: EventPrivacyLevel = attrs.field(hash=False, repr=False)
    status: ScheduledEventStatus = attrs.field(hash=False, repr=True)
    entity_type: ScheduledEventType = attrs.field(hash=False, repr=True)
    creator: users.User | None = attrs.field(hash=False, repr=False)
    user_count: int | None = attrs.field(hash=False, repr=False)
    image_hash: str | None = attrs.field(hash=False, repr=False)
    recurrence_rule: ScheduledEventRecurrenceRule | None = attrs.field(hash=False, repr=False)

    def make_image_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Generate the scheduled event cover image URL, if set."""
        if self.image_hash is None:
            return None

        return routes.SCHEDULED_EVENT_COVER.compile_to_file(
            urls.CDN_URL,
            scheduled_event_id=self.id,
            hash=self.image_hash,
            size=size,
            file_format=file_format,
            lossless=lossless,
        )

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value

    @property
    def end_time(self) -> datetime.datetime | None:
        return self._end_time

    @end_time.setter
    def end_time(self, value: datetime.datetime | None) -> None:
        self._end_time = value


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ScheduledExternalEvent(ScheduledEvent):
    """Scheduled event taking place outside Discord."""

    location: str = attrs.field(hash=False, repr=False)

    @property
    def end_time(self) -> datetime.datetime:
        return typing.cast("datetime.datetime", self._end_time)

    @end_time.setter
    def end_time(self, value: datetime.datetime | None) -> None:
        self._end_time = value


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ScheduledStageEvent(ScheduledEvent):
    """Scheduled event taking place in a stage channel."""

    channel_id: snowflakes.Snowflake = attrs.field(hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ScheduledVoiceEvent(ScheduledEvent):
    """Scheduled event taking place in a voice channel."""

    channel_id: snowflakes.Snowflake = attrs.field(hash=False, repr=False)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ScheduledEventUser:
    """A user subscribed to a scheduled event."""

    event_id: snowflakes.Snowflake = attrs.field(hash=False, repr=True)
    user: users.User = attrs.field(hash=True, repr=True)
    member: guilds.Member | None = attrs.field(hash=False, repr=False)
