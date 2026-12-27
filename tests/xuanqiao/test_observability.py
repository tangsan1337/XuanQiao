# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import asyncio
import threading
import time
import pytest
from xuanqiao import observability


def test_metrics_registry_render() -> None:
    registry = observability.MetricsRegistry()
    requests = registry.counter("xuanqiao_rest_requests_total", "Total REST requests", label_names=("method", "status"))
    requests.inc({"method": "GET", "status": "200"})
    requests.inc({"method": "GET", "status": "200"})
    gauge = registry.gauge("xuanqiao_invalid_requests", "Invalid requests")
    gauge.set(3.0)
    latency = registry.histogram("xuanqiao_rest_request_duration_seconds", "REST request duration", buckets=(0.1, 1.0))
    latency.observe(0.05)
    latency.observe(0.5)
    rendered = registry.render()
    assert "# TYPE xuanqiao_rest_requests_total counter" in rendered
    assert 'xuanqiao_rest_requests_total{method="GET",status="200"} 2.0' in rendered
    assert "xuanqiao_invalid_requests 3.0" in rendered
    assert 'xuanqiao_rest_request_duration_seconds_bucket{le="0.1"} 1' in rendered
    assert 'xuanqiao_rest_request_duration_seconds_bucket{le="1.0"} 2' in rendered
    assert 'xuanqiao_rest_request_duration_seconds_bucket{le="+Inf"} 2' in rendered


def test_event_delay_monitor_records_metrics() -> None:
    registry = observability.MetricsRegistry()
    monitor = observability.EventDelayMonitor(registry, threshold=0.5)
    monitor.record("MessageCreateEvent", 0.1)
    monitor.record("MessageCreateEvent", 1.0)
    rendered = registry.render()
    assert "xuanqiao_gateway_event_delay_seconds_count" in rendered
    assert "xuanqiao_gateway_events_late_total" in rendered


@pytest.mark.asyncio
async def test_loop_monitor_detects_block() -> None:
    registry = observability.MetricsRegistry()
    detected = threading.Event()
    blocks: list[observability.LoopBlock] = []

    def on_block(block: observability.LoopBlock) -> None:
        blocks.append(block)
        detected.set()

    monitor = observability.LoopMonitor(threshold=0.02, metrics=registry, on_block=on_block)
    async with monitor:
        time.sleep(0.1)
        await asyncio.sleep(0.2)
    assert detected.is_set()
    assert blocks
    assert blocks[0].duration >= 0.02
    assert "test_observability" in blocks[0].stack
    assert "xuanqiao_event_loop_blocked_seconds" in registry.render()


def test_event_received_context_manager() -> None:
    assert observability.EVENT_RECEIVED_AT.get() is None
    with observability.event_received():
        timestamp = observability.EVENT_RECEIVED_AT.get()
        assert timestamp is not None
        assert timestamp <= observability.monotonic()
    assert observability.EVENT_RECEIVED_AT.get() is None
