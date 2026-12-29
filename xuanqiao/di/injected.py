# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Core dependency injection types and descriptors."""

from __future__ import annotations

__all__: list[str] = ["Injected", "InjectedDescriptor"]
import enum
import typing

import xuanqiao.di.abc as di
import xuanqiao.di.errors as di_errors

if typing.TYPE_CHECKING:
    from collections import abc as collections
_T = typing.TypeVar("_T")


class _UndefinedEnum(enum.Enum):
    UNDEFINED = object()


UNDEFINED = _UndefinedEnum.UNDEFINED
"Singleton used internally to indicate that a value is undefined."
Undefined = typing.Literal[_UndefinedEnum.UNDEFINED]
"Union for a value which may be undefined."


class InjectedCallback:
    """Descriptor of a callback that's being used to resolve a paremeter's value."""

    __slots__ = ("callback",)

    def __init__(self, callback: di.CallbackSig[typing.Any], /) -> None:
        """Initialize the callback descriptor.

        Parameters
        ----------
        callback
            The callback to use to resolve the parameter's value.
        """
        self.callback = callback

    def resolve(self, ctx: di.Context) -> typing.Any:
        """Resolve the callback synchronously.

        !!! warning
            Unlike [InjectedCallback.resolve_async][], this method will block the
            current thread and does not support async callback dependencies.

        Parameters
        ----------
        ctx
            The context to use when resolving the callback.

        Raises
        ------
        di.SyncOnlyError
            If the callback or any of its callback dependencies are async.
        di.MissingDependencyError
            If any of the callback's type dependencies aren't implemented by
            the context's client.
        """
        callback = ctx.injection_client.get_callback_override(self.callback) or self.callback
        cached = ctx.get_cached_result(callback, default=UNDEFINED)
        if cached is UNDEFINED:
            result = ctx.injection_client.call_with_ctx(ctx, callback)
            ctx.cache_result(callback, result)
            return result
        return cached

    def resolve_async(self, ctx: di.Context) -> collections.Coroutine[typing.Any, typing.Any, typing.Any]:
        """Asynchronously resolve the callback.

        Parameters
        ----------
        ctx
            The context to use when resolving the callback.

        Raises
        ------
        di.MissingDependencyError
            If any of the callback's type dependencies aren't implemented by
            the context's client.
        """
        callback = ctx.injection_client.get_callback_override(self.callback) or self.callback
        cached = ctx.get_cached_result(callback, default=UNDEFINED)
        if cached is UNDEFINED:
            result = ctx.injection_client.call_with_ctx_async(ctx, callback)
            ctx.cache_result(callback, result)
            return result
        return typing.cast("collections.Coroutine[typing.Any, typing.Any, typing.Any]", cached)


class InjectedType:
    """Descriptor of a type that a parameter's value is being resolved to."""

    __slots__ = ("default", "repr_type", "types")

    def __init__(
        self,
        repr_type: typing.Any,
        types: collections.Sequence[type[typing.Any]],
        /,
        *,
        default: typing.Any | Undefined = UNDEFINED,
    ) -> None:
        """Initialize the type descriptor.

        Parameters
        ----------
        base_type
            The type to resolve to.
        default
            The default value to use if the type can't be resolved.

            Without a default, any attempts to resolve a type that isn't implemented
            by the linked client will lead to [di.MissingDependencyError][].
        """
        self.default = default
        self.repr_type = repr_type
        self.types = types

    def resolve(self, ctx: di.Context) -> typing.Any:
        """Resolve the type.

        Parameters
        ----------
        ctx
            The context to use when resolving the type.

        Returns
        -------
        typing.Any
            The resolved type.
        """
        for cls in self.types:
            if (result := ctx.get_type_dependency(cls, default=UNDEFINED)) is not UNDEFINED:
                return result
        if self.default is not UNDEFINED:
            return self.default
        msg = f"Couldn't resolve injected type(s) {self.repr_type} to actual value"
        raise di_errors.MissingDependencyError(msg, self.repr_type) from None


class InjectedTypes(int, enum.Enum):
    """Enum of the different types of injected values."""

    CALLBACK = enum.auto()
    "An injeted callback.\n\n    The result of the callback will be used as the value of the parameter.\n    "
    TYPE = enum.auto()
    "An injected type.\n\n    An implementation of a this type from the linked client will be injected\n    as the value of the parameter.\n    "  # noqa: E501


InjectedTuple = (
    tuple[typing.Literal[InjectedTypes.CALLBACK], InjectedCallback]
    | tuple[typing.Literal[InjectedTypes.TYPE], InjectedType]
)
"Type of the tuple used to describe an injected value."
_TypeT = type[_T]


class InjectedDescriptor(typing.Generic[_T]):
    """Descriptor used to a declare keyword-argument as requiring an injected dependency.

    This is the type returned by [di.inject][].
    """

    __slots__ = ("callback", "type")
    callback: di.CallbackSig[_T] | None
    "The callback to use to resolve the parameter's value.\n\n    If this is `None` then this is a type dependency.\n    "  # noqa: E501
    type: _TypeT[_T] | None
    "The type to use to resolve the parameter's value.\n\n    If both this and `callback` are `None`, then this is a type dependency\n    and the type will be inferred from the parameter's annotation.\n    "  # noqa: E501

    def __init__(self, *, callback: di.CallbackSig[_T] | None = None, type: _TypeT[_T] | None = None) -> None:
        """Initialise an injection default descriptor.

        !!! note
            If neither `type` or `callback` is provided, an injected type
            will be inferred from the argument's annotation.

        Parameters
        ----------
        callback
            The callback to use to resolve the dependency.

            If this callback has no type dependencies then this will still work
            without an injection context but this can be overridden using
            [di.abc.Client.set_callback_override][].
        type
            The type of the dependency to resolve.

            If a union (e.g. `typing.Union[A, B]`, `A | B`, `typing.Optional[A]`)
            is passed for `type` then each type in the union will be tried
            separately after the litarl union type is tried, allowing for resolving
            `A | B` to the value set by `set_type_dependency(B, ...)`.

            If a union has `None` as one of its types (including `Optional[T]`)
            then `None` will be passed for the parameter if none of the types could
            be resolved using the linked client.

        Raises
        ------
        ValueError
            If both `callback` and `type` are provided.
        """
        if callback is not None and type is not None:
            msg = "Only one of `callback` or `type` can be specified"
            raise ValueError(msg)
        self.callback = callback
        self.type = type

    def __getattr__(self, name: str, /) -> typing.NoReturn:
        msg = "Tried accessing a parameter that was not injected yet. Did you forget to inject dependencies?"
        raise AttributeError(msg)


Injected = typing.Annotated[_T, InjectedTypes.TYPE]
"Type alias used to declare a keyword argument as requiring an injected type.\n\nIf a union (e.g. `typing.Union[A, B]`, `A | B`, `typing.Optional[A]`)\nis passed then each type in the union will be tried separately rather than\nthe literal type, allowing for resolving `A | B` to the value set by\n`set_type_dependency(B, ...)`.\n\nIf a union has `None` as one of its types (including `Optional[T]`)\nthen `None` will be passed for the parameter if none of the types could\nbe resolved using the linked client.\n\n!!! note\n    This is a [typing.Annotated][] alias and the behaviour for nested\n    Annotated types may be found at the docs for it [typing.Annotated][].\n"  # noqa: E501
