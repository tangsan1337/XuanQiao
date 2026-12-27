# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import pytest
from xuanqiao import emojis
from xuanqiao import snowflakes


class TestEmoji:
    @pytest.mark.parametrize(
        ("input", "output"),
        [
            ("<:foo:12345>", emojis.CustomEmoji(id=snowflakes.Snowflake(12345), name="foo", is_animated=False)),
            ("<bar:foo:12345>", emojis.CustomEmoji(id=snowflakes.Snowflake(12345), name="foo", is_animated=False)),
            ("<a:foo:12345>", emojis.CustomEmoji(id=snowflakes.Snowflake(12345), name="foo", is_animated=True)),
            ("👌", emojis.UnicodeEmoji("👌")),
            ("🇬🇧", emojis.UnicodeEmoji("🇬🇧")),
        ],
    )
    def test_parse(self, input, output):
        assert emojis.Emoji.parse(input) == output


class TestUnicodeEmoji:
    @pytest.fixture
    def emoji(self):
        return emojis.UnicodeEmoji("👌")

    def test_name_property(self, emoji):
        assert emoji.name == emoji

    def test_url_name_property(self, emoji):
        assert emoji.url_name == emoji

    def test_mention_property(self, emoji):
        assert emoji.mention == emoji

    def test_codepoints_property(self, emoji):
        assert emoji.codepoints == [128076]

    @pytest.mark.parametrize(
        ("codepoints", "expected_filename"),
        [
            ([128076], "1f44c"),
            ([128076, 128076, 128076, 128076], "1f44c-1f44c-1f44c-1f44c"),
            ([65039, 128076], "fe0f-1f44c"),
            ([128076, 65039, 128076, 128076, 128076], "1f44c-fe0f-1f44c-1f44c-1f44c"),
            ([128076, 65039, 8205], "1f44c-fe0f-200d"),
            ([8205, 65039, 128076, 128076], "200d-1f44c-1f44c"),
        ],
    )
    def test_filename_property(self, codepoints, expected_filename):
        emoji = emojis.UnicodeEmoji.parse_codepoints(*codepoints)
        assert emoji.filename == f"{expected_filename}.png"

    def test_url_property(self, emoji):
        assert emoji.url == "https://raw.githubusercontent.com/discord/twemoji/master/assets/72x72/1f44c.png"

    def test_unicode_escape_property(self, emoji):
        assert emoji.unicode_escape == "\\U0001f44c"

    def test_parse_codepoints(self, emoji):
        assert emojis.UnicodeEmoji.parse_codepoints(128076) == emoji

    def test_parse_unicode_escape(self, emoji):
        assert emojis.UnicodeEmoji.parse_unicode_escape("\\U0001f44c") == emoji

    def test_str_operator(self, emoji):
        assert str(emoji) == emoji

    @pytest.mark.parametrize(
        ("input", "output"), [("👌", emojis.UnicodeEmoji("👌")), ("🇬🇧", emojis.UnicodeEmoji("🇬🇧"))]
    )
    def test_parse(self, input, output):
        assert emojis.UnicodeEmoji.parse(input) == output


class TestCustomEmoji:
    @pytest.fixture
    def emoji(self):
        return emojis.CustomEmoji(id=3213452, name="ok", is_animated=False)

    def test_filename_property(self, emoji):
        assert emoji.filename == "3213452.png"

    def test_filename_property_when_animated(self, emoji):
        emoji.is_animated = True
        assert emoji.filename == "3213452.gif"

    def test_url_name_property(self, emoji):
        assert emoji.url_name == "ok:3213452"

    def test_mention_property(self, emoji):
        assert emoji.mention == "<:ok:3213452>"

    def test_mention_property_when_animated(self, emoji):
        emoji.is_animated = True
        assert emoji.mention == "<a:ok:3213452>"

    def test_url_property(self, emoji):
        assert emoji.url == "https://cdn.discordapp.com/emojis/3213452.png"

    def test_str_operator_when_populated_name(self):
        emoji = emojis.CustomEmoji(id=snowflakes.Snowflake(12345), name="peepoSad", is_animated=True)
        assert str(emoji) == emoji.mention

    @pytest.mark.parametrize(
        ("input", "output"),
        [
            ("<:foo:12345>", emojis.CustomEmoji(id=snowflakes.Snowflake(12345), name="foo", is_animated=False)),
            ("<bar:foo:12345>", emojis.CustomEmoji(id=snowflakes.Snowflake(12345), name="foo", is_animated=False)),
            ("<a:foo:12345>", emojis.CustomEmoji(id=snowflakes.Snowflake(12345), name="foo", is_animated=True)),
        ],
    )
    def test_parse(self, input, output):
        assert emojis.CustomEmoji.parse(input) == output

    def test_parse_unhappy_path(self):
        with pytest.raises(ValueError, match="Expected an emoji mention"):
            emojis.CustomEmoji.parse("xxx")
