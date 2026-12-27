# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import contextlib
import signal
import mock
import pytest
from xuanqiao import errors
from xuanqiao.internal import signals


def test__raise_interrupt():
    with mock.patch.object(signal, "strsignal"):
        with pytest.raises(errors.XuanQiaoInterrupt):
            signals._raise_interrupt(1)


@pytest.mark.parametrize("trace", [True, False])
def test__interrupt_handler(trace):
    loop = mock.Mock()
    with mock.patch.object(signals, "_LOGGER", new=mock.Mock(isEnabledFor=mock.Mock(return_value=trace))):
        handler = signals._interrupt_handler(loop)
        handler(1, None)
    loop.call_soon_threadsafe.assert_called_once_with(signals._raise_interrupt, 1)


class TestHandleInterrupt:
    def test_behaviour(self):
        loop = object()
        stack = contextlib.ExitStack()
        register_signal_handler = stack.enter_context(mock.patch.object(signal, "signal"))
        interrupt_handler = stack.enter_context(mock.patch.object(signals, "_interrupt_handler"))
        stack.enter_context(mock.patch.object(signal, "SIGINT", new=2, create=True))
        stack.enter_context(mock.patch.object(signal, "SIGTERM", new=15, create=True))
        stack.enter_context(mock.patch.object(signals, "_INTERRUPT_SIGNALS", ("SIGINT", "SIGTERM", "UNIMPLEMENTED")))
        with stack:
            with signals.handle_interrupts(loop, propagate_interrupts=True, enabled=True):
                interrupt_handler.assert_called_once_with(loop)
                assert register_signal_handler.call_count == 2
                register_signal_handler.assert_has_calls(
                    [mock.call(2, interrupt_handler.return_value), mock.call(15, interrupt_handler.return_value)]
                )
                register_signal_handler.reset_mock()
        assert register_signal_handler.call_count == 2
        register_signal_handler.assert_has_calls(
            [mock.call(2, signal.default_int_handler), mock.call(15, signal.SIG_DFL)]
        )

    def test_when_disabled(self):
        with mock.patch.object(signal, "signal") as register_signal_handler:
            with signals.handle_interrupts(mock.Mock(), enabled=False, propagate_interrupts=True):
                register_signal_handler.assert_not_called()
        register_signal_handler.assert_not_called()

    def test_when_propagate_interrupt(self):
        with mock.patch.object(signal, "signal"):
            with pytest.raises(errors.XuanQiaoInterrupt):
                with signals.handle_interrupts(mock.Mock(), enabled=True, propagate_interrupts=True):
                    raise errors.XuanQiaoInterrupt(1, "t")

    def test_when_not_propagate_interrupt(self):
        with mock.patch.object(signal, "signal"):
            with signals.handle_interrupts(mock.Mock(), enabled=True, propagate_interrupts=False):
                raise errors.XuanQiaoInterrupt(1, "t")
