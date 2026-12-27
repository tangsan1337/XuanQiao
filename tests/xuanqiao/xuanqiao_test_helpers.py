# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import asyncio
import copy
import functools
import inspect
import typing
import mock

REASONABLE_QUICK_RESPONSE_TIME = 0.2
REASONABLE_TIMEOUT_AFTER = 5
_T = typing.TypeVar("_T")


def mock_class_namespace(
    klass: type[_T],
    /,
    *,
    init_: bool = True,
    slots_: typing.Optional[bool] = None,
    implement_abstract_methods_: bool = True,
    rename_impl_: bool = True,
    **namespace: typing.Any,
) -> type[_T]:
    """Get a version of a class with the provided namespace fields set as class attributes."""
    if slots_ or (slots_ is None and hasattr(klass, "__slots__")):
        namespace["__slots__"] = ()
    if init_ is False:
        namespace["__init__"] = lambda _: None
    if implement_abstract_methods_ and hasattr(klass, "__abstractmethods__"):
        for method_name in klass.__abstractmethods__:
            if method_name in namespace:
                continue
            attr = getattr(klass, method_name)
            if inspect.isdatadescriptor(attr) or inspect.isgetsetdescriptor(attr):
                namespace[method_name] = mock.Mock(__isabstractmethod__=False)
            elif inspect.iscoroutinefunction(attr):
                namespace[method_name] = mock.AsyncMock(spec_set=attr, __isabstractmethod__=False)
            else:
                namespace[method_name] = mock.Mock(spec_set=attr, __isabstractmethod__=False)
    for attribute in namespace.keys():
        assert hasattr(klass, attribute), f"invalid namespace attribute {attribute!r} provided"
    name = "Mock" + klass.__name__ if rename_impl_ else klass.__name__
    return type(name, (klass,), namespace)


def retry(max_retries):

    def decorator(func):
        assert inspect.iscoroutinefunction(func), "retry only supports coroutine functions currently"

        @functools.wraps(func)
        async def retry_wrapper(*args, **kwargs):
            ex = None
            for i in range(max_retries + 1):
                if i:
                    print("retry", i, "of", max_retries)
                try:
                    await func(*args, **kwargs)
                    return
                except AssertionError as exc:
                    ex = exc
            raise AssertionError(f"all {max_retries} retries failed") from ex

        return retry_wrapper

    return decorator


def timeout(time_period=REASONABLE_TIMEOUT_AFTER):

    def decorator(func):

        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            thrown_timeout_error = None
            try:
                async with asyncio.timeout(time_period):
                    try:
                        await func(*args, **kwargs)
                    except TimeoutError as ex:
                        thrown_timeout_error = ex
            except TimeoutError as ex:
                raise AssertionError(f"Test took too long (> {time_period}s) and thus failed.") from ex
            if thrown_timeout_error is not None:
                raise thrown_timeout_error

        return wrapper

    return decorator


class ContextManagerMock:
    enter_count = 0
    exit_count = 0

    def __enter__(self):
        self.enter_count += 1
        return self

    def __exit__(self, *args):
        self.exit_count += 1

    def assert_used_once(self):
        assert self.enter_count == 1
        assert self.exit_count == 1


class AsyncContextManagerMock:
    aenter_count = 0
    aexit_count = 0

    async def __aenter__(self):
        self.aenter_count += 1
        return self

    async def __aexit__(self, *args):
        self.aexit_count += 1

    def assert_used_once(self):
        assert self.aenter_count == 1
        assert self.aexit_count == 1


class CopyingAsyncMock(mock.AsyncMock):
    __slots__ = ()

    def __call__(self, *args, **kwargs):
        args = (copy.copy(arg) for arg in args)
        kwargs = {copy.copy(key): copy.copy(value) for key, value in kwargs.items()}
        return super().__call__(*args, **kwargs)
