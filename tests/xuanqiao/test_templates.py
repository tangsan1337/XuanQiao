# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import mock
import pytest
from xuanqiao import templates


class TestTemplate:
    @pytest.fixture
    def obj(self):
        return templates.Template(
            app=mock.Mock(),
            code="abc123",
            name="Test Template",
            description="Template used for testing",
            usage_count=101,
            creator=object(),
            created_at=object(),
            updated_at=object(),
            source_guild=mock.Mock(id=123),
            is_unsynced=True,
        )

    @pytest.mark.asyncio
    async def test_fetch_self(self, obj):
        obj.app.rest.fetch_template = mock.AsyncMock()
        assert await obj.fetch_self() is obj.app.rest.fetch_template.return_value
        obj.app.rest.fetch_template.assert_awaited_once_with("abc123")

    @pytest.mark.asyncio
    async def test_edit(self, obj):
        obj.app.rest.edit_template = mock.AsyncMock()
        returned = await obj.edit(name="Test Template 2", description="Electric Boogaloo")
        assert returned is obj.app.rest.edit_template.return_value
        obj.app.rest.edit_template.assert_awaited_once_with(
            obj.source_guild, obj, name="Test Template 2", description="Electric Boogaloo"
        )

    @pytest.mark.asyncio
    async def test_delete(self, obj):
        obj.app.rest.delete_template = mock.AsyncMock()
        await obj.delete()
        obj.app.rest.delete_template.assert_awaited_once_with(obj.source_guild, obj)

    @pytest.mark.asyncio
    async def test_sync(self, obj):
        obj.app.rest.sync_guild_template = mock.AsyncMock()
        assert await obj.sync() is obj.app.rest.sync_guild_template.return_value
        obj.app.rest.sync_guild_template.assert_awaited_once_with(123, "abc123")

    def test_str(self, obj):
        assert str(obj) == "https://discord.new/abc123"
