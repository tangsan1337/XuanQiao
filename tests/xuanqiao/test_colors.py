# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import math
import pytest
from xuanqiao import colors

tuple_str_happy_test_data = [
    ("1 2           3", colors.Color(66051)),
    ("0 0 0", colors.Color(0)),
    ("0.0 0.0 0.0", colors.Color(0)),
    ("0.5 0.6 0.7", colors.Color(8362418)),
    ("127 153 178", colors.Color(8362418)),
    ("255 255 255", colors.Color(16777215)),
    ("1.0 1.0 1.0", colors.Color(16777215)),
    ("(1 2      3)", colors.Color(66051)),
    ("(0 0 0)", colors.Color(0)),
    ("(0.0 0.0 0.0)", colors.Color(0)),
    ("(0.5 0.6 0.7)", colors.Color(8362418)),
    ("(127 153 178)", colors.Color(8362418)),
    ("(255 255 255)", colors.Color(16777215)),
    ("(1.0 1.0 1.0)", colors.Color(16777215)),
    ("[1 2 3]", colors.Color(66051)),
    ("[0 0 0]", colors.Color(0)),
    ("[0.0 0.0 0.0]", colors.Color(0)),
    ("[0.5 0.6 0.7]", colors.Color(8362418)),
    ("[127 153 178]", colors.Color(8362418)),
    ("[255 255 255]", colors.Color(16777215)),
    ("[1.0 1.0 1.0]", colors.Color(16777215)),
    ("{1 2 3}", colors.Color(66051)),
    ("{0 0 0}", colors.Color(0)),
    ("{0.0 0.0 0.0}", colors.Color(0)),
    ("{0.5 0.6 0.7}", colors.Color(8362418)),
    ("{127 153 178}", colors.Color(8362418)),
    ("{255 255 255}", colors.Color(16777215)),
    ("{1.0 1.0 1.0}", colors.Color(16777215)),
    ("< 1 2   3>", colors.Color(66051)),
    ("<0 0  0>", colors.Color(0)),
    ("<0.0 0.0 0.0>", colors.Color(0)),
    ("<0.5\n0.6\n\t0.7>", colors.Color(8362418)),
    ("<127 153 178>", colors.Color(8362418)),
    ("<255 255 255>", colors.Color(16777215)),
    ("<1.0 1.0 1.0>", colors.Color(16777215)),
    ("1, 2  , 3", colors.Color(66051)),
    ("0, 0, 0", colors.Color(0)),
    ("0.0, 0.0, 0.0", colors.Color(0)),
    ("0.5, 0.6, 0.7", colors.Color(8362418)),
    ("127, 153, 178", colors.Color(8362418)),
    ("255, 255, 255", colors.Color(16777215)),
    ("1.0, 1.0, 1.0", colors.Color(16777215)),
    ("(1, 2  , 3)", colors.Color(66051)),
    ("(0,0,0)", colors.Color(0)),
    ("(0.0, 0.0, 0.0)", colors.Color(0)),
    ("(0.5, 0.6, 0.7)", colors.Color(8362418)),
    ("(127, 153, 178)", colors.Color(8362418)),
    ("(255, 255, 255)", colors.Color(16777215)),
    ("(1.0, 1.0, 1.0)", colors.Color(16777215)),
    ("[1, 2, 3]", colors.Color(66051)),
    ("[0,0,0]", colors.Color(0)),
    ("[0., .0, .0]", colors.Color(0)),
    ("[.5, .6, .7]", colors.Color(8362418)),
    ("[127, 153, 178]", colors.Color(8362418)),
    ("[255, 255, 255]", colors.Color(16777215)),
    ("[1.0, 1.0, 1.0]", colors.Color(16777215)),
    ("{1, 2, 3}", colors.Color(66051)),
    ("{0, 0, 0}", colors.Color(0)),
    ("{0.0, 0.0, 0.0}", colors.Color(0)),
    ("{0.5, 0.6, 0.7}", colors.Color(8362418)),
    ("{127, 153, 178}", colors.Color(8362418)),
    ("{255, 255, 255}", colors.Color(16777215)),
    ("{1.0, 1.0, 1.0}", colors.Color(16777215)),
    ("<1, 2, 3>", colors.Color(66051)),
    ("<0, 0, 0>", colors.Color(0)),
    ("<0.0, 0.0, 0.0>", colors.Color(0)),
    ("<0.5, 0.6, 0.7>", colors.Color(8362418)),
    ("<127, 153, 178>", colors.Color(8362418)),
    ("<255, 255, 255>", colors.Color(16777215)),
    ("<1.0, 1.0, 1.0>", colors.Color(16777215)),
]
tuple_str_sad_test_data = [
    ("{}", "Expected three comma/space separated values"),
    ("[]", "Expected three comma/space separated values"),
    ("()", "Expected three comma/space separated values"),
    ("<>", "Expected three comma/space separated values"),
    ("{a, 1, 2}", "Expected digits only for red channel"),
    ("[1, b, 2]", "Expected digits only for green channel"),
    ("(1, 2, c)", "Expected digits only for blue channel"),
    ("<d, d, d>", "Expected digits only for red channel"),
    ("e, e, e", "Expected digits only for red channel"),
    ("{a 1 2}", "Expected digits only for red channel"),
    ("[1 b 2]", "Expected digits only for green channel"),
    ("(1 2 c)", "Expected digits only for blue channel"),
    ("<d d d>", "Expected digits only for red channel"),
    ("e e e", "Expected digits only for red channel"),
    ("1.0, 1.0, 3", 'Expected exactly 1 decimal point "\\." in blue channel'),
    ("1.0 2 3", 'Expected exactly 1 decimal point "\\." in green channel'),
    ("0.1 2. 0.5", "Expected green channel to be a decimal in the inclusive range of 0.0 and 1.0"),
    ("0 25600 200", "Expected 1 to 3 digits for green channel, got 5"),
    ("0 256 200", "Expected green channel to be in the inclusive range of 0 and 255, got '256'"),
    ("0.0 1.1 0.5", "Expected green channel to be in the inclusive range of 0.0 and 1.0"),
    ("10 20", "Expected three comma/space separated values"),
    ("10 20 30 40", "Expected three comma/space separated values"),
    ("0.5", "Expected three comma/space separated values"),
    ("0.5 0.5", "Expected three comma/space separated values"),
    ("0.5 0.5 0.5 0.5", "Expected three comma/space separated values"),
    ("100,,100, 100", "Expected three comma/space separated values"),
    ("100,100 100", "Expected three comma/space separated values"),
]


