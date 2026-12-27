# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""RGB colour value type and role colour gradients."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("Color", "ColorGradient", "Colorish")

import re
import string
import typing

if typing.TYPE_CHECKING:
    from collections.abc import MutableMapping
    from typing import Self


_RGB_MAX: typing.Final[int] = 0xFF
_RGB_MASK: typing.Final[int] = 0xFF_FF_FF
_FLOAT_CHANNEL_RE: typing.Final[typing.Pattern[str]] = re.compile(r"0\.\d*|\.\d+|1\.0*")
_BRACKET_PAIRS: typing.Final[dict[str, str]] = {"(": ")", "[": "]", "{": "}", "<": ">"}


def _parse_int_channel(text: str, channel: str) -> int:
    if not text:
        msg = f"Expected 1 to 3 digits for {channel} channel, got 0"
        raise ValueError(msg)
    if any(char not in string.digits for char in text):
        msg = f"Expected digits only for {channel} channel"
        raise ValueError(msg)
    if len(text) > 3:
        msg = f"Expected 1 to 3 digits for {channel} channel, got {len(text)}"
        raise ValueError(msg)

    value = int(text)
    if value > _RGB_MAX:
        msg = f"Expected {channel} channel to be in the inclusive range of 0 and 255, got {text!r}"
        raise ValueError(msg)
    return value


def _parse_float_channel(text: str, channel: str) -> float:
    if text.count(".") != 1:
        msg = f'Expected exactly 1 decimal point "." in {channel} channel'
        raise ValueError(msg)
    if _FLOAT_CHANNEL_RE.match(text) is None:
        msg = f"Expected {channel} channel to be a decimal in the inclusive range of 0.0 and 1.0"
        raise ValueError(msg)
    return float(text)


class Color(int):
    """An immutable 24-bit RGB colour.

    ``Color`` is an :class:`int` subclass so it can be passed directly to
    Discord API fields. It supports construction from an integer, RGB channels,
    floating-point channels, hexadecimal strings and tuple-like strings.
    """

    __slots__: typing.Sequence[str] = ()

    def __init__(self, raw_rgb: typing.SupportsInt) -> None:
        value = int(raw_rgb)
        if not 0 <= value <= _RGB_MASK:
            msg = f"raw_rgb must be in the exclusive range of 0 and {_RGB_MASK}"
            raise ValueError(msg)
        super().__init__()

    def __repr__(self) -> str:
        red, green, blue = self.rgb
        return f"Color(r={hex(red)}, g={hex(green)}, b={hex(blue)})"

    def __str__(self) -> str:
        return self.hex_code

    @property
    def rgb(self) -> tuple[int, int, int]:
        """Return the red, green and blue channels as integers in ``0..255``."""
        return (self >> 16) & _RGB_MAX, (self >> 8) & _RGB_MAX, self & _RGB_MAX

    @property
    def rgb_float(self) -> tuple[float, float, float]:
        """Return the red, green and blue channels as floats in ``0.0..1.0``."""
        red, green, blue = self.rgb
        return red / _RGB_MAX, green / _RGB_MAX, blue / _RGB_MAX

    @property
    def raw_hex_code(self) -> str:
        """Return the six-digit uppercase hexadecimal code without ``#``."""
        return f"{int(self):06X}"

    @property
    def hex_code(self) -> str:
        """Return the six-digit uppercase hexadecimal code prefixed with ``#``."""
        return f"#{self.raw_hex_code}"

    @property
    def is_web_safe(self) -> bool:
        """Whether every channel is a multiple of ``0x33``."""
        red, green, blue = self.rgb
        return all(channel % 0x11 == 0 for channel in (red, green, blue))

    @classmethod
    def from_rgb(cls, red: int, green: int, blue: int, /) -> Color:
        """Construct a colour from integer channels in ``0..255``."""
        for channel, value in (("red", red), ("green", green), ("blue", blue)):
            if not 0 <= value <= _RGB_MAX:
                msg = f"Expected {channel} channel to be in the inclusive range of 0 and 255"
                raise ValueError(msg)
        return cls((red << 16) | (green << 8) | blue)

    @classmethod
    def from_rgb_float(cls, red: float, green: float, blue: float, /) -> Color:
        """Construct a colour from floating-point channels in ``0.0..1.0``."""
        for channel, value in (("red", red), ("green", green), ("blue", blue)):
            if not 0 <= value <= 1:
                msg = f"Expected {channel} channel to be in the inclusive range of 0.0 and 1.0"
                raise ValueError(msg)
        return cls.from_rgb(int(red * _RGB_MAX), int(green * _RGB_MAX), int(blue * _RGB_MAX))

    @classmethod
    def from_hex_code(cls, hex_code: str, /) -> Color:
        """Construct a colour from a three- or six-digit hexadecimal string.

        An optional leading ``#``, ``0x`` or ``0X`` is accepted.
        """
        code = hex_code
        if code.startswith("#"):
            code = code[1:]
        elif code.startswith(("0x", "0X")):
            code = code[2:]

        if not all(char in string.hexdigits for char in code):
            msg = "Color code must be hexadecimal"
            raise ValueError(msg)

        if len(code) == 3:
            red, green, blue = (int(char * 2, 16) for char in code)
            return cls.from_rgb(red, green, blue)

        if len(code) == 6:
            return cls.from_rgb(int(code[0:2], 16), int(code[2:4], 16), int(code[4:6], 16))

        msg = "Color code is invalid length. Must be 3 or 6 digits"
        raise ValueError(msg)

    @classmethod
    def from_int(cls, integer: typing.SupportsInt, /) -> Color:
        """Construct a colour from an integer RGB value."""
        return cls(integer)

    @classmethod
    def from_tuple_string(cls, tuple_str: str, /) -> Color:
        """Parse a whitespace- or comma-separated RGB triplet string.

        Optional matching ``()``, ``[]``, ``{}`` or ``<>`` brackets are allowed.
        All three channels must be integers in ``0..255`` or floats in
        ``0.0..1.0``.
        """
        text = tuple_str.strip()
        if len(text) >= 2:
            opening = text[0]
            closing = _BRACKET_PAIRS.get(opening)
            if closing is not None and text[-1] == closing:
                text = text[1:-1].strip()

        try:
            if "," in text:
                red, green, blue = (part.strip() for part in text.split(","))
            else:
                red, green, blue = text.split()
        except ValueError:
            msg = "Expected three comma/space separated values"
            raise ValueError(msg) from None

        parts = (red, green, blue)
        if any("." in part for part in parts):
            return cls.from_rgb_float(
                _parse_float_channel(red, "red"),
                _parse_float_channel(green, "green"),
                _parse_float_channel(blue, "blue"),
            )

        return cls.from_rgb(
            _parse_int_channel(red, "red"), _parse_int_channel(green, "green"), _parse_int_channel(blue, "blue")
        )

    @classmethod
    def of(cls, value: Colorish, /) -> Color:
        """Convert a colour-like value into a :class:`Color`."""
        if isinstance(value, cls):
            return value
        if isinstance(value, int):
            return cls.from_int(value)
        if isinstance(value, (list, tuple)):
            if len(value) != 3:
                msg = f"Color must be an RGB triplet if set to a {type(value).__name__} type"
                raise ValueError(msg)

            red, green, blue = value
            if isinstance(red, float) and isinstance(green, float) and isinstance(blue, float):
                return cls.from_rgb_float(red, green, blue)
            if isinstance(red, int) and isinstance(green, int) and isinstance(blue, int):
                return cls.from_rgb(red, green, blue)
        if isinstance(value, str):
            if any(char in "({[<,. " for char in value):
                return cls.from_tuple_string(value)

            prefixed = value.casefold().startswith(("#", "0x"))
            hex_length_valid = len(value) in (3, 6) and all(char in string.hexdigits for char in value)
            if prefixed or hex_length_valid:
                return cls.from_hex_code(value)

        msg = f"Could not transform {value!r} into a {cls.__qualname__} object"
        raise ValueError(msg)

    def to_bytes(
        self,
        length: typing.SupportsIndex = 3,
        byteorder: typing.Literal["little", "big"] = "big",
        *,
        signed: bool = False,
    ) -> bytes:
        """Encode the colour integer using :meth:`int.to_bytes`."""
        return int(self).to_bytes(length, byteorder, signed=signed)


