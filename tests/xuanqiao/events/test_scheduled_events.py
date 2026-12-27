# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import mock
from xuanqiao.events import scheduled_events


class TestScheduledEventCreateEvent:
    def test_app_property(self):
        mock_event = mock.Mock()
        event = scheduled_events.ScheduledEventCreateEvent(shard=mock.Mock(), event=mock_event)
        assert event.app is mock_event.app

    def test_event_id_property(self):
        mock_event = mock.Mock()
        event = scheduled_events.ScheduledEventCreateEvent(shard=mock.Mock(), event=mock_event)
        assert event.event_id is mock_event.id


class TestScheduledEventDeleteEvent:
    def test_app_property(self):
        mock_event = mock.Mock()
        event = scheduled_events.ScheduledEventDeleteEvent(shard=mock.Mock(), event=mock_event)
        assert event.app is mock_event.app

    def test_event_id_property(self):
        mock_event = mock.Mock()
        event = scheduled_events.ScheduledEventDeleteEvent(shard=mock.Mock(), event=mock_event)
        assert event.event_id is mock_event.id


class TestScheduledEventUpdateEvent:
    def test_app_property(self):
        mock_event = mock.Mock()
        event = scheduled_events.ScheduledEventUpdateEvent(shard=mock.Mock(), event=mock_event)
        assert event.app is mock_event.app

    def test_event_id_property(self):
        mock_event = mock.Mock()
        event = scheduled_events.ScheduledEventUpdateEvent(shard=mock.Mock(), event=mock_event)
        assert event.event_id is mock_event.id
