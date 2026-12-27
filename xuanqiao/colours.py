# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""British-English aliases for :mod:`xuanqiao.colors`."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("Colour", "ColourGradient", "Colourish")

import typing

from xuanqiao import colors

Colour = colors.Color
"""Alias of :class:`xuanqiao.colors.Color`."""

ColourGradient = colors.ColorGradient
"""Alias of :class:`xuanqiao.colors.ColorGradient`."""

Colourish = colors.Colorish
"""Alias of :class:`xuanqiao.colors.Colorish`."""
