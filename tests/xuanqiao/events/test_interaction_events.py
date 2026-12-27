# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import mock
from xuanqiao.events import interaction_events


class TestInteractionCreateEvent:
    def test_app_property(self):
        mock_event = interaction_events.InteractionCreateEvent(shard=object(), interaction=mock.Mock())
        assert mock_event.app is mock_event.interaction.app