class TestColor:
    @pytest.mark.parametrize("i", [0, 1, 17, 273, 4369, 69905, 16777215])
    def test_Color_validates_constructor_and_passes_for_valid_values(self, i):
        assert colors.Color(i) is not None

    @pytest.mark.parametrize("i", [-1, 16777216])
    def test_Color_validates_constructor_and_fails_for_out_of_range_values(self, i):
        with pytest.raises(ValueError, match="raw_rgb must be in the exclusive range of 0 and 16777215"):
            colors.Color(i)

    @pytest.mark.parametrize("i", [0, 1, 17, 273, 4369, 69905, 16777215])
    def test_Color_from_int_passes_for_valid_values(self, i):
        assert colors.Color.from_int(i) is not None

    @pytest.mark.parametrize("i", [-1, 16777216])
    def test_Color_from_int_fails_for_out_of_range_values(self, i):
        with pytest.raises(ValueError, match="raw_rgb must be in the exclusive range of 0 and 16777215"):
            colors.Color.from_int(i)

    def test_equality_with_int(self):
        assert colors.Color(250) == 250

    def test_cast_to_int(self):
        assert int(colors.Color(250)) == 250

    @pytest.mark.parametrize(
        ("i", "string"), [(1715004, "Color(r=0x1a, g=0x2b, b=0x3c)"), (418, "Color(r=0x0, g=0x1, b=0xa2)")]
    )
    def test_Color_repr_operator(self, i, string):
        assert repr(colors.Color(i)) == string

    @pytest.mark.parametrize(("i", "string"), [(1715004, "#1A2B3C"), (418, "#0001A2")])
    def test_Color_str_operator(self, i, string):
        assert str(colors.Color(i)) == string

    @pytest.mark.parametrize(("i", "string"), [(1715004, "#1A2B3C"), (418, "#0001A2")])
    def test_Color_hex_code(self, i, string):
        assert colors.Color(i).hex_code == string

    @pytest.mark.parametrize(("i", "string"), [(1715004, "1A2B3C"), (418, "0001A2")])
    def test_Color_raw_hex_code(self, i, string):
        assert colors.Color(i).raw_hex_code == string

    @pytest.mark.parametrize(
        ("i", "expected_outcome"), [(1715004, False), (1747499, False), (0, True), (1157683, True)]
    )
    def test_Color_is_web_safe(self, i, expected_outcome):
        assert colors.Color(i).is_web_safe is expected_outcome

    @pytest.mark.parametrize(("r", "g", "b", "expected"), [(9, 24, 39, 596007), (85, 26, 255, 5577471)])
    def test_Color_from_rgb(self, r, g, b, expected):
        assert colors.Color.from_rgb(r, g, b) == expected

    def test_color_from_rgb_raises_value_error_on_invalid_red(self):
        with pytest.raises(ValueError, match="Expected red channel to be in the inclusive range of 0 and 255"):
            colors.Color.from_rgb(2457, 32, 32)

    def test_color_from_rgb_raises_value_error_on_invalid_green(self):
        with pytest.raises(ValueError, match="Expected green channel to be in the inclusive range of 0 and 255"):
            colors.Color.from_rgb(32, 2457, 32)

    def test_color_from_rgb_raises_value_error_on_invalid_blue(self):
        with pytest.raises(ValueError, match="Expected blue channel to be in the inclusive range of 0 and 255"):
            colors.Color.from_rgb(32, 32, 2457)

    @pytest.mark.parametrize(
        ("r", "g", "b", "expected"), [(9 / 255, 24 / 255, 39 / 255, 596007), (85 / 255, 26 / 255, 255 / 255, 5577471)]
    )
    def test_Color_from_rgb_float(self, r, g, b, expected):
        assert math.isclose(colors.Color.from_rgb_float(r, g, b), expected, abs_tol=1)

    def test_color_from_rgb_float_raises_value_error_on_invalid_red(self):
        with pytest.raises(ValueError, match="Expected red channel to be in the inclusive range of 0.0 and 1.0"):
            colors.Color.from_rgb_float(1.5, 0.5, 0.5)

    def test_color_from_rgb_float_raises_value_error_on_invalid_green(self):
        with pytest.raises(ValueError, match="Expected green channel to be in the inclusive range of 0.0 and 1.0"):
            colors.Color.from_rgb_float(0.5, 1.5, 0.5)

    def test_color_from_rgb_float_raises_value_error_on_invalid_blue(self):
        with pytest.raises(ValueError, match="Expected blue channel to be in the inclusive range of 0.0 and 1.0"):
            colors.Color.from_rgb_float(0.5, 0.5, 1.5)

    @pytest.mark.parametrize(("input", "r", "g", "b"), [(596007, 9, 24, 39), (5577471, 85, 26, 255)])
    def test_Color_rgb(self, input, r, g, b):
        assert colors.Color(input).rgb == (r, g, b)

    @pytest.mark.parametrize(
        ("input", "r", "g", "b"), [(596007, 9 / 255, 24 / 255, 39 / 255), (5577471, 85 / 255, 26 / 255, 255 / 255)]
    )
    def test_Color_rgb_float(self, input, r, g, b):
        assert colors.Color(input).rgb_float == (r, g, b)

    @pytest.mark.parametrize("prefix", ["0x", "0X", "#", ""])
    @pytest.mark.parametrize(
        ("expected", "string"), [(1715004, "1A2B3C"), (418, "0001A2"), (11189196, "ABC"), (43520, "0A0")]
    )
    def test_Color_from_hex_code(self, prefix, string, expected):
        actual_string = prefix + string
        assert colors.Color.from_hex_code(actual_string) == expected

    def test_Color_from_hex_code_ValueError_when_not_hex(self):
        with pytest.raises(ValueError, match="Color code must be hexadecimal"):
            colors.Color.from_hex_code("0xlmfao")

    def test_Color_from_hex_code_ValueError_when_not_6_or_3_in_size(self):
        with pytest.raises(ValueError, match="Color code is invalid length. Must be 3 or 6 digits"):
            colors.Color.from_hex_code("0x1111")

    def test_Color_from_bytes(self):
        assert colors.Color(16755455) == colors.Color.from_bytes(b"\xff\xaa\xff\x00\x00\x00\x00\x00\x00\x00", "little")

    def test_Color_to_bytes(self):
        c = colors.Color(16755455)
        b = c.to_bytes(10, "little")
        assert b == b"\xff\xaa\xff\x00\x00\x00\x00\x00\x00\x00"

    def test_Color_to_bytes_defaults_to_three_big_endian_bytes(self):
        assert colors.Color(16711850).to_bytes() == b"\xff\x00\xaa"

    def test_Color_to_bytes_with_three_bytes(self):
        c = colors.Color(16711680)
        b = c.to_bytes(3, "big")
        assert b == b"\xff\x00\x00"
        assert colors.Color.from_bytes(b, "big") == c

    @pytest.mark.parametrize(
        ("input", "expected_result"),
        [
            (colors.Color(16712986), colors.Color(16712986)),
            (16712986, colors.Color(16712986)),
            ((1.0, 0.5, 0.0), colors.Color(16744192)),
            ([255, 5, 26], colors.Color(16712986)),
            ("#1a2b3c", colors.Color(1715004)),
            ("#123", colors.Color(1122867)),
            ("0x1a2b3c", colors.Color(1715004)),
            ("0x123", colors.Color(1122867)),
            ("0X1a2b3c", colors.Color(1715004)),
            ("0X123", colors.Color(1122867)),
            ("1a2b3c", colors.Color(1715004)),
            ("123", colors.Color(1122867)),
            ((1.0, 0.0196078431372549, 0.10196078431372549), colors.Color(16712986)),
            ([1.0, 0.0196078431372549, 0.10196078431372549], colors.Color(16712986)),
            *tuple_str_happy_test_data,
        ],
    )
    def test_Color_of_happy_path(self, input, expected_result):
        result = colors.Color.of(input)
        assert result == expected_result, f"{input}"

    @pytest.mark.parametrize(
        ("input_string", "value_error_match"),
        [
            ("blah", "Could not transform 'blah' into a Color object"),
            ("0xfff1", "Color code is invalid length\\. Must be 3 or 6 digits"),
            (lambda: 22, "Could not transform <function TestColor\\.<lambda> at 0x[a-zA-Z0-9]+> into a Color object"),
            (NotImplementedError, "Could not transform <class 'NotImplementedError'> into a Color object"),
            (NotImplemented, "Could not transform NotImplemented into a Color object"),
            ((1, 1, 1, 1), "Color must be an RGB triplet if set to a tuple type"),
            ((1, "a", 1), "Could not transform \\(1, 'a', 1\\) into a Color object"),
            ((1.1, 1.0, 1.0), "Expected red channel to be in the inclusive range of 0.0 and 1.0"),
            ((1.0, 1.1, 1.0), "Expected green channel to be in the inclusive range of 0.0 and 1.0"),
            ((1.0, 1.0, 1.1), "Expected blue channel to be in the inclusive range of 0.0 and 1.0"),
            ((), "Color must be an RGB triplet if set to a tuple type"),
            ({}, "Could not transform \\{\\} into a Color object"),
            ([], "Color must be an RGB triplet if set to a list type"),
            ({1, 1, 1}, "Could not transform \\{1\\} into a Color object"),
            (set(), "Could not transform set\\(\\) into a Color object"),
            (b"1ff1ff", "Could not transform b'1ff1ff' into a Color object"),
            *tuple_str_sad_test_data,
        ],
    )
    def test_Color_of_sad_path(self, input_string, value_error_match):
        with pytest.raises(ValueError, match=value_error_match):
            colors.Color.of(input_string)

    def test_Color_of_with_multiple_args(self):
        result = colors.Color.of((255, 5, 26))
        assert result == colors.Color(16712986)

    @pytest.mark.parametrize(("input_string", "expected_color"), tuple_str_happy_test_data)
    def test_from_tuple_string_happy_path(self, input_string, expected_color):
        assert colors.Color.from_tuple_string(input_string) == expected_color

    @pytest.mark.parametrize(("input_string", "value_error_match"), tuple_str_sad_test_data)
    def test_from_tuple_string_sad_path(self, input_string, value_error_match):
        with pytest.raises(ValueError, match=value_error_match):
            colors.Color.from_tuple_string(input_string)


