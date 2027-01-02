[English](README.md) | **Русский** | [中文](README.zh.md)

# XuanQiao (玄桥)

[![PyPI](https://img.shields.io/pypi/v/xuanqiao.svg?cacheSeconds=3600&v=4)](https://pypi.org/project/xuanqiao/)
[![Python](https://img.shields.io/pypi/pyversions/xuanqiao.svg?cacheSeconds=3600&v=2)](https://pypi.org/project/xuanqiao/)
[![Docs](https://img.shields.io/badge/docs-tangsan1337.github.io%2FXuanQiao-blue.svg)](https://tangsan1337.github.io/XuanQiao/)
[![CI](https://github.com/tangsan1337/XuanQiao/actions/workflows/ci.yml/badge.svg)](https://github.com/tangsan1337/XuanQiao/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**XuanQiao** — современный строго типизированный асинхронный фреймворк Discord для
Python. Он объединяет полноценное ядро Discord, встроенную систему команд с внедрением
зависимостей (`xuanqiao.command`, `xuanqiao.di`) и голосовую подсистему, включая аудио
Opus, шифрование транспорта RTP и сквозное шифрование DAVE, в одном пакете. Сравнение с
другими библиотеками для Discord — в разделе
[сравнение библиотек](docs/compatibility/comparison.md); сводка прикладных замеров — в
разделе [Бенчмарки](#бенчмарки) ниже, полный отчёт — в [`BENCHMARKS.md`](BENCHMARKS.md).

```python
import xuanqiao as xq

bot = xq.GatewayBot("TOKEN", intents=xq.Intents.ALL_UNPRIVILEGED)


@bot.listen()
async def on_message_create(event: xq.MessageCreateEvent) -> None:
    if event.message.content == "!ping":
        await event.message.respond("pong!")


bot.run()
```

Полная документация, включая сгенерированный справочник API, доступна на
<https://tangsan1337.github.io/XuanQiao/> на
[English](https://tangsan1337.github.io/XuanQiao/),
[Русском](https://tangsan1337.github.io/XuanQiao/ru/) и
[中文](https://tangsan1337.github.io/XuanQiao/zh/).

## Автор и мейнтейнер

**XuanQiao (玄桥)** создан и поддерживается **TangSan**.

- **Автор и мейнтейнер:** TangSan
- **GitHub:** https://github.com/tangsan1337
- **Discord:** tangsan1337
- **Telegram:** [@tangsan1337](https://t.me/tangsan1337)
- **Email:** [danya.fominix@yandex.ru](mailto:danya.fominix@yandex.ru)

## Возможности

- **Полное ядро Discord** — REST, Gateway, шардинг, кэширование, лимиты запросов,
  взаимодействия, компоненты (включая Components V2), AutoMod, запланированные события,
  опросы, монетизация, подписки, звуковая панель, профили идентичности приложений (игровая
  статистика), эмодзи приложений, целевые пользователи приглашений и многое другое. См.
  [Компоненты и модальные окна](docs/components/index.md) и автономный
  [`docs/components/components_builder.html`](docs/components/components_builder.html).
- **Современная система команд** — слэш-команды, команды сообщений и пользователей; группы
  и подкоманды; типизированные опции; автодополнение; хуки; проверки; внедрение
  зависимостей; расширения и плагины. Система команд интегрирована как `xuanqiao.command`.
- **Полный голосовой стек** — Voice Gateway v8, обнаружение UDP/IP, RTP, AEAD-шифрование
  транспорта (`aead_aes256_gcm_rtpsize` и `aead_xchacha20_poly1305_rtpsize`),
  кодирование/декодирование Opus, размеренный плеер, конвейер приёма и обработка
  переподключений.
- **DAVE E2EE** — обязательное сквозное шифрование голоса от Discord. XuanQiao поставляет
  привязки к официальному C API `libdave` и бэкенд `davey` (Rust/OpenMLS) и никогда
  молча не понижает E2EE-звонок до открытого текста.
- **Строгая типизация** — Pyright `strict`, Ruff `ALL`, `py.typed`, никаких лазеек через
  `Any` в новом коде.
- **Честное покрытие** — см. [`API_COVERAGE.md`](API_COVERAGE.md) с матрицей возможностей,
  источниками и статусом тестов, а также
  [`docs/audit/official-api-audit.md`](docs/audit/official-api-audit.md) — воспроизводимое
  сравнение с официальным репозиторием документации.

## Бенчмарки

Прикладной бенчмарк XuanQiao `1.0.0` против девяти Python-библиотек для Discord:
Hikari + arc, discord.py, discord.http, Shoal, disnake, nextcord, py-cord,
interactions.py и hata. Замеры выполнены на Windows 11 / CPython 3.13 против локального
mock-сервера Discord REST + Gateway; `hata` замерялась на CPython 3.11. Значения —
медианы `ops/s`. Результаты остальных библиотек взяты из последнего полного
round-robin-прогона и повторно не перезамерялись. `XuanQiao + [speedups]` — тот же код
с официальным extra `xuanqiao[speedups]` (`orjson`, `ciso8601`, `aiohttp[speedups]`,
`zstd`).

Итоговый балл — среднее геометрическое отношений медиан `ops/s` к базовому XuanQiao по
четырём сценариям (XuanQiao = 100):

| Библиотека | Итоговый балл (XuanQiao = 100) | Бар |
|---|---:|---|
| XuanQiao + `[speedups]` | 112.0 | `████████████████████████████████████████` |
| XuanQiao | 100.0 | `████████████████████████████████████` |
| discord.py | 90.1 | `████████████████████████████████` |
| hata | 82.6 | `██████████████████████████████` |
| disnake | 69.4 | `█████████████████████████` |
| py-cord | 62.8 | `██████████████████████` |
| Hikari + arc | 55.9 | `████████████████████` |
| nextcord | 29.6 | `███████████` |
| discord.http | 27.9 | `██████████` |
| Shoal | 26.6 | `█████████` |
| interactions.py | 4.6 | `██` |

Медианы `ops/s` по сценариям:

| Библиотека | `MESSAGE_CREATE` | `GUILD_MEMBER_UPDATE` | `/bench` | REST `POST messages` |
|---|---:|---:|---:|---:|
| XuanQiao | 24 310.2 | 44 001.3 | 3 810.3 | 4 631.1 |
| XuanQiao + `[speedups]` | 28 664.8 | 57 350.2 | 3 724.8 | 4 847.7 |
| discord.py | 25 930.0 | 53 561.4 | 2 626.8 | 3 410.4 |
| hata | 28 476.3 | 53 864.0 | 2 639.8 | 2 168.8 |
| disnake | 28 296.3 | 48 474.8 | 1 980.5 | 1 615.0 |
| py-cord | 21 731.3 | 42 914.9 | 1 987.7 | 1 585.8 |
| Hikari + arc | 15 853.7 | 30 193.9 | 2 114.4 | 1 825.4 |
| nextcord | 25 449.1 | 53 876.7 | 2 686.5 | 39.6 |
| discord.http | 27 054.7 | 48 234.1 | 1 863.6 | 47.2 |
| Shoal | 20 471.3 | 28 545.7 | 2 493.6 | 64.7 |
| interactions.py | 6 856.1 | 9 287.2 | 27.2 | 48.8 |

Сценарии: 3000 событий `MESSAGE_CREATE` (5 запусков), 3000 событий
`GUILD_MEMBER_UPDATE` (5 запусков), 100 slash-команд `/bench` с HTTP-callback
(3 запуска) и 200 успешных REST-запросов `POST /channels/{id}/messages` при
concurrency 16 с периодическими `429` (3 запуска). Таймер учитывает только обработку от
первого до последнего события/команды/запроса; импорт библиотеки, логин и остановка
клиента не входят. REST-результаты сильно зависят от собственной глобальной политики
лимитов каждого клиента (~50 запросов/с у ряда библиотек), а разница между базовым
XuanQiao и `[speedups]` на `/bench` и REST находится в пределах межзапускового разброса.
Полная методика, диапазоны min–max, CPU-микробенчмарки, время импорта и ограничения — в
[`BENCHMARKS.md`](BENCHMARKS.md).

## Установка

XuanQiao опубликован на PyPI:

```bash
python -m pip install xuanqiao
```

Дополнительные наборы (extras) выбираются в той же команде:

```bash
python -m pip install "xuanqiao[speedups]"   # orjson, ciso8601, zstd, ускорения aiohttp
python -m pip install "xuanqiao[voice]"      # PyNaCl, cryptography, davey, привязки opus
python -m pip install "xuanqiao[server]"     # PyNaCl для сервера взаимодействий
python -m pip install "xuanqiao[cron]"       # croniter для cron-расписаний
python -m pip install "xuanqiao[dev]"        # watchfiles для горячей перезагрузки при разработке
```

Для установки в режиме разработки из исходников:

```bash
git clone https://github.com/tangsan1337/XuanQiao.git
cd XuanQiao
python -m pip install -e ".[voice]"
```

Для установки без режима редактирования напрямую из git:

```bash
python -m pip install "xuanqiao[voice] @ git+https://github.com/tangsan1337/XuanQiao.git"
```

libopus — нативная зависимость для воспроизведения и приёма PCM. Установите её через
операционную систему (`libopus0` в Debian/Ubuntu, `opus` через Homebrew) или укажите
`XUANQIAO_OPUS_PATH` на путь к разделяемой библиотеке.

Для DAVE установите `davey` (входит в extra `voice`) или укажите XuanQiao путь к
официальной сборке libdave от Discord:

```bash
export LIBDAVE_PATH=/path/to/libdave.so   # или libdave.dll / libdave.dylib
```

## Производительность и оптимизация

Запускайте продакшен-ботов с уровнем оптимизации CPython 1:

```bash
python -O bot.py
```

XuanQiao проверяет внешние нагрузки явно, поэтому проверки продолжают работать при `-O`.
Если включить его нельзя, отключите стартовое предупреждение параметром
`suppress_optimization_warning=True` у `GatewayBot` или `RESTBot`. Подробности и extra
`speedups` см. в разделе
[Производительность и оптимизация](docs/development/performance.md).

## Команды (Command)

```python
import xuanqiao as xq
import xuanqiao.command as command

bot = xq.GatewayBot("TOKEN", intents=xq.Intents.DM_MESSAGES | xq.Intents.GUILD_MESSAGES)
client = command.GatewayClient(bot)


@client.include
@command.slash_command("ping", "Ping the bot")
async def ping(ctx: command.GatewayContext) -> None:
    await ctx.respond("pong!")


client.start()
```

## Примеры

Готовые к запуску боты находятся в [`examples/`](examples/): команды Command, компоненты и
модальные окна, контекстные меню, хуки, события шлюза, опросы, вебхуки, запланированные
события и воспроизведение/приём голоса. Полный список см. в
[`examples/README.md`](examples/README.md).

## Голос

```python
import xuanqiao as xq
from xuanqiao.voice.audio import FFmpegSource

connection = await bot.voice.connect(guild, channel)

# Play a file (decoded to 48 kHz stereo PCM through ffmpeg).
await connection.play(FFmpegSource("music.ogg"))
await connection.wait_for_audio()
await connection.disconnect()
```

Приём аудио:

```python
def on_audio(user_id: int, pcm: bytes) -> None:
    ...  # 48 kHz, stereo, signed 16-bit little-endian, 20 ms per frame


connection.add_audio_sink(on_audio)
```

Архитектуру, подробности DAVE и коды верификации DAVE см. в [`docs/voice/`](docs/voice/).

## Архитектура

```
xuanqiao/              Discord core (REST, gateway, cache, models, events)
xuanqiao/command/          Command framework, DI, plugins and extensions
xuanqiao/di/       Vendored dependency injection engine (BSD-3-Clause)
xuanqiao/voice/        Independent voice subsystem
  gateway.py            Voice Gateway v8 control plane + DAVE signalling
  media.py              UDP/RTP media plane and DAVE frame encryption
  udp.py / rtp.py       Transport primitives
  encryption.py         AEAD transport encryption
  audio/                Opus, player, receiver and sources
  dave/                 libdave (official) and davey backends
```

Слои взаимодействуют только через небольшие интерфейсы, поэтому шлюз, медиаплоскость и
аудиодвижок можно тестировать и переиспользовать независимо.

## Разработка

```bash
python -m venv .venv
.venv/Scripts/pip install -e ".[voice]" pytest pytest-asyncio pyright ruff
.venv/Scripts/python -m pytest tests
.venv/Scripts/ruff check xuanqiao tests examples
.venv/Scripts/pyright
```

Горячая перезагрузка во время разработки:

```bash
xuanqiao dev bot.py --extensions extensions --guild-id 123456789012345678
```

См. [Горячая перезагрузка](docs/development/hot-reload.md) — что перезагружается и какие
есть ограничения. [Справочник CLI](docs/development/cli.md) перечисляет все опции
`xuanqiao dev`.

Руководство по участию и проверки, которые должны пройти перед слиянием pull request,
см. в [CONTRIBUTING.md](CONTRIBUTING.md).

## Лицензия

XuanQiao распространяется под лицензией MIT, Copyright © 2026-present TangSan.
Полный текст лицензии — в [`LICENSE`](LICENSE).
