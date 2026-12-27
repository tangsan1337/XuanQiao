# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: internal.__init__."""

from __future__ import annotations

from .deprecation import warn_deprecate
from .version import CURRENT_VERSION
from .version import Version

__all__ = ("CURRENT_VERSION", "Version", "warn_deprecate")
