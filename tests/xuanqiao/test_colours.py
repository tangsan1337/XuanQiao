# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
from xuanqiao import colors
from xuanqiao import colours


def test_colours():
    assert colors.Color is colours.Colour


def test_colour_gradient():
    assert colors.ColorGradient is colours.ColourGradient
