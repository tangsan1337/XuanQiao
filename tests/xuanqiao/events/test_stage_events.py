# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import mock
import pytest
from xuanqiao import stage_instances
from xuanqiao.events import stage_events


class TestStageInstanceCreateEvent:
    @pytest.fixture
    def event(self):
        return stage_events.StageInstanceCreateEvent(shard=object(), stage_instance=mock.Mock())

    def test_app_property(self, event):
        assert event.app is event.stage_instance.app


class TestStageInstanceUpdateEvent:
    @pytest.fixture
    def event(self):
        return stage_events.StageInstanceUpdateEvent(
            shard=object(), stage_instance=mock.Mock(stage_instances.StageInstance)
        )

    def test_app_property(self, event):
        assert event.app is event.stage_instance.app


class TestStageInstanceDeleteEvent:
    @pytest.fixture
    def event(self):
        return stage_events.StageInstanceDeleteEvent(
            shard=object(), stage_instance=mock.Mock(stage_instances.StageInstance)
        )

    def test_app_property(self, event):
        assert event.app is event.stage_instance.app
