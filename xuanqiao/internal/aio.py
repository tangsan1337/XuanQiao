# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Asyncio helpers for task coordination and loop lifecycle."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("all_of", "completed_future", "destroy_loop", "first_completed", "get_or_make_loop")

import asyncio
import sys
import typing
import warnings

if typing.TYPE_CHECKING:
    import logging

T_co = typing.TypeVar("T_co", covariant=True)
T_inv = typing.TypeVar("T_inv")


def completed_future(result: T_inv | None = None, /) -> asyncio.Future[T_inv | None]:
    """Return a future already completed with ``result`` on the running loop."""
    future: asyncio.Future[T_inv | None] = asyncio.get_running_loop().create_future()
    future.set_result(result)
    return future


async def first_completed(*aws: typing.Awaitable[object]) -> None:
    """Wait for the first awaitable to finish and cancel all remaining ones."""
    futures = tuple(asyncio.ensure_future(awaitable) for awaitable in aws)
    completed = asyncio.as_completed(futures)

    try:
        await next(completed)
    except asyncio.CancelledError:
        msg = "first_completed gatherer cancelled"
        raise asyncio.CancelledError(msg) from None
    finally:
        for future in futures:
            if not future.done() and not future.cancelled():
                future.cancel()
        # Retrieve results (and exceptions) from every future. Otherwise, an exception in a
        # task that completed at the same time as the first one is reported later as
        # "Task exception was never retrieved".
        await asyncio.gather(*futures, return_exceptions=True)


async def all_of(*aws: typing.Awaitable[T_co]) -> typing.Sequence[T_co]:
    """Await all awaitables, cancelling them together on failure or cancellation."""
    futures = tuple(asyncio.ensure_future(awaitable) for awaitable in aws)
    gatherer = asyncio.gather(*futures)

    try:
        return typing.cast("typing.Sequence[T_co]", await gatherer)
    except asyncio.CancelledError:
        msg = "all_of gatherer cancelled"
        raise asyncio.CancelledError(msg) from None
    finally:
        for future in futures:
            if not future.done() and not future.cancelled():
                future.cancel()
                try:
                    await future
                except asyncio.CancelledError:
                    pass

        gatherer.cancel()
        try:
            await gatherer
        except asyncio.CancelledError:
            pass


def get_or_make_loop(
    *, loop_factory: typing.Callable[[], asyncio.AbstractEventLoop] | None = None
) -> asyncio.AbstractEventLoop:
    """Return a usable event loop, creating and installing one if necessary."""
    if loop_factory is not None and sys.version_info < (3, 12):
        msg = "'loop_factory' requires Python 3.12 or newer"
        raise RuntimeError(msg)

    loop: asyncio.AbstractEventLoop | None = None
    try:
        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always", DeprecationWarning)
            loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = None
    else:
        if loop_factory is not None and caught_warnings:
            loop.close()

        if not loop.is_closed():
            return loop

    new_loop = loop_factory() if loop_factory is not None else asyncio.new_event_loop()
    asyncio.set_event_loop(new_loop)
    return new_loop


async def _cancel_tasks(coros: typing.Iterator[typing.Awaitable[object]]) -> None:
    await asyncio.gather(*coros)


def destroy_loop(loop: asyncio.AbstractEventLoop, logger: logging.Logger) -> None:
    """Cancel remaining tasks, shut down executors/asyncgens and close ``loop``."""

    async def murder(future: asyncio.Future[object]) -> None:
        try:
            logger.debug("killing %s", future)
            future.cancel()
            await future
        except asyncio.CancelledError:
            pass
        except Exception as ex:  # noqa: BLE001 - report arbitrary task failures
            loop.call_exception_handler(
                {
                    "message": "Future raised unexpected exception after requesting cancellation",
                    "exception": ex,
                    "future": future,
                }
            )

    remaining_tasks = tuple(task for task in asyncio.all_tasks(loop) if not task.done())

    if remaining_tasks:
        logger.warning("terminating %s remaining tasks forcefully", len(remaining_tasks))
        loop.run_until_complete(_cancel_tasks(murder(task) for task in remaining_tasks))
    else:
        logger.debug("No remaining tasks exist, good job!")

    logger.debug("shutting down default executor")
    try:
        loop.run_until_complete(loop.shutdown_default_executor())
    except NotImplementedError:
        pass

    logger.debug("shutting down asyncgens")
    loop.run_until_complete(loop.shutdown_asyncgens())

    logger.debug("closing event loop")
    loop.close()
    asyncio.set_event_loop(None)
