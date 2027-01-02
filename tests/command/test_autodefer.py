# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations

import asyncio
import gc
import logging
import typing as t

import mock
import pytest

import xuanqiao
from xuanqiao import command as cmd
from xuanqiao import di
from xuanqiao.command.context import base as context_base


class _StubClient:
    def __init__(self, *, is_rest: bool) -> None:
        self.is_rest = is_rest
        self.injector = di.Client()


class _StubCommand:
    def __init__(self, name: str = "test") -> None:
        self.name = name


def _make_context(*, is_rest: bool) -> tuple[cmd.Context[t.Any], mock.Mock]:
    interaction = mock.Mock()
    interaction.create_initial_response = mock.AsyncMock()
    context = cmd.Context[t.Any](_StubClient(is_rest=is_rest), _StubCommand(), interaction)
    return context, interaction


def _patch_autodefer_sleep():
    real_sleep = asyncio.sleep

    async def fake_sleep(delay: float, *args: t.Any, **kwargs: t.Any) -> None:
        if delay == 2:
            delay = 0
        await real_sleep(delay, *args, **kwargs)

    return mock.patch.object(asyncio, "sleep", new=fake_sleep)


@pytest.mark.asyncio
async def test_autodefer_swallows_expired_interaction_error(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG, logger=context_base.logger.name)
    context, interaction = _make_context(is_rest=False)
    interaction.create_initial_response.side_effect = xuanqiao.NotFoundError(
        "https://discord.test/interactions", {}, b"", "Unknown interaction", code=10062
    )

    loop = asyncio.get_running_loop()
    handled: list[dict[str, t.Any]] = []
    previous_handler = loop.get_exception_handler()
    loop.set_exception_handler(lambda _loop, context: handled.append(context))
    try:
        with _patch_autodefer_sleep():
            context.start_autodefer(cmd.AutodeferMode.ON)
            task = context._autodefer_task
            assert task is not None
            await task

        assert task.done()
        assert not task.cancelled()
        assert task.exception() is None
        assert context._autodefer_task is None
        assert not context.issued_response
        assert "Interaction expired before autodefer" in caplog.text
        assert not handled

        response = await context.create_response()
        assert isinstance(response, cmd.InteractionResponse)
    finally:
        loop.set_exception_handler(previous_handler)


@pytest.mark.asyncio
async def test_autodefer_swallows_http_and_unexpected_errors(caplog: pytest.LogCaptureFixture) -> None:
    for error, expected_log in (
        (xuanqiao.HTTPError("boom"), "Failed to autodefer command"),
        (RuntimeError("boom"), "Unexpected error while autodeferring command"),
    ):
        caplog.clear()
        context, interaction = _make_context(is_rest=False)
        interaction.create_initial_response.side_effect = error

        with _patch_autodefer_sleep():
            context.start_autodefer(cmd.AutodeferMode.ON)
            task = context._autodefer_task
            assert task is not None
            await task

        assert task.exception() is None
        assert context._autodefer_task is None
        assert expected_log in caplog.text
        assert await context.create_response() is not None


@pytest.mark.asyncio
async def test_autodefer_success_allows_followup_create_response() -> None:
    context, interaction = _make_context(is_rest=False)

    with _patch_autodefer_sleep():
        context.start_autodefer(cmd.AutodeferMode.EPHEMERAL)
        task = context._autodefer_task
        assert task is not None
        await task

    assert task.done()
    assert not task.cancelled()
    assert task.exception() is None
    interaction.create_initial_response.assert_awaited_once_with(
        xuanqiao.ResponseType.DEFERRED_MESSAGE_CREATE, flags=xuanqiao.MessageFlag.EPHEMERAL
    )
    assert context.issued_response
    assert len(context.responses) == 1
    assert context._autodefer_task is None

    response = await context.create_response()
    assert isinstance(response, cmd.InteractionResponse)
    assert list(context.responses) == [context.responses[0], response]


@pytest.mark.asyncio
async def test_autodefer_success_in_rest_mode() -> None:
    context, _ = _make_context(is_rest=True)

    with _patch_autodefer_sleep():
        context.start_autodefer(cmd.AutodeferMode.ON)
        task = context._autodefer_task
        assert task is not None
        await task

    assert task.exception() is None
    assert context.issued_response
    assert isinstance(context.resp_builder.result(), xuanqiao.impl.InteractionDeferredBuilder)
    assert context._autodefer_task is None
    assert await context.create_response() is not None


@pytest.mark.asyncio
async def test_create_response_cancels_running_autodefer_task() -> None:
    context, interaction = _make_context(is_rest=False)
    context.start_autodefer(cmd.AutodeferMode.ON)
    task = context._autodefer_task
    assert task is not None

    response = await context.create_response()

    assert isinstance(response, cmd.InteractionResponse)
    assert task.cancelled()
    assert context._autodefer_task is None
    interaction.create_initial_response.assert_not_awaited()
    gc.collect()
