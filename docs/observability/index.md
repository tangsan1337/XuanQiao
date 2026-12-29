# Observability and metrics

XuanQiao includes a small in-process Prometheus-compatible metrics registry in
`xuanqiao.observability`. It has no third-party dependencies and does not start an HTTP
server on its own.

## Built-in metrics

Every `GatewayBot` and `RESTBot` owns a registry, available as `bot.metrics`. Call
`render()` to get the Prometheus text exposition format:

```python
text = bot.metrics.render()
```

`GatewayBot` shares one registry between its REST client, event manager and `LoopMonitor`;
`RESTBot` collects REST metrics only.

| Metric | Type | Labels | Meaning |
|---|---|---|---|
| `xuanqiao_rest_requests_total` | counter | `method`, `status` | HTTP responses, including retries and `429` responses |
| `xuanqiao_rest_request_duration_seconds` | histogram | `method` | Time from sending a request until response headers arrive |
| `xuanqiao_invalid_requests` | gauge | — | `401`/`403`/`429` responses in the current 10-minute window |
| `xuanqiao_gateway_events_total` | counter | `event` | Raw gateway events consumed |
| `xuanqiao_gateway_event_delay_seconds` | histogram | `event` | Time from receiving a gateway payload until `EventManager.dispatch` |
| `xuanqiao_gateway_events_late_total` | counter | `event` | Events dispatched after the late threshold (5 seconds by default) |
| `xuanqiao_event_loop_blocked_seconds` | histogram | — | Event-loop blocks detected by `LoopMonitor` (0.25 seconds by default) |

`LoopMonitor` starts with `GatewayBot.start()` and stops in `close()`. It logs a warning
with the blocking stack and calls its `on_block` callback when one is configured.
`xuanqiao_invalid_requests` is updated when an invalid response is recorded and does not
decrease by itself as old requests leave the rolling window; use
`bot.rest.invalid_request_count` for the live value. The event delay histogram measures
the time until event dispatch, not the runtime of your listeners.

The histogram buckets default to `0.005`, `0.01`, `0.025`, `0.05`, `0.1`, `0.25`, `0.5`,
`1.0`, `2.5`, `5.0` and `10.0` seconds.

## Prometheus endpoint

XuanQiao does not run a metrics server. Expose `render()` yourself, for example with
`aiohttp`:

```python
from aiohttp import web


async def handle_metrics(request: web.Request) -> web.Response:
    return web.Response(
        body=bot.metrics.render().encode("utf-8"),
        headers={"Content-Type": "text/plain; version=0.0.4; charset=utf-8"},
    )


app = web.Application()
app.router.add_get("/metrics", handle_metrics)
```

Protect the endpoint with network restrictions or authentication; do not expose it to the
public internet. A matching Prometheus scrape configuration:

```yaml
scrape_configs:
  - job_name: xuanqiao
    scrape_interval: 15s
    static_configs:
      - targets: ["127.0.0.1:9090"]
```

A complete runnable bot with a metrics endpoint and a custom counter lives in
[`examples/metrics.py`](https://github.com/tangsan1337/XuanQiao/blob/master/examples/metrics.py).

## Custom metrics

Register metrics on the bot registry and keep the returned objects:

```python
commands_total = bot.metrics.counter(
    "example_commands_total",
    "Commands handled by the example bot",
    label_names=("command",),
)
queue_size = bot.metrics.gauge("example_queue_size", "Jobs waiting in the queue")
handler_time = bot.metrics.histogram(
    "example_handler_duration_seconds",
    "Handler duration in seconds",
    label_names=("command",),
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)
```

Update them with `inc()`, `set()` and `observe()`:

```python
commands_total.inc({"command": "ping"})
queue_size.set(3)
handler_time.observe(0.12, {"command": "ping"})
```

Registering the same name and type again returns the existing metric. Registering the
same name with a different type raises `TypeError`. Label names are fixed at
registration; missing label values become empty strings. The registry is thread-safe, but
all metrics live in memory and reset when the process restarts.

Do not use unbounded values such as user IDs, guild IDs or message content as labels;
each distinct combination creates a new time series.

## Standalone monitors

`EventDelayMonitor` and `LoopMonitor` can also be used without a bot:

```python
from xuanqiao import observability

registry = observability.MetricsRegistry()
delay_monitor = observability.EventDelayMonitor(registry, threshold=2.0)
delay_monitor.record("MyEvent", 0.3)
```

## Limitations

- Metrics are process-local and in memory; nothing is persisted or pushed.
- There is no built-in Prometheus endpoint, OpenTelemetry integration or cross-shard
  aggregation. Scrape each process separately or aggregate externally.
- `render()` takes locks and becomes more expensive as the number of label combinations
  grows.
