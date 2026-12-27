# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import pytest
from xuanqiao import soundboard
from xuanqiao import urls
from xuanqiao.internal import routes


class TestSoundboardSound:
    @pytest.fixture
    def model(self):
        return soundboard.SoundboardSound(
            sound_id=123,
            name="quack",
            volume=1.0,
            emoji_id=None,
            emoji_name="🦆",
            guild_id=None,
            available=True,
            user=None,
        )

    def test_id_is_the_sound_id(self, model):
        assert model.id == 123
        assert int(model) == 123

    def test_make_url_defaults_to_mp3(self, model):
        assert str(model.make_url()) == f"{urls.CDN_URL}/soundboard-sounds/123.mp3"

    def test_make_url_ogg(self, model):
        assert str(model.make_url(file_format="OGG")) == f"{urls.CDN_URL}/soundboard-sounds/123.ogg"

    def test_make_url_rejects_invalid_format(self, model):
        with pytest.raises(TypeError):
            model.make_url(file_format="WAV")

    def test_cdn_route_is_defined(self):
        assert isinstance(routes.CDN_SOUNDBOARD_SOUND, routes.CDNRoute)
