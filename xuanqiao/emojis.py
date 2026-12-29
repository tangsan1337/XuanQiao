# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Unicode and custom emoji models."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("CustomEmoji", "Emoji", "KnownCustomEmoji", "UnicodeEmoji")

import abc
import re
import typing

import attrs

from xuanqiao import files
from xuanqiao import snowflakes
from xuanqiao import urls
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users

_TWEMOJI_PNG_BASE_URL: typing.Final[str] = "https://raw.githubusercontent.com/discord/twemoji/master/assets/72x72/"
_CUSTOM_EMOJI_REGEX: typing.Final[typing.Pattern[str]] = re.compile(r"<(?P<flags>[^:]*):(?P<name>[^:]*):(?P<id>\d+)>")


class Emoji(files.WebResource, abc.ABC):
    """Base class for Unicode and custom emojis."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """Generic name or representation of this emoji."""

    @property
    @abc.abstractmethod
    def url(self) -> str:
        """URL of the emoji image."""

    @property
    @abc.abstractmethod
    def url_name(self) -> str:
        """Representation used inside custom emoji identifiers."""

    @property
    @abc.abstractmethod
    def mention(self) -> str:
        """Mention string for this emoji."""

    @classmethod
    def parse(cls, string: str, /) -> UnicodeEmoji | CustomEmoji:
        """Parse a custom emoji mention or return a Unicode emoji."""
        if string.startswith("<") and string.endswith(">"):
            return CustomEmoji.parse(string)
        return UnicodeEmoji.parse(string)


class UnicodeEmoji(str, Emoji):
    """A Unicode emoji represented by its string form."""

    __slots__: typing.Sequence[str] = ()

    @property
    def name(self) -> str:
        """Return the emoji string."""
        return self

    @property
    def url_name(self) -> str:
        return self

    @property
    def mention(self) -> str:
        return self

    @property
    def codepoints(self) -> typing.Sequence[int]:
        """Unicode code points composing this emoji."""
        return [ord(character) for character in self]

    @property
    def filename(self) -> str:
        """Twemoji-style PNG filename derived from the code points."""
        codepoints = self.codepoints
        if codepoints[1:2] == [0xFE0F] and len(codepoints) <= 4 and codepoints[2:3] != [0x200D]:
            codepoints = [codepoints[0], *codepoints[2:]]

        return "-".join(f"{codepoint:x}" for codepoint in codepoints) + ".png"

    @property
    def url(self) -> str:
        """Twemoji PNG URL for this emoji."""
        return _TWEMOJI_PNG_BASE_URL + self.filename

    @property
    def unicode_escape(self) -> str:
        """Unicode escape representation of this emoji."""
        return bytes(self, "unicode_escape").decode("utf-8")

    @classmethod
    def parse_codepoints(cls, codepoint: int, *codepoints: int) -> UnicodeEmoji:
        """Construct an emoji from one or more code point integers."""
        return cls("".join(map(chr, (codepoint, *codepoints))))

    @classmethod
    def parse_unicode_escape(cls, escape: str) -> UnicodeEmoji:
        """Construct an emoji from a Unicode escape string."""
        return cls(escape.encode("utf-8"), "unicode_escape")

    @classmethod
    def parse(cls, string: str, /) -> UnicodeEmoji:
        """Treat ``string`` as a Unicode emoji."""
        return cls(string)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class CustomEmoji(snowflakes.Unique, Emoji):  # noqa: PLW1641 - custom equality
    """A custom guild or application emoji identified by its snowflake."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    _name: str = attrs.field(alias="name", eq=False, hash=False, repr=True)
    is_animated: bool = attrs.field(eq=False, hash=False, repr=True)

    def __str__(self) -> str:
        return self.mention

    def __eq__(self, other: object) -> bool:
        if isinstance(other, CustomEmoji):
            return self.id == other.id
        return False

    @property
    def filename(self) -> str:
        return str(self.id) + (".gif" if self.is_animated else ".png")

    @property
    def url_name(self) -> str:
        return f"{self.name}:{self.id}"

    @property
    def mention(self) -> str:
        return f"<{'a' if self.is_animated else ''}:{self.url_name}>"

    @property
    def url(self) -> str:
        extension = "gif" if self.is_animated else "png"
        return routes.CDN_CUSTOM_EMOJI.compile(urls.CDN_URL, emoji_id=self.id, file_format=extension)

    @classmethod
    def parse(cls, string: str, /) -> CustomEmoji:
        """Parse a custom emoji mention such as ``<a:name:123>``."""
        if match := _CUSTOM_EMOJI_REGEX.match(string):
            return CustomEmoji(
                id=snowflakes.Snowflake(match.group("id")),
                name=match.group("name"),
                is_animated=match.group("flags").lower() == "a",
            )

        msg = "Expected an emoji mention"
        raise ValueError(msg)

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class KnownCustomEmoji(CustomEmoji):
    """A custom emoji with known guild/application ownership details."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    guild_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    role_ids: typing.Sequence[snowflakes.Snowflake] = attrs.field(eq=False, hash=False, repr=False)
    user: users.User | None = attrs.field(eq=False, hash=False, repr=False)
    is_colons_required: bool = attrs.field(eq=False, hash=False, repr=False)
    is_managed: bool = attrs.field(eq=False, hash=False, repr=False)
    is_available: bool = attrs.field(eq=False, hash=False, repr=False)
