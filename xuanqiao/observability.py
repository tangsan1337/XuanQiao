# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Observability helpers: Prometheus metrics, loop watchdog and event delay tracking.

This module has no third-party dependencies. Metrics are stored in a small
in-process registry that renders the Prometheus text exposition format via
[`MetricsRegistry.render`][].
"""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "EVENT_RECEIVED_AT",
    "Counter",
    "EventDelayMonitor",
    "Gauge",
    "Histogram",
    "LoopBlock",
    "LoopMonitor",
    "MetricsRegistry",
    "event_received",
    "monotonic",
)

import asyncio
import bisect
import contextvars
import dataclasses
import logging
import sys
import threading
import time
import traceback
import typing

if typing.TYPE_CHECKING:
    import types
    from collections.abc import Callable
    from collections.abc import Mapping
    from collections.abc import Sequence

_LOGGER: typing.Final[logging.Logger] = logging.getLogger("xuanqiao.observability")
_LABEL_KEY = tuple[tuple[str, str], ...]
_DEFAULT_BUCKETS: typing.Final[tuple[float, ...]] = (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)

monotonic = time.monotonic
"""Monotonic clock used by the timing helpers."""

EVENT_RECEIVED_AT: contextvars.ContextVar[float | None] = contextvars.ContextVar(
    "xuanqiao_event_received_at", default=None
)
"""Context variable holding the receive timestamp of a gateway payload."""


class _EventReceived:
    """Context manager marking the current gateway payload as received now."""

    __slots__ = ("_token",)

    def __init__(self) -> None:
        self._token: contextvars.Token[float | None] | None = None

    def __enter__(self) -> None:
        self._token = EVENT_RECEIVED_AT.set(monotonic())

    def __exit__(self, exc_type: object, exc_value: object, exc_tb: object) -> None:
        token = self._token
        if token is not None:
            EVENT_RECEIVED_AT.reset(token)
            self._token = None


def event_received() -> _EventReceived:
    """Mark the current gateway payload as received now for delay tracking."""
    return _EventReceived()


def _escape_label_value(value: str) -> str:
    return value.replace("\\", "\\\\").replace("\n", "\\n").replace('"', '\\"')


def _format_labels(labels: _LABEL_KEY, extra: tuple[str, str] | None = None) -> str:
    parts = [f'{name}="{_escape_label_value(value)}"' for name, value in labels]
    if extra is not None:
        parts.append(f'{extra[0]}="{_escape_label_value(extra[1])}"')
    if not parts:
        return ""
    return "{" + ",".join(parts) + "}"


def _label_key(label_names: tuple[str, ...], labels: Mapping[str, str] | None) -> _LABEL_KEY:
    if labels is None:
        return tuple((name, "") for name in label_names)
    length = len(label_names)
    if length == 1:
        name = label_names[0]
        return ((name, str(labels.get(name, ""))),)
    if length == 2:
        first, second = label_names
        return ((first, str(labels.get(first, ""))), (second, str(labels.get(second, ""))))
    return tuple((name, str(labels.get(name, ""))) for name in label_names)


class _Metric:
    __slots__ = ("_help", "_label_names", "_lock", "_name")

    def __init__(self, name: str, help_text: str, label_names: tuple[str, ...]) -> None:
        self._name = name
        self._help = help_text
        self._label_names = label_names
        self._lock = threading.Lock()

    @property
    def name(self) -> str:
        return self._name

    @property
    def label_names(self) -> tuple[str, ...]:
        return self._label_names

    def _header(self, metric_type: str) -> list[str]:
        return [f"# HELP {self._name} {self._help}", f"# TYPE {self._name} {metric_type}"]

    def render(self) -> str:
        raise NotImplementedError


class Counter(_Metric):
    """A monotonically increasing Prometheus counter."""

    __slots__ = ("_values",)

    def __init__(self, name: str, help_text: str, label_names: tuple[str, ...] = ()) -> None:
        super().__init__(name, help_text, label_names)
        self._values: dict[_LABEL_KEY, float] = {}

    def inc(self, labels: Mapping[str, str] | None = None, amount: float = 1.0) -> None:
        """Increment the counter by ``amount`` for the given labels."""
        key = _label_key(self._label_names, labels)
        with self._lock:
            self._values[key] = self._values.get(key, 0.0) + amount

    def inc_key(self, key: _LABEL_KEY, amount: float = 1.0) -> None:
        """Increment the counter using a precomputed label key."""
        with self._lock:
            self._values[key] = self._values.get(key, 0.0) + amount

    def value(self, labels: Mapping[str, str] | None = None) -> float:
        """Return the current value for the given labels."""
        key = _label_key(self._label_names, labels)
        with self._lock:
            return self._values.get(key, 0.0)

    def render(self) -> str:
        with self._lock:
            items = sorted(self._values.items())
        lines = self._header("counter")
        lines.extend(f"{self._name}{_format_labels(key)} {value}" for key, value in items)
        if not items:
            lines.append(f"{self._name}{_format_labels(_label_key(self._label_names, None))} 0.0")
        return "\n".join(lines)


class Gauge(_Metric):
    """A Prometheus gauge."""

    __slots__ = ("_values",)

    def __init__(self, name: str, help_text: str, label_names: tuple[str, ...] = ()) -> None:
        super().__init__(name, help_text, label_names)
        self._values: dict[_LABEL_KEY, float] = {}

    def set(self, value: float, labels: Mapping[str, str] | None = None) -> None:
        """Set the gauge to ``value`` for the given labels."""
        key = _label_key(self._label_names, labels)
        with self._lock:
            self._values[key] = value

    def value(self, labels: Mapping[str, str] | None = None) -> float:
        """Return the current value for the given labels."""
        key = _label_key(self._label_names, labels)
        with self._lock:
            return self._values.get(key, 0.0)

    def render(self) -> str:
        with self._lock:
            items = sorted(self._values.items())
        lines = self._header("gauge")
        lines.extend(f"{self._name}{_format_labels(key)} {value}" for key, value in items)
        return "\n".join(lines)


@dataclasses.dataclass(slots=True)
class _HistogramState:
    buckets: list[int]
    count: int = 0
    total: float = 0.0


class Histogram(_Metric):
    """A Prometheus histogram with configurable buckets."""

    __slots__ = ("_buckets", "_states")

    def __init__(
        self, name: str, help_text: str, label_names: tuple[str, ...] = (), buckets: Sequence[float] = _DEFAULT_BUCKETS
    ) -> None:
        super().__init__(name, help_text, label_names)
        self._buckets = tuple(sorted(buckets))
        self._states: dict[_LABEL_KEY, _HistogramState] = {}

    def observe(self, value: float, labels: Mapping[str, str] | None = None) -> None:
        """Record an observation for the given labels."""
        self.observe_key(value, _label_key(self._label_names, labels))

    def observe_key(self, value: float, key: _LABEL_KEY) -> None:
        """Record an observation using a precomputed label key."""
        with self._lock:
            state = self._states.get(key)
            if state is None:
                state = _HistogramState(buckets=[0] * len(self._buckets))
                self._states[key] = state

            state.count += 1
            state.total += value
            index = bisect.bisect_left(self._buckets, value)
            if index < len(self._buckets):
                state.buckets[index] += 1

    def render(self) -> str:
        with self._lock:
            items = sorted((key, state) for key, state in self._states.items())
        lines = self._header("histogram")
        for key, state in items:
            cumulative = 0
            for boundary, bucket_count in zip(self._buckets, state.buckets, strict=True):
                cumulative += bucket_count
                lines.append(f"{self._name}_bucket{_format_labels(key, ('le', str(boundary)))} {cumulative}")
            lines.append(f"{self._name}_bucket{_format_labels(key, ('le', '+Inf'))} {state.count}")
            lines.append(f"{self._name}_sum{_format_labels(key)} {state.total}")
            lines.append(f"{self._name}_count{_format_labels(key)} {state.count}")
        return "\n".join(lines)


class MetricsRegistry:
    """A small in-process Prometheus-compatible metrics registry."""

    __slots__ = ("_lock", "_metrics")

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._metrics: dict[str, _Metric] = {}

    def counter(self, name: str, help_text: str, label_names: Sequence[str] = ()) -> Counter:
        """Create or return a counter registered under ``name``."""
        return typing.cast("Counter", self._get_or_create(name, Counter(name, help_text, tuple(label_names))))

    def gauge(self, name: str, help_text: str, label_names: Sequence[str] = ()) -> Gauge:
        """Create or return a gauge registered under ``name``."""
        return typing.cast("Gauge", self._get_or_create(name, Gauge(name, help_text, tuple(label_names))))

    def histogram(
        self, name: str, help_text: str, label_names: Sequence[str] = (), buckets: Sequence[float] = _DEFAULT_BUCKETS
    ) -> Histogram:
        """Create or return a histogram registered under ``name``."""
        return typing.cast(
            "Histogram", self._get_or_create(name, Histogram(name, help_text, tuple(label_names), buckets))
        )

    def _get_or_create(self, name: str, metric: _Metric) -> _Metric:
        with self._lock:
            existing = self._metrics.get(name)
            if existing is not None:
                if type(existing) is not type(metric):
                    msg = f"Metric {name!r} is already registered with a different type"
                    raise TypeError(msg)
                return existing
            self._metrics[name] = metric
            return metric

    def render(self) -> str:
        """Render all metrics in Prometheus text exposition format."""
        with self._lock:
            metrics = sorted(self._metrics.values(), key=lambda metric: metric.name)
        if not metrics:
            return ""
        return "\n".join(metric.render() for metric in metrics) + "\n"


@dataclasses.dataclass(frozen=True, slots=True)
class LoopBlock:
    """Information about a detected event-loop blockage."""

    duration: float
    stack: str


class LoopMonitor:
    """Detect event-loop blocks from a watchdog thread and capture the blocking stack."""

    __slots__ = (
        "_blocked_histogram",
        "_check_interval",
        "_last_beat",
        "_logger",
        "_loop_thread_id",
        "_metrics",
        "_on_block",
        "_stop",
        "_task",
        "_thread",
        "_threshold",
    )

    def __init__(
        self,
        *,
        threshold: float = 0.25,
        metrics: MetricsRegistry | None = None,
        logger: logging.Logger | None = None,
        on_block: Callable[[LoopBlock], None] | None = None,
    ) -> None:
        self._threshold = threshold
        self._check_interval = min(max(threshold / 2, 0.01), 0.1)
        self._metrics = metrics
        self._logger = logger or _LOGGER
        self._on_block = on_block
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._task: asyncio.Task[None] | None = None
        self._loop_thread_id: int | None = None
        self._last_beat = 0.0
        self._blocked_histogram = (
            metrics.histogram(
                "xuanqiao_event_loop_blocked_seconds", "Duration of detected event loop blocks in seconds"
            )
            if metrics is not None
            else None
        )

    @property
    def threshold(self) -> float:
        return self._threshold

    def start(self) -> None:
        """Start the watchdog and the event-loop heartbeat task."""
        if self._thread is not None and self._thread.is_alive():
            return

        loop = asyncio.get_running_loop()
        self._loop_thread_id = threading.get_ident()
        self._last_beat = monotonic()
        self._stop = threading.Event()
        self._task = loop.create_task(self._heartbeat(), name="xuanqiao loop monitor heartbeat")
        self._thread = threading.Thread(target=self._watch, name="xuanqiao-loop-monitor", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the watchdog and heartbeat task."""
        self._stop.set()
        if self._task is not None:
            self._task.cancel()
            self._task = None
        if self._thread is not None:
            self._thread.join(timeout=self._check_interval * 4)
            self._thread = None

    async def _heartbeat(self) -> None:
        while not self._stop.is_set():
            self._last_beat = monotonic()
            await asyncio.sleep(self._check_interval)

    def _capture_stack(self) -> str:
        if self._loop_thread_id is None:
            return ""
        attribute_name = "_current_frames"
        current_frames = typing.cast("typing.Callable[[], dict[int, types.FrameType]]", getattr(sys, attribute_name))
        frame = current_frames().get(self._loop_thread_id)
        if frame is None:
            return ""
        return "".join(traceback.format_stack(frame))

    def _watch(self) -> None:
        while not self._stop.wait(self._check_interval):
            duration = monotonic() - self._last_beat
            if duration <= self._threshold:
                continue

            self._last_beat = monotonic()
            stack = self._capture_stack()
            block = LoopBlock(duration=duration, stack=stack)
            if self._blocked_histogram is not None:
                self._blocked_histogram.observe(duration)
            self._logger.warning("event loop blocked for %.3fs\n%s", duration, stack)
            if self._on_block is not None:
                self._on_block(block)

    async def __aenter__(self) -> typing.Self:
        self.start()
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None:
        self.stop()


