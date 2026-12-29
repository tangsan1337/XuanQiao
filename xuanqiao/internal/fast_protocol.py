# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Fast structural protocol checks based on a cached attribute list."""

# mypy: disable-error-code="misc"

from __future__ import annotations

__all__: typing.Sequence[str] = ("FastProtocolChecking",)

import abc
import collections.abc
import typing

_Protocol: object = NotImplemented
_EXCLUDED_ATTRIBUTES = typing.cast("collections.abc.Collection[str]", getattr(typing, "EXCLUDED_ATTRIBUTES", ()))
_IGNORED_ATTRS: frozenset[str] = frozenset(_EXCLUDED_ATTRIBUTES) | {"__qualname__", "__slots__"}
_abc_instancecheck = abc.ABCMeta.__instancecheck__
_abc_subclasscheck = abc.ABCMeta.__subclasscheck__


def _check_if_ignored(name: str) -> bool:
    return name.startswith("_abc_") or name in _IGNORED_ATTRS


class _FastProtocolChecking(type(typing.Protocol)):
    """Metaclass collecting protocol attributes and checking them cheaply."""

    _attributes_: tuple[str, ...] = ()

    def __new__(mcls, cls_name: str, bases: tuple[type, ...], namespace: dict[str, object]) -> _FastProtocolChecking:
        global _Protocol  # noqa: PLW0603 - tests and callers rely on module state

        if _Protocol is NotImplemented:
            if cls_name != "FastProtocolChecking":
                msg = "First instance of _FastProtocolChecking must be FastProtocolChecking"
                raise TypeError(msg)

            namespace["_attributes_"] = ()
            created = super().__new__(mcls, cls_name, bases, namespace)
            _Protocol = created
            return typing.cast("_FastProtocolChecking", created)

        protocol_base = typing.cast("type[object]", _Protocol)
        is_fast_protocol = protocol_base in bases
        if is_fast_protocol:
            attributes: set[str] = {name for name in namespace if not _check_if_ignored(name)}
            raw_annotations = namespace.get("__annotations__")
            if isinstance(raw_annotations, collections.abc.Mapping):
                annotations_map = typing.cast("collections.abc.Mapping[object, object]", raw_annotations)
                for annotation in annotations_map:
                    if isinstance(annotation, str) and not _check_if_ignored(annotation):
                        attributes.add(annotation)

            for base in bases:
                if base in (typing.Protocol, protocol_base):
                    continue

                if protocol_base not in base.__bases__:
                    msg = f"FastProtocolChecking can only inherit from other fast checking protocols, got {base!r}"
                    raise TypeError(msg)

                attributes.update(base._attributes_)  # type: ignore[attr-defined]

            namespace["_attributes_"] = tuple(attributes)

        created = super().__new__(mcls, cls_name, bases, namespace)
        if is_fast_protocol and not bool(typing.cast("object", getattr(created, "_is_protocol", False))):
            msg = "FastProtocolChecking can only be used with protocols"
            raise TypeError(msg)

        return typing.cast("_FastProtocolChecking", created)

    def __subclasscheck__(cls, other: type) -> bool:
        return _abc_subclasscheck(typing.cast("abc.ABCMeta", cls), other)

    def __instancecheck__(cls, other: object) -> bool:
        if not bool(typing.cast("object", getattr(cls, "_is_protocol", False))):
            return bool(super().__instancecheck__(other))

        if _abc_instancecheck(typing.cast("abc.ABCMeta", cls), other):
            return True

        return all(hasattr(other, attribute) for attribute in cls._attributes_)


@typing.runtime_checkable
class FastProtocolChecking(typing.Protocol, metaclass=_FastProtocolChecking):
    """Protocol base that checks cached attribute names instead of ABC hooks."""

    __slots__: typing.Sequence[str] = ()

    def __init_subclass__(cls, *args: object, **kwargs: object) -> None:
        should_overwrite = "__subclasshook__" not in cls.__dict__
        super().__init_subclass__(*args, **kwargs)

        if not should_overwrite:
            return

        def _subclass_hook(other: type[object]) -> bool:
            for attribute in cls._attributes_:
                if attribute not in other.__dict__:
                    return typing.cast("bool", NotImplemented)
            return True

        setattr(cls, "__subclasshook__", _subclass_hook)  # noqa: B010
