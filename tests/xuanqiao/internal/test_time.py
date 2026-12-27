# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import datetime
import mock
import pytest
from xuanqiao.internal import time


def test_parse_iso_8601_date_with_negative_timezone():
    string = "2019-10-10T05:22:33.023456-02:30"
    date = time.iso8601_datetime_string_to_datetime(string)
    assert date.year == 2019
    assert date.month == 10
    assert date.day == 10
    assert date.hour == 5
    assert date.minute == 22
    assert date.second == 33
    assert date.microsecond == 23456
    offset = date.tzinfo.utcoffset(None)
    assert offset == datetime.timedelta(hours=-2, minutes=-30)


def test_slow_parse_iso_8601_date_with_positive_timezone():
    string = "2019-10-10T05:22:33.023456+02:30"
    date = time.iso8601_datetime_string_to_datetime(string)
    assert date.year == 2019
    assert date.month == 10
    assert date.day == 10
    assert date.hour == 5
    assert date.minute == 22
    assert date.second == 33
    assert date.microsecond == 23456
    offset = date.tzinfo.utcoffset(None)
    assert offset == datetime.timedelta(hours=2, minutes=30)


def test_parse_iso_8601_date_with_zulu():
    string = "2019-10-10T05:22:33.023456Z"
    date = time.iso8601_datetime_string_to_datetime(string)
    assert date.year == 2019
    assert date.month == 10
    assert date.day == 10
    assert date.hour == 5
    assert date.minute == 22
    assert date.second == 33
    assert date.microsecond == 23456
    offset = date.tzinfo.utcoffset(None)
    assert offset == datetime.timedelta(seconds=0)


def test_parse_iso_8601_date_with_milliseconds_instead_of_microseconds():
    string = "2019-10-10T05:22:33.023Z"
    date = time.iso8601_datetime_string_to_datetime(string)
    assert date.year == 2019
    assert date.month == 10
    assert date.day == 10
    assert date.hour == 5
    assert date.minute == 22
    assert date.second == 33
    assert date.microsecond == 23000


def test_parse_iso_8601_date_with_no_fraction():
    string = "2019-10-10T05:22:33Z"
    date = time.iso8601_datetime_string_to_datetime(string)
    assert date.year == 2019
    assert date.month == 10
    assert date.day == 10
    assert date.hour == 5
    assert date.minute == 22
    assert date.second == 33
    assert date.microsecond == 0


def test_speedup_replaces_python_version_when_available():
    try:
        import ciso8601

        assert time.fast_iso8601_datetime_string_to_datetime is ciso8601.parse_rfc3339
        assert time.iso8601_datetime_string_to_datetime is ciso8601.parse_rfc3339
    except ModuleNotFoundError:
        assert time.fast_iso8601_datetime_string_to_datetime is None
        assert time.iso8601_datetime_string_to_datetime is time.slow_iso8601_datetime_string_to_datetime


def test_parse_discord_epoch_to_datetime():
    discord_timestamp = 37921278956
    expected_timestamp = datetime.datetime(2016, 3, 14, 21, 41, 18, 956000, tzinfo=datetime.UTC)
    assert time.discord_epoch_to_datetime(discord_timestamp) == expected_timestamp


def test_parse_datetime_to_discord_epoch():
    timestamp = datetime.datetime(2022, 8, 13, 23, 10, 35, 843000, tzinfo=datetime.UTC)
    expected_discord_timestamp = 240361835843
    assert time.datetime_to_discord_epoch(timestamp) == expected_discord_timestamp


def test_parse_unix_epoch_to_datetime():
    unix_timestamp = 1457991678956
    expected_timestamp = datetime.datetime(2016, 3, 14, 21, 41, 18, 956000, tzinfo=datetime.UTC)
    assert time.unix_epoch_to_datetime(unix_timestamp) == expected_timestamp


def test_unix_epoch_to_datetime_with_out_of_range_positive_timestamp():
    assert time.unix_epoch_to_datetime(996877846784536) == datetime.datetime.max.replace(tzinfo=datetime.UTC)


def test_unix_epoch_to_datetime_with_out_of_range_negative_timestamp():
    assert time.unix_epoch_to_datetime(-996877846784536) == datetime.datetime.min.replace(tzinfo=datetime.UTC)


@pytest.mark.parametrize("error", [OSError, OverflowError, ValueError])
@pytest.mark.parametrize(
    ("epoch", "expected"), [(996877846784536, datetime.datetime.max), (-996877846784536, datetime.datetime.min)]
)
def test_unix_epoch_to_datetime_when_platform_rejects_timestamp(error, epoch, expected):
    fake_datetime = mock.Mock(
        datetime=mock.Mock(
            fromtimestamp=mock.Mock(side_effect=error), min=datetime.datetime.min, max=datetime.datetime.max
        ),
        UTC=datetime.UTC,
    )
    with mock.patch.object(time, "datetime", new=fake_datetime):
        result = time.unix_epoch_to_datetime(epoch)
    assert result == expected.replace(tzinfo=datetime.UTC)


@pytest.mark.parametrize(
    ("input_value", "expected_result"),
    [
        (5, 5),
        (2.718281828459045, 2),
        (datetime.timedelta(days=5, seconds=3, milliseconds=12), 432003),
        (-5, 0),
        (-2.718281828459045, 0),
        (datetime.timedelta(days=-5, seconds=-3, milliseconds=12), 0),
    ],
)
def test_timespan_to_int(input_value, expected_result):
    assert time.timespan_to_int(input_value) == expected_result


def test_utc_datetime():
    current_datetime = datetime.datetime.now(tz=datetime.UTC)

    class datetime_module:
        UTC = datetime.UTC

        class datetime:
            now = mock.Mock(return_value=current_datetime)

    with mock.patch.object(time, "datetime", datetime_module):
        result = time.utc_datetime()
    datetime_module.datetime.now.assert_called_once_with(tz=datetime.UTC)
    assert result == current_datetime


def test_local_datetime():
    current_datetime = datetime.datetime.now(tz=datetime.UTC)

    class datetime_module:
        UTC = datetime.UTC

        class datetime:
            now = mock.Mock(return_value=current_datetime)

    with mock.patch.object(time, "datetime", datetime_module):
        result = time.local_datetime()
    datetime_module.datetime.now.assert_called_once_with(tz=datetime.UTC)
    assert result == current_datetime.astimezone()
