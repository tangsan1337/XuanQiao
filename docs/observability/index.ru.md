# Наблюдаемость и метрики

XuanQiao включает небольшой встроенный реестр метрик с поддержкой формата Prometheus в
`xuanqiao.observability`. У него нет сторонних зависимостей, и он не запускает
HTTP-сервер самостоятельно.

## Встроенные метрики

У каждого `GatewayBot` и `RESTBot` есть реестр, доступный как `bot.metrics`. Вызови
`render()`, чтобы получить текст в формате Prometheus:

```python
text = bot.metrics.render()
```

`GatewayBot` использует один реестр для REST-клиента, event manager и `LoopMonitor`;
`RESTBot` собирает только REST-метрики.

| Метрика | Тип | Метки | Значение |
|---|---|---|---|
| `xuanqiao_rest_requests_total` | counter | `method`, `status` | HTTP-ответы, включая повторы и ответы `429` |
| `xuanqiao_rest_request_duration_seconds` | histogram | `method` | Время от отправки запроса до получения заголовков ответа |
| `xuanqiao_invalid_requests` | gauge | — | Ответы `401`/`403`/`429` в текущем 10-минутном окне |
| `xuanqiao_gateway_events_total` | counter | `event` | Полученные raw gateway-события |
| `xuanqiao_gateway_event_delay_seconds` | histogram | `event` | Время от получения payload шлюзом до `EventManager.dispatch` |
| `xuanqiao_gateway_events_late_total` | counter | `event` | События, диспетчеризованные после порога задержки (по умолчанию 5 секунд) |
| `xuanqiao_event_loop_blocked_seconds` | histogram | — | Блокировки event loop, найденные `LoopMonitor` (по умолчанию 0.25 секунды) |

`LoopMonitor` запускается в `GatewayBot.start()` и останавливается в `close()`. При
блокировке он пишет warning со стеком блокирующего кода и вызывает callback `on_block`,
если он настроен. `xuanqiao_invalid_requests` обновляется в момент записи невалидного
ответа и не уменьшается сам по себе по мере выпадения старых запросов из скользящего
окна; для точного текущего значения используй `bot.rest.invalid_request_count`. Гистограмма
задержки событий измеряет время до диспетчеризации события, а не время выполнения твоих
обработчиков.

Границы корзин гистограмм по умолчанию: `0.005`, `0.01`, `0.025`, `0.05`, `0.1`, `0.25`,
`0.5`, `1.0`, `2.5`, `5.0` и `10.0` секунд.

## Endpoint для Prometheus

XuanQiao не запускает сервер метрик. Отдай результат `render()` сам, например через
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

Защити endpoint сетевыми ограничениями или авторизацией и не выставляй его в открытый
интернет. Пример конфигурации Prometheus:

```yaml
scrape_configs:
  - job_name: xuanqiao
    scrape_interval: 15s
    static_configs:
      - targets: ["127.0.0.1:9090"]
```

Полный запускаемый пример бота с endpoint метрик и собственной метрикой находится в
[`examples/metrics.py`](https://github.com/tangsan1337/XuanQiao/blob/master/examples/metrics.py).

## Собственные метрики

Зарегистрируй метрики в реестре бота и сохрани возвращённые объекты:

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

Обновляй их через `inc()`, `set()` и `observe()`:

```python
commands_total.inc({"command": "ping"})
queue_size.set(3)
handler_time.observe(0.12, {"command": "ping"})
```

Повторная регистрация метрики с тем же именем и типом возвращает существующий объект.
Регистрация того же имени с другим типом выбрасывает `TypeError`. Имена меток
фиксируются при регистрации; отсутствующие значения меток становятся пустыми строками.
Реестр потокобезопасен, но все метрики живут в памяти и сбрасываются при перезапуске
процесса.

Не используй в качестве меток неограниченные значения вроде ID пользователей, ID гильдий
или содержимого сообщений: каждая новая комбинация создаёт отдельный временной ряд.

## Автономные мониторы

`EventDelayMonitor` и `LoopMonitor` можно использовать и без бота:

```python
from xuanqiao import observability

registry = observability.MetricsRegistry()
delay_monitor = observability.EventDelayMonitor(registry, threshold=2.0)
delay_monitor.record("MyEvent", 0.3)
```

## Ограничения

- Метрики локальны для процесса и хранятся в памяти; ничего не сохраняется и не
  отправляется.
- Нет встроенного endpoint для Prometheus, интеграции с OpenTelemetry или агрегации между
  шардами. Скрейпь каждый процесс отдельно или агрегируй снаружи.
- `render()` берёт блокировки и становится дороже по мере роста числа комбинаций меток.
