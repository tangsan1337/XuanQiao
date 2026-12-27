# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import pytest
from xuanqiao import undefined
from xuanqiao.internal import mentions


@pytest.mark.parametrize(
    ("function_input", "expected_output"),
    [
        ((True, True, True, True), {"parse": ["everyone", "users", "roles"], "replied_user": True}),
        ((False, False, False, False), {"parse": []}),
        ((undefined.UNDEFINED, undefined.UNDEFINED, undefined.UNDEFINED, undefined.UNDEFINED), {"parse": []}),
        ((undefined.UNDEFINED, True, True, True), {"parse": ["roles", "users"], "replied_user": True}),
        ((False, False, [123], [456]), {"parse": [], "users": ["123"], "roles": ["456"]}),
        (
            (True, True, [123, "123", 987], ["213", "456", 456]),
            {"parse": ["everyone"], "users": ["123", "987"], "roles": ["213", "456"], "replied_user": True},
        ),
    ],
)
def test_generate_allowed_mentions(function_input, expected_output):
    returned = mentions.generate_allowed_mentions(*function_input)
    for k, v in expected_output.items():
        if isinstance(v, list):
            returned[k] = sorted(v)
    for k, v in expected_output.items():
        if isinstance(v, list):
            expected_output[k] = sorted(expected_output[k])
    assert returned == expected_output
