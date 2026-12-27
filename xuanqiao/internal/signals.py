# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Graceful handling of process termination signals."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("handle_interrupts",)

import contextlib
import logging
import signal
import threading
import traceback
import typing

from xuanqiao import errors
from xuanqiao.internal import ux

if typing.TYPE_CHECKING:
    import asyncio
    import types

    _SignalHandlerT = typing.Callable[[int, types.FrameType | None], None]
    _StoredHandlerT = typing.Callable[[int, types.FrameType | None], object] | int | None

_INTERRUPT_SIGNALS: tuple[str, ...] = ("SIGINT", "SIGTERM")
_LOGGER: typing.Final[logging.Logger] = logging.getLogger("xuanqiao.signals")


def _raise_interrupt(signum: int) -> typing.NoReturn:
    signame = signal.strsignal(signum)
    assert signame is not None
    raise errors.XuanQiaoInterrupt(signum, signame)


def _interrupt_handler(loop: asyncio.AbstractEventLoop) -> _SignalHandlerT:
    loop_thread_id = threading.get_native_id()

    def handler(signum: int, frame: types.FrameType | None) -> None:
        if _LOGGER.isEnabledFor(ux.TRACE):
            _LOGGER.log(
                ux.TRACE,
                "interrupt %s occurred on thread %s, process on thread %s will be notified shortly\n"
                "Stacktrace for developer sanity:\n%s",
                signum,
                threading.get_native_id(),
                loop_thread_id,
                "".join(traceback.format_stack(frame)),
            )

        loop.call_soon_threadsafe(_raise_interrupt, signum)

    return handler


@contextlib.contextmanager
def handle_interrupts(
    loop: asyncio.AbstractEventLoop, *, propagate_interrupts: bool, enabled: bool | None
) -> typing.Generator[None, None, None]:
    """Install temporary SIGINT/SIGTERM handlers that notify ``loop``."""
    if enabled is None:
        enabled = threading.current_thread() is threading.main_thread()

    if not enabled:
        yield
        return

    interrupt_handler = _interrupt_handler(loop)
    original_handlers: dict[int, _StoredHandlerT] = {}

    for sig_name in _INTERRUPT_SIGNALS:
        try:
            signum = getattr(signal, sig_name)
        except AttributeError:
            _LOGGER.log(ux.TRACE, "signal %s is not implemented on your platform; skipping", sig_name)
        else:
            original_handlers[signum] = signal.getsignal(signum)
            signal.signal(signum, interrupt_handler)

    try:
        yield
    except errors.XuanQiaoInterrupt:
        if propagate_interrupts:
            raise
    finally:
        for signum, previous in original_handlers.items():
            signal.signal(signum, previous)
