# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Poll models."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("Poll", "PollAnswer", "PollAnswerCount", "PollLayoutType", "PollMedia", "PollResult")

import copy
import enum
import typing

if typing.TYPE_CHECKING:
    import datetime
    from typing import Self

    from xuanqiao._typing_facade import emojis


class _PollModel:
    """Shared unhashable value behaviour for poll models."""

    __slots__: typing.Sequence[str] = ()
    __hash__ = None  # type: ignore[assignment]

    def __eq__(self, other: object) -> bool:
        if other.__class__ is not self.__class__:
            return False
        return all(
            typing.cast("object", getattr(self, name)) == typing.cast("object", getattr(other, name))
            for name in self.__slots__
        )

    def __copy__(self) -> Self:
        clone = type(self).__new__(type(self))
        for name in self.__slots__:
            setattr(clone, name, getattr(self, name))
        return clone

    def __deepcopy__(self, memo: dict[int, object]) -> Self:
        clone = type(self).__new__(type(self))
        memo[id(self)] = clone
        for name in self.__slots__:
            setattr(clone, name, copy.deepcopy(getattr(self, name), memo))
        return clone


class PollMedia(_PollModel):
    """Text and optional emoji backing a poll question or answer."""

    __slots__: typing.Sequence[str] = ("emoji", "text")

    def __init__(self, *, text: str | None = None, emoji: emojis.Emoji | None = None) -> None:
        self.text = text
        self.emoji = emoji

    def __repr__(self) -> str:
        return f"PollMedia(text={self.text!r}, emoji={self.emoji!r})"


class PollAnswer(_PollModel):
    """One answer option in a poll."""

    __slots__: typing.Sequence[str] = ("answer_id", "poll_media")

    def __init__(self, *, answer_id: int, poll_media: PollMedia) -> None:
        self.answer_id = answer_id
        self.poll_media = poll_media

    def __repr__(self) -> str:
        return f"PollAnswer(answer_id={self.answer_id!r}, poll_media={self.poll_media!r})"


class PollAnswerCount(_PollModel):
    """Vote count for one answer."""

    __slots__: typing.Sequence[str] = ("count", "id", "me_voted")

    def __init__(self, *, id: int, count: int, me_voted: bool) -> None:
        self.id = id
        self.count = count
        self.me_voted = me_voted

    def __repr__(self) -> str:
        return f"PollAnswerCount(id={self.id!r}, count={self.count!r}, me_voted={self.me_voted!r})"


class PollResult(_PollModel):
    """Poll result summary."""

    __slots__: typing.Sequence[str] = ("answer_counts", "is_finalized")

    def __init__(self, *, is_finalized: bool, answer_counts: typing.Sequence[PollAnswerCount]) -> None:
        self.is_finalized = is_finalized
        self.answer_counts = answer_counts

    def __repr__(self) -> str:
        return f"PollResult(is_finalized={self.is_finalized!r}, answer_counts={self.answer_counts!r})"


class PollLayoutType(enum.IntEnum):
    """Layout used to render a poll."""

    DEFAULT = 1

    def __str__(self) -> str:
        return self.name


class Poll(_PollModel):
    """An existing poll attached to a message."""

    __slots__: typing.Sequence[str] = ("allow_multiselect", "answers", "expiry", "layout_type", "question", "results")

    def __init__(
        self,
        *,
        question: PollMedia,
        answers: typing.Sequence[PollAnswer],
        expiry: datetime.datetime | None,
        allow_multiselect: bool,
        layout_type: PollLayoutType,
        results: PollResult | None,
    ) -> None:
        self.question = question
        self.answers = answers
        self.expiry = expiry
        self.allow_multiselect = allow_multiselect
        self.layout_type = layout_type
        self.results = results

    def __repr__(self) -> str:
        return (
            f"Poll(question={self.question!r}, answers={self.answers!r}, "
            f"expiry={self.expiry!r}, allow_multiselect={self.allow_multiselect!r}, "
            f"layout_type={self.layout_type!r}, results={self.results!r})"
        )
