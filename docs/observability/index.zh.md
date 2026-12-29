# 可观测性与指标

XuanQiao 在 `xuanqiao.observability` 中内置了一个小型、兼容 Prometheus 的进程内指标
注册表。它没有第三方依赖，也不会自行启动 HTTP 服务器。

## 内置指标

每个 `GatewayBot` 和 `RESTBot` 都拥有一个注册表，可通过 `bot.metrics` 访问。调用
`render()` 可获取 Prometheus 文本格式：

```python
text = bot.metrics.render()
```

`GatewayBot` 的 REST 客户端、事件管理器和 `LoopMonitor` 共享同一个注册表；
`RESTBot` 只收集 REST 指标。

| 指标 | 类型 | 标签 | 含义 |
|---|---|---|---|
| `xuanqiao_rest_requests_total` | counter | `method`, `status` | HTTP 响应数，包括重试和 `429` 响应 |
| `xuanqiao_rest_request_duration_seconds` | histogram | `method` | 从发送请求到收到响应头的耗时 |
| `xuanqiao_invalid_requests` | gauge | — | 当前 10 分钟窗口内的 `401`/`403`/`429` 响应数 |
| `xuanqiao_gateway_events_total` | counter | `event` | 已消费的原始网关事件数 |
| `xuanqiao_gateway_event_delay_seconds` | histogram | `event` | 从收到网关 payload 到调用 `EventManager.dispatch` 的延迟 |
| `xuanqiao_gateway_events_late_total` | counter | `event` | 超过延迟阈值后才分发的事件数（默认 5 秒） |
| `xuanqiao_event_loop_blocked_seconds` | histogram | — | `LoopMonitor` 检测到的事件循环阻塞时长（默认阈值 0.25 秒） |

`LoopMonitor` 随 `GatewayBot.start()` 启动，并在 `close()` 时停止。检测到阻塞时，它会
记录包含阻塞代码堆栈的 warning，并在配置了 `on_block` 回调时调用它。
`xuanqiao_invalid_requests` 只在记录到无效响应时更新，不会随着旧请求离开滚动窗口而
自动减少；实时值请使用 `bot.rest.invalid_request_count`。事件延迟直方图衡量的是直到
事件分发的耗时，而不是监听器的执行时间。

直方图默认分桶边界为 `0.005`、`0.01`、`0.025`、`0.05`、`0.1`、`0.25`、`0.5`、`1.0`、
`2.5`、`5.0` 和 `10.0` 秒。

## Prometheus endpoint

XuanQiao 不会运行指标服务器。你需要自行暴露 `render()`，例如使用 `aiohttp`：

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

请通过网络限制或鉴权保护该 endpoint，不要将其暴露到公网。对应的 Prometheus 抓取配置：

```yaml
scrape_configs:
  - job_name: xuanqiao
    scrape_interval: 15s
    static_configs:
      - targets: ["127.0.0.1:9090"]
```

带指标 endpoint 和自定义计数器的完整可运行示例见
[`examples/metrics.py`](https://github.com/tangsan1337/XuanQiao/blob/master/examples/metrics.py)。

## 自定义指标

在机器人注册表上注册指标，并保存返回的对象：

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

通过 `inc()`、`set()` 和 `observe()` 更新：

```python
commands_total.inc({"command": "ping"})
queue_size.set(3)
handler_time.observe(0.12, {"command": "ping"})
```

使用相同名称和类型再次注册会返回已有指标。使用相同名称但不同类型注册会抛出
`TypeError`。标签名在注册时固定；缺失的标签值会变成空字符串。注册表是线程安全的，
但所有指标都只保存在内存中，进程重启后会重置。

不要将用户 ID、服务器 ID 或消息内容等无界值用作标签；每种不同的组合都会创建一个新
的时间序列。

## 独立监控器

`EventDelayMonitor` 和 `LoopMonitor` 也可以在没有机器人的情况下使用：

```python
from xuanqiao import observability

registry = observability.MetricsRegistry()
delay_monitor = observability.EventDelayMonitor(registry, threshold=2.0)
delay_monitor.record("MyEvent", 0.3)
```

## 限制

- 指标仅存在于进程内存中，不会持久化或推送。
- 没有内置的 Prometheus endpoint、OpenTelemetry 集成或跨分片聚合。请分别抓取每个
  进程，或在外部进行聚合。
- `render()` 会获取锁，标签组合数量越多开销越大。
