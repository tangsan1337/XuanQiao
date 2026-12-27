# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import pytest
from xuanqiao import errors
from xuanqiao.internal import invalid_requests


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def test_tracker_counts_invalid_statuses_and_prunes_window() -> None:
    clock = _Clock()
    tracker = invalid_requests.InvalidRequestTracker(limit=3, window=10.0, clock=clock)
    tracker.record(401)
    tracker.record(403)
    tracker.record(404)
    tracker.record(429)
    assert tracker.count == 3
    assert tracker.token_revoked is False
    clock.now = 10.1
    assert tracker.count == 0


def test_tracker_stops_at_limit() -> None:
    clock = _Clock()
    tracker = invalid_requests.InvalidRequestTracker(limit=2, window=10.0, clock=clock)
    tracker.record(403)
    tracker.record(429)
    with pytest.raises(errors.InvalidRequestLimitError) as exc_info:
        tracker.check()
    assert exc_info.value.count == 2
    assert exc_info.value.retry_after == pytest.approx(10.0)


def test_tracker_latches_revoked_token() -> None:
    tracker = invalid_requests.InvalidRequestTracker()
    tracker.record(401, token_revoked=True)
    assert tracker.token_revoked is True
    with pytest.raises(errors.TokenRevokedError):
        tracker.check()
    tracker.reset()
    tracker.check()
    assert tracker.token_revoked is False


def test_tracker_validates_settings() -> None:
    with pytest.raises(ValueError, match="limit"):
        invalid_requests.InvalidRequestTracker(limit=0)
    with pytest.raises(ValueError, match="window"):
        invalid_requests.InvalidRequestTracker(window=0)
