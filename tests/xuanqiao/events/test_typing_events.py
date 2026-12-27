# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import mock
import pytest
from xuanqiao import channels
from xuanqiao.events import typing_events
from tests.xuanqiao import xuanqiao_test_helpers


class TestTypingEvent:
    @pytest.fixture
    def event(self):
        cls = xuanqiao_test_helpers.mock_class_namespace(
            typing_events.TypingEvent, channel_id=123, user_id=456, timestamp=object(), shard=object()
        )
        return cls()

    def test_get_user_when_no_cache(self, event):
        event = xuanqiao_test_helpers.mock_class_namespace(typing_events.TypingEvent, app=None)()
        assert event.get_user() is None

    def test_get_user(self, event):
        assert event.get_user() is event.app.cache.get_user.return_value

    def test_trigger_typing(self, event):
        event.app.rest.trigger_typing = mock.Mock()
        result = event.trigger_typing()
        event.app.rest.trigger_typing.assert_called_once_with(123)
        assert result is event.app.rest.trigger_typing.return_value


class TestGuildTypingEvent:
    @pytest.fixture
    def event(self):
        cls = xuanqiao_test_helpers.mock_class_namespace(typing_events.GuildTypingEvent)
        return cls(
            channel_id=123,
            timestamp=object(),
            shard=object(),
            guild_id=789,
            member=mock.Mock(id=456, app=mock.Mock(rest=mock.AsyncMock())),
        )

    def test_app_property(self, event):
        assert event.app is event.member.app

    def test_get_channel_when_no_cache(self):
        event = xuanqiao_test_helpers.mock_class_namespace(typing_events.GuildTypingEvent, app=None, init_=False)()
        assert event.get_channel() is None

    @pytest.mark.parametrize("guild_channel_impl", [channels.GuildNewsChannel, channels.GuildTextChannel])
    def test_get_channel(self, event, guild_channel_impl):
        event.app.cache.get_guild_channel = mock.Mock(return_value=mock.Mock(spec_set=guild_channel_impl))
        result = event.get_channel()
        assert result is event.app.cache.get_guild_channel.return_value
        event.app.cache.get_guild_channel.assert_called_once_with(123)

    @pytest.mark.asyncio
    async def test_get_guild_when_no_cache(self):
        event = xuanqiao_test_helpers.mock_class_namespace(typing_events.GuildTypingEvent, app=None, init_=False)()
        assert event.get_guild() is None

    def test_get_guild_when_available(self, event):
        result = event.get_guild()
        assert result is event.app.cache.get_available_guild.return_value
        event.app.cache.get_available_guild.assert_called_once_with(789)
        event.app.cache.get_unavailable_guild.assert_not_called()

    def test_get_guild_when_unavailable(self, event):
        event.app.cache.get_available_guild.return_value = None
        result = event.get_guild()
        assert result is event.app.cache.get_unavailable_guild.return_value
        event.app.cache.get_unavailable_guild.assert_called_once_with(789)
        event.app.cache.get_available_guild.assert_called_once_with(789)

    def test_user_id(self, event):
        assert event.user_id == event.member.id
        assert event.user_id == 456

    @pytest.mark.asyncio
    @pytest.mark.parametrize("guild_channel_impl", [channels.GuildNewsChannel, channels.GuildTextChannel])
    async def test_fetch_channel(self, event, guild_channel_impl):
        event.app.rest.fetch_channel = mock.AsyncMock(return_value=mock.Mock(spec_set=guild_channel_impl))
        await event.fetch_channel()
        event.app.rest.fetch_channel.assert_awaited_once_with(123)

    @pytest.mark.asyncio
    async def test_fetch_guild(self, event):
        await event.fetch_guild()
        event.app.rest.fetch_guild.assert_awaited_once_with(789)

    @pytest.mark.asyncio
    async def test_fetch_guild_preview(self, event):
        await event.fetch_guild_preview()
        event.app.rest.fetch_guild_preview.assert_awaited_once_with(789)

    @pytest.mark.asyncio
    async def test_fetch_member(self, event):
        await event.fetch_member()
        event.app.rest.fetch_member.assert_awaited_once_with(789, 456)


@pytest.mark.asyncio
class TestDMTypingEvent:
    @pytest.fixture
    def event(self):
        cls = xuanqiao_test_helpers.mock_class_namespace(typing_events.DMTypingEvent)
        return cls(
            channel_id=123, timestamp=object(), shard=object(), app=mock.Mock(rest=mock.AsyncMock()), user_id=456
        )

    async def test_fetch_channel(self, event):
        event.app.rest.fetch_channel = mock.AsyncMock(return_value=mock.Mock(spec_set=channels.DMChannel))
        await event.fetch_channel()
        event.app.rest.fetch_channel.assert_awaited_once_with(123)

    async def test_fetch_user(self, event):
        await event.fetch_user()
        event.app.rest.fetch_user.assert_awaited_once_with(456)