class EventDelayMonitor:
    """Record gateway event dispatch delays and warn when events are late."""

    __slots__ = ("_histogram", "_label_keys", "_late_counter", "_logger", "_threshold")

    def __init__(
        self, metrics: MetricsRegistry | None = None, *, threshold: float = 5.0, logger: logging.Logger | None = None
    ) -> None:
        self._threshold = threshold
        self._logger = logger or _LOGGER
        self._label_keys: dict[str, _LABEL_KEY] = {}
        self._histogram = (
            metrics.histogram(
                "xuanqiao_gateway_event_delay_seconds",
                "Time between receiving a gateway payload and dispatching its event",
                label_names=("event",),
            )
            if metrics is not None
            else None
        )
        self._late_counter = (
            metrics.counter(
                "xuanqiao_gateway_events_late_total",
                "Number of gateway events dispatched after the late threshold",
                label_names=("event",),
            )
            if metrics is not None
            else None
        )

    @property
    def threshold(self) -> float:
        return self._threshold

    def record(self, event_name: str, delay: float) -> None:
        """Record the dispatch delay for an event."""
        histogram = self._histogram
        if histogram is None and delay <= self._threshold:
            return
        key = self._label_keys.get(event_name)
        if key is None:
            key = (("event", event_name),)
            self._label_keys[event_name] = key
        if histogram is not None:
            histogram.observe_key(delay, key)
        if delay > self._threshold:
            if self._late_counter is not None:
                self._late_counter.inc_key(key)
            self._logger.warning(
                "gateway event %s was dispatched %.3fs after it was received (threshold %.1fs)",
                event_name,
                delay,
                self._threshold,
            )
