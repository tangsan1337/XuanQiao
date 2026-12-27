# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import mock
from xuanqiao import voices


def test_VoiceRegion_str_operator():
    mock_region = mock.Mock(voices.VoiceRegion, id="eu or something idk")
    assert voices.VoiceRegion.__str__(mock_region) == "eu or something idk"
