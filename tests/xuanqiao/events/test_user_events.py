# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import mock
import pytest
from xuanqiao.events import user_events


class TestOwnUserUpdateEvent:
    @pytest.fixture
    def event(self):
        return user_events.OwnUserUpdateEvent(shard=None, old_user=None, user=mock.Mock())

    def test_app_property(self, event):
        assert event.app is event.user.app
