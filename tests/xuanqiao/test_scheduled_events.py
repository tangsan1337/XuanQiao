# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import mock
import pytest
from xuanqiao import scheduled_events
from xuanqiao import snowflakes
from xuanqiao import urls
from xuanqiao.internal import routes
from tests.xuanqiao import xuanqiao_test_helpers


class TestScheduledEvent:
    @pytest.fixture
    def model(self) -> scheduled_events.ScheduledEvent:
        return xuanqiao_test_helpers.mock_class_namespace(scheduled_events.ScheduledEvent, init_=False, slots_=False)()

    def test_make_image_url(self, model: scheduled_events.ScheduledEvent):
        model.id = snowflakes.Snowflake(543123)
        model.image_hash = "ododododo"
        with mock.patch.object(routes, "SCHEDULED_EVENT_COVER") as route:
            assert model.make_image_url(file_format="JPEG", size=1) is route.compile_to_file.return_value
        route.compile_to_file.assert_called_once_with(
            urls.CDN_URL, scheduled_event_id=543123, hash="ododododo", size=1, file_format="JPEG", lossless=True
        )

    def test_make_image_url_when_image_hash_is_none(self, model: scheduled_events.ScheduledEvent):
        model.image_hash = None
        with mock.patch.object(routes, "SCHEDULED_EVENT_COVER") as route:
            assert model.make_image_url(file_format="JPEG", size=1) is None
        route.compile_to_file.assert_not_called()
