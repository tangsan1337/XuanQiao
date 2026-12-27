# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Resolve dotted attribute paths such as ``author.username.islower()``."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("AttrGetter",)

import typing

InputValueT = typing.TypeVar("InputValueT")
ReturnValueT = typing.TypeVar("ReturnValueT")


class AttrGetter(typing.Generic[InputValueT, ReturnValueT]):
    """Callable that follows a dotted attribute/method path on an object.

    Expressions may start with ``.`` for readability, may be globally negated
    with ``!.``, and may negate an individual step with ``!``. A trailing
    ``()`` invokes the attribute as a zero-argument method.
    """

    __slots__: typing.Sequence[str] = ("invert_all", "pipeline")

    def __init__(self, attr_name: str) -> None:
        self.invert_all = False

        expression = attr_name
        if expression.startswith("!."):
            expression = expression[2:]
            self.invert_all = True
        elif expression.startswith("."):
            expression = expression[1:]

        self.pipeline: list[typing.Callable[[object], object]] = [
            self._build_step(step) for step in expression.split(".")
        ]

    @staticmethod
    def _build_step(step: str) -> typing.Callable[[object], object]:
        invert = step.startswith("!")
        name = step[1:] if invert else step

        if name.endswith("()"):
            method_name = name[:-2]

            def operation(value: object) -> object:
                return typing.cast("object", getattr(value, method_name)())
        else:

            def operation(value: object) -> object:
                return typing.cast("object", getattr(value, name))

        if invert:

            def inverted(value: object) -> object:
                return not bool(operation(value))

            return inverted

        return operation

    def __call__(self, item: InputValueT) -> ReturnValueT:
        result: object = item
        for operation in self.pipeline:
            result = operation(result)

        if self.invert_all:
            return typing.cast("ReturnValueT", not bool(result))
        return typing.cast("ReturnValueT", result)
