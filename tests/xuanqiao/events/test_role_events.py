# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import mock
import pytest
from xuanqiao import guilds
from xuanqiao.events import role_events


class TestRoleCreateEvent:
    @pytest.fixture
    def event(self):
        return role_events.RoleCreateEvent(shard=object(), role=mock.Mock(guilds.Role))

    def test_app_property(self, event):
        assert event.app is event.role.app

    def test_guild_id_property(self, event):
        event.role.guild_id = 123
        assert event.guild_id == 123

    def test_role_id_property(self, event):
        event.role.id = 123
        assert event.role_id == 123


class TestRoleUpdateEvent:
    @pytest.fixture
    def event(self):
        return role_events.RoleUpdateEvent(shard=object(), role=mock.Mock(guilds.Role), old_role=mock.Mock(guilds.Role))

    def test_app_property(self, event):
        assert event.app is event.role.app

    def test_guild_id_property(self, event):
        event.role.guild_id = 123
        assert event.guild_id == 123

    def test_role_id_property(self, event):
        event.role.id = 123
        assert event.role_id == 123

    def test_old_role(self, event):
        event.old_role.guild_id = 123
        event.old_role.id = 456
        assert event.old_role.guild_id == 123
        assert event.old_role.id == 456
