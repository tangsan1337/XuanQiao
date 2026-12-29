# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Signature inspection and dependency resolution visitor."""

from __future__ import annotations

__all__: list[str] = ["Callback", "ParameterVisitor"]
import abc
import inspect
import types
import typing

import xuanqiao.di.injected as di_injected

if typing.TYPE_CHECKING:
    from collections import abc as collections
_UnionTypes = frozenset((typing.Union, types.UnionType))


def _is_injected_descriptor(value: object) -> typing.TypeGuard[di_injected.InjectedDescriptor[typing.Any]]:
    return isinstance(value, di_injected.InjectedDescriptor)


class Node(abc.ABC):
    """Represents a node which may hold parameter injection information."""

    __slots__ = ()

    @abc.abstractmethod
    def accept(self, visitor: ParameterVisitor, /) -> di_injected.InjectedTuple | None: ...


class Annotation(Node):
    """Node which represent's a parameter's type-hint."""

    __slots__ = ("_callback", "_name", "_raw_annotation")

    def __init__(self, callback: Callback, name: str, /) -> None:
        self._callback = callback
        self._name = name
        self._raw_annotation = callback.parameters[name].annotation

    @property
    def callback(self) -> Callback:
        return self._callback

    @property
    def name(self) -> str:
        return self._name

    def accept(self, visitor: ParameterVisitor, /) -> di_injected.InjectedTuple | None:
        return visitor.visit_annotation(self)


class Callback:
    """Represents a callback being scanned for DI."""

    __slots__ = ("_callback", "_resolved", "_signature")

    def __init__(self, callback: collections.Callable[..., typing.Any], /) -> None:
        self._callback: collections.Callable[..., typing.Any] = callback
        self._resolved = False
        try:
            self._signature: inspect.Signature | None = inspect.signature(callback)
        except ValueError:
            self._signature = None

    @property
    def parameters(self) -> collections.Mapping[str, inspect.Parameter]:
        return self._signature.parameters if self._signature else {}

    def accept(self, visitor: ParameterVisitor, /) -> dict[str, di_injected.InjectedTuple]:
        return visitor.visit_callback(self)

    def resolve_annotation(self, name: str, /) -> typing.Any | di_injected.Undefined:
        if self._signature is None:
            return di_injected.UNDEFINED
        parameter = self._signature.parameters[name]
        if parameter.annotation is inspect.Parameter.empty:
            return di_injected.UNDEFINED
        if not self._resolved and isinstance(parameter.annotation, str):
            self._signature = inspect.signature(self._callback, eval_str=True)
            self._resolved = True
            return self.resolve_annotation(name)
        return parameter.annotation


class Default(Node):
    """Node which represent a parameter's default value."""

    __slots__ = ("_callback", "_default", "_name")

    def __init__(self, callback: Callback, name: str, /) -> None:
        self._callback = callback
        self._default = callback.parameters[name].default
        self._name = name

    @property
    def callback(self) -> Callback:
        return self._callback

    @property
    def default(self) -> typing.Any:
        return self._default

    @property
    def is_empty(self) -> bool:
        return self._default is inspect.Parameter.empty

    @property
    def name(self) -> str:
        return self._name

    def accept(self, visitor: ParameterVisitor, /) -> di_injected.InjectedTuple | None:
        return visitor.visit_default(self)


class ParameterVisitor:
    """Visitor class for parsing a callback for injected parameters."""

    __slots__ = ()
    _NODES: typing.ClassVar[list[collections.Callable[[Callback, str], Node]]] = [Default, Annotation]

    def _parse_type(
        self, type_: typing.Any, *, default: typing.Any | di_injected.Undefined = di_injected.UNDEFINED
    ) -> di_injected.InjectedTuple:
        if typing.get_origin(type_) not in _UnionTypes:
            return (di_injected.InjectedTypes.TYPE, di_injected.InjectedType(type_, [type_], default=default))
        sub_types = list(typing.get_args(type_))
        try:
            sub_types.remove(type(None))
        except ValueError:
            return (di_injected.InjectedTypes.TYPE, di_injected.InjectedType(type_, sub_types, default=default))
        default = None if default is di_injected.UNDEFINED else default
        return (di_injected.InjectedTypes.TYPE, di_injected.InjectedType(type_, sub_types, default=default))

    def _annotation_to_type(
        self, value: typing.Any, /, default: typing.Any | di_injected.Undefined = di_injected.UNDEFINED
    ) -> di_injected.InjectedTuple:
        if typing.get_origin(value) is typing.Annotated:
            args = typing.get_args(value)
            value = args[0]
        return self._parse_type(value, default=default)

    def visit_annotation(self, annotation: Annotation, /) -> di_injected.InjectedTuple | None:
        value = annotation.callback.resolve_annotation(annotation.name)
        default = annotation.callback.parameters[annotation.name].default
        if default is inspect.Parameter.empty:
            default = di_injected.UNDEFINED
        if typing.get_origin(value) is not typing.Annotated:
            return None
        args = typing.get_args(value)
        if di_injected.InjectedTypes.TYPE in args:
            return self._annotation_to_type(args[0], default=default)
        raw_arg: object
        for raw_arg in args:
            if not _is_injected_descriptor(raw_arg):
                continue
            if raw_arg.callback:
                return (di_injected.InjectedTypes.CALLBACK, di_injected.InjectedCallback(raw_arg.callback))
            if raw_arg.type:
                return self._parse_type(raw_arg.type, default=default)
            return self._annotation_to_type(args[0], default=default)
        return None

    def visit_callback(self, callback: Callback, /) -> dict[str, di_injected.InjectedTuple]:
        results: dict[str, di_injected.InjectedTuple] = {}
        for name, value in callback.parameters.items():
            for node in self._NODES:
                result = node(callback, name).accept(self)
                if not result:
                    continue
                if value.kind is value.POSITIONAL_ONLY:
                    msg = "Injected positional only arguments are not supported"
                    raise ValueError(msg)
                results[name] = result
                break
        return results

    def visit_default(self, value: Default, /) -> di_injected.InjectedTuple | None:
        raw_default: object = value.default
        if value.is_empty or not _is_injected_descriptor(raw_default):
            return None
        descriptor = raw_default
        if descriptor.callback is not None:
            return (di_injected.InjectedTypes.CALLBACK, di_injected.InjectedCallback(descriptor.callback))
        if descriptor.type is not None:
            return self._parse_type(descriptor.type)
        if (annotation := value.callback.resolve_annotation(value.name)) is di_injected.UNDEFINED:
            msg = f"Could not resolve type for parameter {value.name!r} with no annotation"
            raise ValueError(msg)
        return self._annotation_to_type(annotation)
