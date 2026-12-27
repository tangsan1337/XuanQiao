# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import warnings
import mock
import pytest
from xuanqiao import _about as xuanqiao_about
from xuanqiao.internal import deprecation


class TestWarnDeprecated:
    def test_when_not_past_removal(self):
        with mock.patch.object(xuanqiao_about, "__version__", "2.0.1"):
            with mock.patch.object(warnings, "warn") as warn:
                deprecation.warn_deprecated(
                    "testing", removal_version="2.0.2", additional_info="Some info!", stack_level=100
                )
        warn.assert_called_once_with(
            "'testing' is deprecated and will be removed in `2.0.2`. Some info!",
            category=DeprecationWarning,
            stacklevel=100,
        )

    def test_when_past_removal(self):
        with mock.patch.object(xuanqiao_about, "__version__", "2.0.2"):
            with pytest.raises(DeprecationWarning):
                deprecation.warn_deprecated("testing", removal_version="2.0.2", additional_info="Some info!")
