# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import pytest
from xuanqiao import iterators
from tests.xuanqiao import xuanqiao_test_helpers


class TestLazyIterator:
    @pytest.fixture
    def lazy_iterator(self):
        return xuanqiao_test_helpers.mock_class_namespace(iterators.LazyIterator)()

    def test_asynchronous_only(self, lazy_iterator):
        with pytest.raises(TypeError, match="is async-only, did you mean 'async for' or `anext`?"):
            next(lazy_iterator)

    @pytest.mark.asyncio
    async def test_flatten(self):
        iterator = iterators.FlatLazyIterator([[123, 321, 4352, 123], [], [12343123, 4234432], [543123123]])
        assert await iterator.flatten() == [123, 321, 4352, 123, 12343123, 4234432, 543123123]
