# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Sticker pack, sticker and format models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "GuildSticker",
    "PartialSticker",
    "StandardSticker",
    "StickerFormatType",
    "StickerPack",
    "StickerType",
)

import enum
import typing

import attrs

from xuanqiao import snowflakes
from xuanqiao import undefined
from xuanqiao import urls
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import users


class _StickerIntEnum(enum.IntEnum):
    """Int enum retaining unknown numeric values as pseudo-members."""

    @classmethod
    def _missing_(cls, value: object) -> typing.Self:
        if isinstance(value, int):
            pseudo = int.__new__(cls, value)
            pseudo._name_ = typing.cast("str", None)
            pseudo._value_ = value
            return pseudo
        msg = f"{value!r} is not a valid {cls.__name__}"
        raise ValueError(msg)

    def __str__(self) -> str:
        name = typing.cast("str | None", self._name_)
        return name if name is not None else str(self._value_)

    def __repr__(self) -> str:
        name = typing.cast("str | None", self._name_)
        if name is None:
            return repr(self._value_)
        return f"<{type(self).__name__}.{name}: {self._value_!r}>"


@typing.final
class StickerType(_StickerIntEnum):
    """Type of a Discord sticker."""

    STANDARD = 1
    GUILD = 2


@typing.final
class StickerFormatType(_StickerIntEnum):
    """Asset format of a sticker."""

    PNG = 1
    APNG = 2
    LOTTIE = 3
    GIF = 4


@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class StickerPack(snowflakes.Unique):
    """A sticker pack containing standard stickers."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=False)
    description: str = attrs.field(eq=False, hash=False, repr=False)
    cover_sticker_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)
    stickers: typing.Sequence[StandardSticker] = attrs.field(eq=False, hash=False, repr=False)
    sku_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=False)
    banner_asset_id: snowflakes.Snowflake | None = attrs.field(eq=False, hash=False, repr=False)

    def make_banner_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Return the sticker pack banner URL, or ``None`` if unset."""
        if self.banner_asset_id is None:
            return None

        return routes.CDN_STICKER_PACK_BANNER.compile_to_file(
            urls.CDN_URL, hash=self.banner_asset_id, size=size, file_format=file_format, lossless=lossless
        )

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class PartialSticker(snowflakes.Unique):
    """Partial sticker information attached to a message."""

    _id: snowflakes.Snowflake = attrs.field(alias="id", hash=True, repr=True)
    name: str = attrs.field(eq=False, hash=False, repr=False)
    format_type: StickerFormatType | int = attrs.field(eq=False, hash=False, repr=True)

    def make_url(  # noqa: PLR0912 - validation branches for format pairs
        self,
        *,
        file_format: undefined.UndefinedOr[
            typing.Literal["LOTTIE", "PNG", "JPEG", "JPG", "WEBP", "APNG", "AWEBP", "AVIF", "AAVIF", "GIF"]
        ] = undefined.UNDEFINED,
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL:
        """Generate the CDN URL for this sticker in the requested format."""
        sticker_format = StickerFormatType(self.format_type)

        selected_format = file_format
        if not selected_format:
            if sticker_format == StickerFormatType.LOTTIE:
                selected_format = "LOTTIE"
            elif sticker_format == StickerFormatType.APNG:
                selected_format = "APNG"
            elif sticker_format == StickerFormatType.GIF:
                selected_format = "GIF"
            else:
                selected_format = "PNG"

        if sticker_format == StickerFormatType.GIF:
            if selected_format == "APNG":
                msg = "This asset is a GIF, which is not available as APNG."
                raise TypeError(msg)
        elif sticker_format == StickerFormatType.APNG:
            if selected_format in ("AWEBP", "AAVIF", "GIF"):
                msg = "This asset is an APNG, which is not available as AWEBP, AAVIF or GIF."
                raise TypeError(msg)
        elif sticker_format == StickerFormatType.PNG:
            if selected_format in {"APNG", "AWEBP", "AAVIF", "GIF"}:
                msg = f"This asset is not animated, so it cannot be retrieved as {selected_format}."
                raise TypeError(msg)
        elif sticker_format == StickerFormatType.LOTTIE and selected_format != "LOTTIE":
            msg = "This asset is a LOTTIE, which is not available in alternative formats."
            raise TypeError(msg)

        if selected_format == "LOTTIE" and self.format_type != StickerFormatType.LOTTIE:
            msg = "This asset is not a LOTTIE, so it cannot be retrieved in the LOTTIE format."
            raise TypeError(msg)

        return routes.CDN_STICKER.compile_to_file(
            urls.MEDIA_PROXY_URL if self.format_type != StickerFormatType.LOTTIE else urls.CDN_URL,
            sticker_id=self.id,
            file_format=selected_format,
            size=size,
            lossless=lossless,
        )

    @property
    def id(self) -> snowflakes.Snowflake:
        return self._id

    @id.setter  # noqa: A003
    def id(self, value: snowflakes.Snowflake) -> None:
        self._id = value


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class StandardSticker(PartialSticker):
    """A standard sticker belonging to a sticker pack."""

    type: StickerType = attrs.field(eq=False, hash=False, repr=False, init=False, default=StickerType.STANDARD)
    description: str | None = attrs.field(eq=False, hash=False, repr=False)
    pack_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False, repr=True)
    sort_value: int = attrs.field(eq=False, hash=False, repr=False)
    tags: typing.Sequence[str] = attrs.field(eq=False, hash=False, repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class GuildSticker(PartialSticker):
    """A sticker uploaded to a guild."""

    type: StickerType = attrs.field(eq=False, hash=False, repr=False, init=False, default=StickerType.GUILD)
    description: str | None = attrs.field(eq=False, hash=False, repr=False)
    guild_id: snowflakes.Snowflake = attrs.field(eq=False, hash=False)
    is_available: bool = attrs.field(eq=False, hash=False)
    tag: str = attrs.field(eq=False, hash=False)
    user: users.User | None = attrs.field(eq=False, hash=False, repr=False)
