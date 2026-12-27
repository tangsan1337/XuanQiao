# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
from xuanqiao import permissions


class TestPermissions:
    def test_all_permissions(self):
        all_perms = permissions.Permissions.all_permissions()
        assert isinstance(all_perms, permissions.Permissions)
        assert all_perms == 8866461766385663
