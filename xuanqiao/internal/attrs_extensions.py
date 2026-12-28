# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Cached copy helpers for attrs-backed models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "copy_attrs",
    "deep_copy_attrs",
    "invalidate_deep_copy_cache",
    "invalidate_shallow_copy_cache",
    "with_copy",
)

import copy as std_copy
import logging
import typing

import attrs

if typing.TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import MutableMapping

ModelT = typing.TypeVar("ModelT", bound=attrs.AttrsInstance)


SKIP_DEEP_COPY: typing.Final[str] = "skip_deep_copy"

_DEEP_COPIERS: dict[type[object], Callable[[object, MutableMapping[int, object]], None]] = {}
_SHALLOW_COPIERS: dict[type[object], Callable[[object], object]] = {}
_LOGGER = logging.getLogger("xuanqiao.models")


def invalidate_shallow_copy_cache() -> None:
    """Clear all cached shallow copy functions."""
    _LOGGER.debug("Invalidating attr extensions shallow copy cache")
    _SHALLOW_COPIERS.clear()


def invalidate_deep_copy_cache() -> None:
    """Clear all cached deep copy functions."""
    _LOGGER.debug("Invalidating attr extensions deep copy cache")
    _DEEP_COPIERS.clear()


def get_fields_definition(
    cls: type[attrs.AttrsInstance],
) -> tuple[typing.Sequence[tuple[attrs.Attribute[object], str]], typing.Sequence[attrs.Attribute[object]]]:
    """Split attrs fields into initializer fields and non-init fields."""
    init_fields: list[tuple[attrs.Attribute[object], str]] = []
    non_init_fields: list[attrs.Attribute[object]] = []

    for field in attrs.fields(cls):
        if field.init:
            keyword = field.name.removeprefix("_")
            init_fields.append((field, keyword))
        else:
            non_init_fields.append(field)

    return init_fields, non_init_fields


def generate_shallow_copier(cls: type[ModelT]) -> Callable[[ModelT], ModelT]:
    """Create a shallow copier for an attrs model."""
    field_names = tuple(field.name for field in attrs.fields(cls))
    if not field_names:
        return lambda _: object.__new__(cls)

    if all(name.isidentifier() for name in field_names):
        if cls.__setattr__ is object.__setattr__:
            assignments = [f"    result.{name} = model.{name}" for name in field_names]
        else:
            assignments = [f"    object.__setattr__(result, {name!r}, model.{name})" for name in field_names]
        lines = [
            "def copy_model(model, cls=cls):",
            "    result = object.__new__(cls)",
            *assignments,
            "    return result",
        ]
        namespace: dict[str, object] = {}
        exec("\n".join(lines), {"cls": cls, "object": object}, namespace)  # noqa: S102
        return typing.cast("Callable[[ModelT], ModelT]", namespace["copy_model"])

    def copy_model(model: ModelT) -> ModelT:
        result = object.__new__(cls)
        for name in field_names:
            object.__setattr__(result, name, getattr(model, name))
        return result

    return copy_model


def get_or_generate_shallow_copier(cls: type[ModelT]) -> Callable[[ModelT], ModelT]:
    """Return the cached shallow copier for ``cls``, generating it on demand."""
    key = typing.cast("type[object]", cls)
    try:
        copier = _SHALLOW_COPIERS[key]
    except KeyError:
        generated = generate_shallow_copier(cls)
        _SHALLOW_COPIERS[key] = typing.cast("Callable[[object], object]", generated)
        return generated
    return typing.cast("Callable[[ModelT], ModelT]", copier)


def copy_attrs(model: ModelT) -> ModelT:
    """Return a shallow copy of an attrs model."""
    return get_or_generate_shallow_copier(type(model))(model)


def _deep_copy_fields(cls: type[attrs.AttrsInstance]) -> tuple[attrs.Attribute[object], ...]:
    init_fields, non_init_fields = get_fields_definition(cls)
    return tuple(field for field, _ in init_fields) + tuple(non_init_fields)


def generate_deep_copier(cls: type[ModelT]) -> Callable[[ModelT, MutableMapping[int, object]], None]:
    """Create a function that deep-copies all mutable fields of an attrs model."""
    fields = _deep_copy_fields(cls)
    copyable_fields = tuple(field for field in fields if not field.metadata.get(SKIP_DEEP_COPY))

    if not copyable_fields:

        def _no_fields(model: ModelT, memo: MutableMapping[int, object]) -> None:
            del model, memo

        return _no_fields

    def deep_copy_model(model: ModelT, memo: MutableMapping[int, object]) -> None:
        for field in copyable_fields:
            value = getattr(model, field.name)
            value_id = id(value)
            if value_id in memo:
                setattr(model, field.name, memo[value_id])
            else:
                setattr(model, field.name, std_copy.deepcopy(value, typing.cast("dict[int, object]", memo)))

    return deep_copy_model


def get_or_generate_deep_copier(cls: type[ModelT]) -> Callable[[ModelT, MutableMapping[int, object]], None]:
    """Return the cached deep copier for ``cls``, generating it on demand."""
    key = typing.cast("type[object]", cls)
    try:
        copier = _DEEP_COPIERS[key]
    except KeyError:
        generated = generate_deep_copier(cls)
        _DEEP_COPIERS[key] = typing.cast("Callable[[object, MutableMapping[int, object]], None]", generated)
        return generated
    return typing.cast("Callable[[ModelT, MutableMapping[int, object]], None]", copier)


def deep_copy_attrs(model: ModelT, memo: MutableMapping[int, object] | None = None) -> ModelT:
    """Deep-copy an attrs model, skipping fields marked ``skip_deep_copy``."""
    if memo is None:
        memo = {}

    new_object = std_copy.copy(model)
    memo[id(model)] = new_object
    get_or_generate_deep_copier(type(model))(new_object, memo)
    return new_object


def with_copy(cls: type[ModelT]) -> type[ModelT]:
    """Attach shallow and deep copy implementations to an attrs class."""
    setattr(cls, "__copy__", copy_attrs)  # noqa: B010
    setattr(cls, "__deepcopy__", deep_copy_attrs)  # noqa: B010
    return cls