class TestColorGradient:
    def test_of_converts_colorish_values(self):
        gradient = colors.ColorGradient.of("#1A2B3C", 2833485)
        assert gradient.primary_color == colors.Color(1715004)
        assert isinstance(gradient.primary_color, colors.Color)
        assert gradient.secondary_color == colors.Color(2833485)
        assert isinstance(gradient.secondary_color, colors.Color)
        assert gradient.tertiary_color is None

    def test_holographic(self):
        gradient = colors.ColorGradient.holographic()
        assert gradient == colors.ColorGradient(
            primary_color=colors.Color(11127295),
            secondary_color=colors.Color(16759788),
            tertiary_color=colors.Color(16761760),
        )

    def test_of_with_all_colors(self):
        gradient = colors.ColorGradient.of((255, 5, 26), "fab", 3951966)
        assert gradient == colors.ColorGradient(
            primary_color=colors.Color(16712986),
            secondary_color=colors.Color(16755387),
            tertiary_color=colors.Color(3951966),
        )

    def test_colour_alias_properties(self):
        gradient = colors.ColorGradient.of(1715004, 2833485, 3951966)
        assert gradient.primary_colour == colors.Color(1715004)
        assert gradient.secondary_colour == colors.Color(2833485)
        assert gradient.tertiary_colour == colors.Color(3951966)

    def test_colour_alias_properties_when_not_set(self):
        gradient = colors.ColorGradient.of(1715004)
        assert gradient.secondary_colour is None
        assert gradient.tertiary_colour is None
