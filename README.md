**English** | [Русский](README.ru.md) | [中文](README.zh.md)

# XuanQiao (玄桥)

[![PyPI](https://img.shields.io/pypi/v/xuanqiao.svg?cacheSeconds=3600&v=4)](https://pypi.org/project/xuanqiao/)
[![Python](https://img.shields.io/pypi/pyversions/xuanqiao.svg?cacheSeconds=3600&v=2)](https://pypi.org/project/xuanqiao/)
[![Docs](https://img.shields.io/badge/docs-tangsan1337.github.io%2FXuanQiao-blue.svg)](https://tangsan1337.github.io/XuanQiao/)
[![CI](https://github.com/tangsan1337/XuanQiao/actions/workflows/ci.yml/badge.svg)](https://github.com/tangsan1337/XuanQiao/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**XuanQiao** is a modern, strictly typed, async-first Discord framework for Python. It
combines a complete Discord core, an integrated command framework with dependency
injection (`xuanqiao.command`, `xuanqiao.di`) and a full voice subsystem including Opus
audio, RTP transport encryption and DAVE end-to-end encryption in one package. See the
[library comparison](docs/compatibility/comparison.md) for how it compares with other
Discord libraries, the [Benchmarks](#benchmarks) section below for a summary of the
application-level results, and [`BENCHMARKS.md`](BENCHMARKS.md) for the full report.

```python
import xuanqiao as xq

bot = xq.GatewayBot("TOKEN", intents=xq.Intents.ALL_UNPRIVILEGED)


@bot.listen()
async def on_message_create(event: xq.MessageCreateEvent) -> None:
    if event.message.content == "!ping":
        await event.message.respond("pong!")


bot.run()
```

Full documentation, including the generated API reference, lives at
<https://tangsan1337.github.io/XuanQiao/> and is available in
[English](https://tangsan1337.github.io/XuanQiao/),
[Русский](https://tangsan1337.github.io/XuanQiao/ru/) and
[中文](https://tangsan1337.github.io/XuanQiao/zh/).

## Author and maintainer

**XuanQiao (玄桥)** is created and maintained by **TangSan**.

- **Author & Maintainer:** TangSan
- **GitHub:** https://github.com/tangsan1337
- **Discord:** tangsan1337
- **Telegram:** [@tangsan1337](https://t.me/tangsan1337)
- **Email:** [danya.fominix@yandex.ru](mailto:danya.fominix@yandex.ru)

## Highlights

- **Full Discord core** — REST, Gateway, sharding, caching, rate limits, interactions,
  components (including Components V2), AutoMod, scheduled events, polls, monetization,
  subscriptions, soundboard, application identity profiles (game stats), application
  emojis, invite target users and more. See [Components and modals](docs/components/index.md)
  and the standalone [`docs/components/components_builder.html`](docs/components/components_builder.html).
- **Modern command framework** — slash, message and user commands; groups and
  subcommands; typed options; autocomplete; hooks; checks; dependency injection;
  extensions and plugins. The command framework is integrated as `xuanqiao.command`.
- **Complete voice stack** — Voice Gateway v8, UDP/IP discovery, RTP, AEAD transport
  encryption (`aead_aes256_gcm_rtpsize` and `aead_xchacha20_poly1305_rtpsize`),
  Opus encode/decode, paced player, receive pipeline and reconnect handling.
- **DAVE E2EE** — Discord's mandatory end-to-end encryption for voice. XuanQiao ships
  bindings for the official `libdave` C API and a `davey` (Rust/OpenMLS) backend, and
  never silently downgrades an E2EE call to plaintext.
- **Strict typing** — Pyright `strict`, Ruff `ALL`, `py.typed`, no `Any` escape hatches
  in new code.
- **Honest coverage** — see [`API_COVERAGE.md`](API_COVERAGE.md) for a feature-by-feature
  matrix with sources and test status, and
  [`docs/audit/official-api-audit.md`](docs/audit/official-api-audit.md) for a
  reproducible comparison against the official documentation repository.

## Benchmarks

Application-level benchmark of XuanQiao `1.0.0` against nine Python Discord
libraries: Hikari + arc, discord.py, discord.http, Shoal, disnake, nextcord, py-cord,
interactions.py and hata. Measurements were taken on Windows 11 / CPython 3.13 against a
local mock Discord REST + Gateway server; `hata` was measured on CPython 3.11. Values are
median `ops/s`. Other libraries are taken from the last full round-robin run and were not
re-measured. `XuanQiao + [speedups]` is the same code with the official
`xuanqiao[speedups]` extra (`orjson`, `ciso8601`, `aiohttp[speedups]`, `zstd`).

Overall score is the geometric mean of median `ops/s` ratios to base XuanQiao across the
four scenarios (XuanQiao = 100):

| Library | Overall score (XuanQiao = 100) | Bar |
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

Median `ops/s` by scenario:

| Library | `MESSAGE_CREATE` | `GUILD_MEMBER_UPDATE` | `/bench` | REST `POST messages` |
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

Scenarios: 3000 `MESSAGE_CREATE` events (5 runs), 3000 `GUILD_MEMBER_UPDATE` events
(5 runs), 100 `/bench` slash commands with HTTP callback (3 runs), and 200 successful REST
`POST /channels/{id}/messages` requests with concurrency 16 and periodic `429` responses
(3 runs). The timer covers only processing between the first and last event/command/request;
library import, login and shutdown are excluded. REST results depend heavily on each
client's own global rate-limit policy (~50 requests/s in several libraries), and the
difference between base XuanQiao and `[speedups]` on `/bench` and REST is within run-to-run
noise. Full methodology, min–max ranges, CPU microbenchmarks, import times and caveats are
in [`BENCHMARKS.md`](BENCHMARKS.md).

## Installation

XuanQiao is published on PyPI:

```bash
python -m pip install xuanqiao
```

Extras are selected on the same command line:

```bash
python -m pip install "xuanqiao[speedups]"   # orjson, ciso8601, zstd, aiohttp speedups
python -m pip install "xuanqiao[voice]"      # PyNaCl, cryptography, davey, opus bindings
python -m pip install "xuanqiao[server]"     # PyNaCl for the interaction server
python -m pip install "xuanqiao[cron]"       # croniter for cron schedules
python -m pip install "xuanqiao[dev]"        # watchfiles for hot reload in development
```

For a development install from source:

```bash
git clone https://github.com/tangsan1337/XuanQiao.git
cd XuanQiao
python -m pip install -e ".[voice]"
```

For a non-editable install straight from git:

```bash
python -m pip install "xuanqiao[voice] @ git+https://github.com/tangsan1337/XuanQiao.git"
```

libopus is a native dependency for PCM playback and receiving. Install it through your
operating system (`libopus0` on Debian/Ubuntu, `opus` with Homebrew) or set
`XUANQIAO_OPUS_PATH` to the shared library.

For DAVE, either install `davey` (included in the `voice` extra) or point XuanQiao at
Discord's official libdave build:

```bash
export LIBDAVE_PATH=/path/to/libdave.so   # or libdave.dll / libdave.dylib
```

## Performance and optimization

Run production bots with CPython optimization level 1:

```bash
python -O bot.py
```

XuanQiao validates external payloads explicitly, so validation keeps working under `-O`.
If you cannot enable it, silence the startup warning with
`suppress_optimization_warning=True` on `GatewayBot` or `RESTBot`. See
[Performance and optimization](docs/development/performance.md) for details and the
`speedups` extra.

## Commands (Command)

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

## Examples

Runnable bots live in [`examples/`](examples/): Slash commands, components and modals,
context menus, hooks, gateway events, polls, webhooks, scheduled events and voice
playback/receiving. See [`examples/README.md`](examples/README.md) for the full list.

## Voice

```python
import xuanqiao as xq
from xuanqiao.voice.audio import FFmpegSource

connection = await bot.voice.connect(guild, channel)

# Play a file (decoded to 48 kHz stereo PCM through ffmpeg).
await connection.play(FFmpegSource("music.ogg"))
await connection.wait_for_audio()
await connection.disconnect()
```

Receiving audio:

```python
def on_audio(user_id: int, pcm: bytes) -> None:
    ...  # 48 kHz, stereo, signed 16-bit little-endian, 20 ms per frame


connection.add_audio_sink(on_audio)
```

See [`docs/voice/`](docs/voice/) for the architecture, DAVE details and DAVE verification
codes.

## Architecture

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

The layers only communicate through small interfaces, so the gateway, media plane and
audio engine can be tested and reused independently.

## Development

```bash
python -m venv .venv
.venv/Scripts/pip install -e ".[voice]" pytest pytest-asyncio pyright ruff
.venv/Scripts/python -m pytest tests
.venv/Scripts/ruff check xuanqiao tests examples
.venv/Scripts/pyright
```

Hot reload during development:

```bash
xuanqiao dev bot.py --extensions extensions --guild-id 123456789012345678
```

See [Hot reload](docs/development/hot-reload.md) for what is reloaded and its limitations.
The [CLI reference](docs/development/cli.md) lists every `xuanqiao dev` option.

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines and the checks that
must pass before a pull request is merged.

## Licence

XuanQiao is Copyright © 2026-present TangSan and distributed under the MIT licence.
See [`LICENSE`](LICENSE) for the full licence text.
