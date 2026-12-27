# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import datetime
from xuanqiao import sessions


def test_SessionStartLimit_used_property():
    obj = sessions.SessionStartLimit(
        total=100, remaining=12, reset_after=datetime.timedelta(seconds=1), max_concurrency=1
    )
    assert obj.used == 88


def test_SessionStartLimit_reset_at_property():
    obj = sessions.SessionStartLimit(
        total=100, remaining=2, reset_after=datetime.timedelta(hours=1, days=10), max_concurrency=1
    )
    obj._created_at = datetime.datetime(2020, 7, 22, 22, 22, 36, 988017, tzinfo=datetime.UTC)
    assert obj.reset_at == datetime.datetime(2020, 8, 1, 23, 22, 36, 988017, tzinfo=datetime.UTC)