Colorish = (
    Color
    | typing.SupportsInt
    | tuple[typing.SupportsInt, typing.SupportsInt, typing.SupportsInt]
    | tuple[typing.SupportsFloat, typing.SupportsFloat, typing.SupportsFloat]
    | typing.Sequence[typing.SupportsInt]
    | typing.Sequence[typing.SupportsFloat]
    | str
)
"""Any value accepted by :meth:`Color.of`."""


class ColorGradient:
    """A primary colour with optional secondary and tertiary role colours."""

    __slots__: typing.Sequence[str] = ("primary_color", "secondary_color", "tertiary_color")

    def __init__(
        self, *, primary_color: Color, secondary_color: Color | None = None, tertiary_color: Color | None = None
    ) -> None:
        self.primary_color = primary_color
        """The primary colour of the gradient."""

        self.secondary_color = secondary_color
        """The secondary colour, if set."""

        self.tertiary_color = tertiary_color
        """The tertiary colour, if set."""

    @classmethod
    def holographic(cls) -> ColorGradient:
        """Return Discord's holographic role colour gradient."""
        return cls(primary_color=Color(11_127_295), secondary_color=Color(16_759_788), tertiary_color=Color(16_761_760))

    @classmethod
    def of(
        cls, primary: Colorish, secondary: Colorish | None = None, tertiary: Colorish | None = None
    ) -> ColorGradient:
        """Build a gradient from colour-like values."""
        return cls(
            primary_color=Color.of(primary),
            secondary_color=Color.of(secondary) if secondary is not None else None,
            tertiary_color=Color.of(tertiary) if tertiary is not None else None,
        )

    @property
    def primary_colour(self) -> Color:
        """British-English alias for :attr:`primary_color`."""
        return self.primary_color

    @property
    def secondary_colour(self) -> Color | None:
        """British-English alias for :attr:`secondary_color`."""
        return self.secondary_color

    @property
    def tertiary_colour(self) -> Color | None:
        """British-English alias for :attr:`tertiary_color`."""
        return self.tertiary_color

    def __repr__(self) -> str:
        return (
            f"ColorGradient(primary_color={self.primary_color!r}, "
            f"secondary_color={self.secondary_color!r}, "
            f"tertiary_color={self.tertiary_color!r})"
        )

    def __eq__(self, other: object) -> bool:
        if type(other) is not type(self):
            return False
        return (
            self.primary_color == other.primary_color
            and self.secondary_color == other.secondary_color
            and self.tertiary_color == other.tertiary_color
        )

    __hash__ = None  # type: ignore[assignment]

    def __copy__(self) -> Self:
        return type(self)(
            primary_color=self.primary_color, secondary_color=self.secondary_color, tertiary_color=self.tertiary_color
        )

    def __deepcopy__(self, memo: MutableMapping[int, object]) -> Self:
        clone = self.__copy__()
        memo[id(self)] = clone
        return clone
