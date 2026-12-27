# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Dependency injection contexts for resolving and overriding dependencies."""

from __future__ import annotations

__all__: list[str] = ["BasicContext", "CachingContext", "Context", "OverridingContext"]
import enum
import typing

import typing_extensions

from . import abc as di

if typing.TYPE_CHECKING:
    from typing import Self
_T = typing.TypeVar("_T")
_DefaultT = typing.TypeVar("_DefaultT")


class _NoValueEnum(enum.Enum):
    VALUE = object()


_NO_VALUE: typing.Literal[_NoValueEnum.VALUE] = _NoValueEnum.VALUE
_NoValue = typing.Literal[_NoValueEnum.VALUE]


class Context(di.Context):
    """Basic implementation of [di.abc.Context][] without caching."""

    __slots__ = ("_client",)

    def __init__(self, client: di.Client, /) -> None:
        """Initialise an injection context.

        Parameters
        ----------
        client
            The injection client this context is bound to.
        """
        self._client = client

    @property
    def injection_client(self) -> di.Client:
        return self._client

    @typing.overload
    def get_type_dependency(self, type_: type[_T], /) -> _T: ...

    @typing.overload
    def get_type_dependency(self, type_: type[_T], /, *, default: _DefaultT) -> _T | _DefaultT: ...

    def get_type_dependency(self, type_: type[_T], /, *, default: _DefaultT | _NoValue = _NO_VALUE) -> _T | _DefaultT:
        if type_ is di.Context:
            return typing.cast("_T | _DefaultT", self)
        result = self._client.get_type_dependency(type_, default=default)
        if result is _NO_VALUE:
            raise KeyError
        return result


class CachingContext(Context):
    """Basic implementation of [di.abc.Context][] with callback result caching."""

    __slots__ = ("_result_cache",)

    def __init__(self, client: di.Client, /) -> None:
        """Initialise a caching injection context.

        Parameters
        ----------
        client
            The injection client this context is bound to.
        """
        super().__init__(client)
        self._result_cache: dict[di.CallbackSig[typing.Any], typing.Any] = {}

    def cache_result(self, callback: di.CallbackSig[_T], value: _T, /) -> None:
        self._result_cache[callback] = value

    @typing.overload
    def get_cached_result(self, callback: di.CallbackSig[_T], /) -> _T: ...

    @typing.overload
    def get_cached_result(self, callback: di.CallbackSig[_T], /, *, default: _DefaultT) -> _T | _DefaultT: ...

    def get_cached_result(
        self, callback: di.CallbackSig[_T], /, *, default: _DefaultT | _NoValue = _NO_VALUE
    ) -> _T | _DefaultT:
        result = self._result_cache.get(callback, default)
        if result is _NO_VALUE:
            raise KeyError
        return typing.cast("_T | _DefaultT", result)


class OverridingContext(di.Context):
    """Context which exists to override an existing context with special-cased type-dependencies.

    Examples
    --------
    ```py
    def other_callback(value: di.Inject[Type]) -> None: ...


    def callback(ctx: di.Inject[di.abc.Context]) -> None:
        ctx = di.OverridingContext(ctx).set_type_dependency(Type, value)

        ctx.call_with_di(other_callback)
    ```

    ```py
    client = di.abc.Client().set_type_dependency(Type, value)
    ctx = di.OverridingContext.from_client(client).set_type_dependency(
        OtherType, value
    )
    ```
    """

    __slots__ = ("_context", "_overrides")

    def __init__(self, context: di.Context, /) -> None:
        """Initialise an overriding context.

        While this is designed to wrap an existing context,
        [OverridingContext.from_client][di.OverridingContext.from_client] can
        be used to create this from an di client.

        Parameters
        ----------
        context
            The context to wrap.
        """
        self._context = context
        self._overrides: dict[type[typing.Any], typing.Any] = {}

    @classmethod
    def from_client(cls, client: di.Client, /) -> Self:
        """Create an overriding context from an injection client.

        This will wrap the context returned by [Client.make_context][di.abc.Client.make_context].

        Parameters
        ----------
        client
            The di client to make an overriding context for.

        Returns
        -------
        OverridingContext
            The created overriding context.
        """
        return cls(client.make_context())

    @property
    def injection_client(self) -> di.Client:
        return self._context.injection_client

    @typing.overload
    def get_cached_result(self, callback: di.CallbackSig[_T], /) -> _T: ...

    @typing.overload
    def get_cached_result(self, callback: di.CallbackSig[_T], /, *, default: _DefaultT) -> _T | _DefaultT: ...

    def get_cached_result(
        self, callback: di.CallbackSig[_T], /, *, default: _DefaultT | _NoValue = _NO_VALUE
    ) -> _T | _DefaultT:
        value = self._context.get_cached_result(callback, default=default)
        if value is _NO_VALUE:
            raise KeyError
        return value

    def cache_result(self, callback: di.CallbackSig[_T], value: _T, /) -> None:
        self._context.cache_result(callback, value)

    @typing.overload
    def get_type_dependency(self, type_: type[_T], /) -> _T: ...

    @typing.overload
    def get_type_dependency(self, type_: type[_T], /, *, default: _DefaultT) -> _T | _DefaultT: ...

    def get_type_dependency(self, type_: type[_T], /, *, default: _DefaultT | _NoValue = _NO_VALUE) -> _T | _DefaultT:
        value = self._overrides.get(type_, default)
        if value is default:
            value = self._context.get_type_dependency(type_, default=default)
        if value is _NO_VALUE:
            raise KeyError
        return typing.cast("_T | _DefaultT", value)

    def set_type_dependency(self, type_: type[_T], value: _T, /) -> Self:
        """Add a context specific type dependency.

        Parameters
        ----------
        type_
            The type of the dependency to add an implementation for.
        value
            The value of the dependency.

        Returns
        -------
        Self
            The context to allow chaining.
        """
        self._overrides[type_] = value
        return self


@typing_extensions.deprecated("Use Context or CachingContext")
class BasicContext(CachingContext):
    """Deprecated alias of [di.CachingContext][].

    !!! warning "deprecated"
        This is deprecated as of `v0.3.0`.
        use [di.Context][] or [di.CachingContext][].
        [di.OverridingContext][] should be used as a replacement for the
        undocumented type special casing.
    """

    __slots__ = ("_special_case_types",)

    def __init__(self, client: di.Client, /) -> None:
        super().__init__(client)
        self._special_case_types: dict[type[typing.Any], typing.Any] = {}

    @typing.overload
    def get_type_dependency(self, type_: type[_T], /) -> _T: ...

    @typing.overload
    def get_type_dependency(self, type_: type[_T], /, *, default: _DefaultT) -> _T | _DefaultT: ...

    def get_type_dependency(self, type_: type[_T], /, *, default: _DefaultT | _NoValue = _NO_VALUE) -> _T | _DefaultT:
        value = self._special_case_types.get(type_, default)
        if value is default:
            value = super().get_type_dependency(type_, default=default)
        if value is _NO_VALUE:
            raise KeyError
        return typing.cast("_T | _DefaultT", value)

    @typing_extensions.deprecated("Use ContextOverride")
    def _set_type_special_case(self, type_: type[_T], value: _T, /) -> Self:
        if not self._special_case_types:
            self._special_case_types = {}
        self._special_case_types[type_] = value
        return self

    @typing_extensions.deprecated("Use ContextOverride")
    def _remove_type_special_case(self, type_: type[typing.Any], /) -> Self:
        if not self._special_case_types:
            raise KeyError(type_)
        del self._special_case_types[type_]
        return self
