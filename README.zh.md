[English](README.md) | [Русский](README.ru.md) | **中文**

# XuanQiao（玄桥）

[![PyPI](https://img.shields.io/pypi/v/xuanqiao.svg?cacheSeconds=3600&v=2)](https://pypi.org/project/xuanqiao/)
[![Python](https://img.shields.io/pypi/pyversions/xuanqiao.svg?cacheSeconds=3600&v=2)](https://pypi.org/project/xuanqiao/)
[![Docs](https://img.shields.io/badge/docs-tangsan1337.github.io%2FXuanQiao-blue.svg)](https://tangsan1337.github.io/XuanQiao/)
[![CI](https://github.com/tangsan1337/XuanQiao/actions/workflows/ci.yml/badge.svg)](https://github.com/tangsan1337/XuanQiao/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**XuanQiao** 是一个现代、严格类型化、异步优先的 Python Discord 框架。
它在同一个包中集成了完整的 Discord 核心、带依赖注入的命令框架（`xuanqiao.command`、`xuanqiao.di`）
以及语音子系统，包括 Opus 音频、RTP 传输加密与 DAVE 端到端加密。
与其他 Discord 库的对比见[库对比](docs/compatibility/comparison.md)，应用层基准测试摘要见下文[基准测试](#基准测试)，完整结果见 [`BENCHMARKS.md`](BENCHMARKS.md)。

```python
import xuanqiao as xq

bot = xq.GatewayBot("TOKEN", intents=xq.Intents.ALL_UNPRIVILEGED)


@bot.listen()
async def on_message_create(event: xq.MessageCreateEvent) -> None:
    if event.message.content == "!ping":
        await event.message.respond("pong!")


bot.run()
```

完整文档（包括自动生成的 API 参考）位于
<https://tangsan1337.github.io/XuanQiao/>，提供
[English](https://tangsan1337.github.io/XuanQiao/)、
[Русский](https://tangsan1337.github.io/XuanQiao/ru/) 和
[中文](https://tangsan1337.github.io/XuanQiao/zh/) 版本。

## 作者与维护者

**XuanQiao（玄桥）** 由 **TangSan** 创建并维护。

- **作者与维护者：** TangSan
- **GitHub：** https://github.com/tangsan1337
- **Discord：** tangsan1337
- **Telegram：** [@tangsan1337](https://t.me/tangsan1337)
- **邮箱：** [danya.fominix@yandex.ru](mailto:danya.fominix@yandex.ru)

## 特性亮点

- **完整的 Discord 核心** — REST、Gateway、分片、缓存、速率限制、交互、组件（包括
  Components V2）、AutoMod、计划事件、投票、变现、订阅、音板、应用身份档案（游戏统计）、
  应用表情、邀请目标用户等。参见[组件与模态框](docs/components/index.md)以及独立的
  [`docs/components/components_builder.html`](docs/components/components_builder.html)。
- **现代命令框架** — 斜杠命令、消息命令和用户命令；命令组与子命令；带类型的选项；
  自动补全；钩子；检查；依赖注入；扩展与插件。命令框架已集成在 `xuanqiao.command` 中。
- **完整的语音栈** — Voice Gateway v8、UDP/IP 发现、RTP、AEAD 传输加密
  （`aead_aes256_gcm_rtpsize` 与 `aead_xchacha20_poly1305_rtpsize`）、Opus 编解码、
  节拍播放器、接收管线与重连处理。
- **DAVE 端到端加密** — Discord 强制要求的语音端到端加密。XuanQiao 提供官方 `libdave`
  C API 的绑定以及 `davey`（Rust/OpenMLS）后端，并且绝不会静默地将端到端加密通话降级为
  明文。
- **严格类型化** — Pyright `strict`、Ruff `ALL`、`py.typed`，新代码中不使用 `Any`
  逃避类型检查。
- **透明的覆盖率** — 参见 [`API_COVERAGE.md`](API_COVERAGE.md) 中逐项列出的功能矩阵、
  来源与测试状态，以及 [`docs/audit/official-api-audit.md`](docs/audit/official-api-audit.md)
  中与官方文档仓库的可复现对比。

## 基准测试

XuanQiao `1.0.0` 与九个 Python Discord 库（Hikari + arc、discord.py、discord.http、
Shoal、disnake、nextcord、py-cord、interactions.py 和 hata）的应用层基准测试。测试在
Windows 11 / CPython 3.13 上进行，针对本地 mock Discord REST + Gateway 服务器；`hata`
使用 CPython 3.11 测试。数值为 `ops/s` 中位数；其他库的结果取自最后一次完整的
round-robin 测试，未重新测量。`XuanQiao + [speedups]` 表示同一代码加装官方 extra
`xuanqiao[speedups]`（`orjson`、`ciso8601`、`aiohttp[speedups]`、`zstd`）。

综合得分是四个场景中位 `ops/s` 相对基础 XuanQiao 的几何平均数（XuanQiao = 100）：

| 库 | 综合得分（XuanQiao = 100） | 条形图 |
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

各场景 `ops/s` 中位数：

| 库 | `MESSAGE_CREATE` | `GUILD_MEMBER_UPDATE` | `/bench` | REST `POST messages` |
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

场景：3000 个 `MESSAGE_CREATE` 事件（5 次运行）、3000 个 `GUILD_MEMBER_UPDATE` 事件
（5 次运行）、100 次带 HTTP callback 的 `/bench` 斜杠命令（3 次运行），以及并发 16、
包含周期性 `429` 响应的 200 次成功 REST `POST /channels/{id}/messages` 请求（3 次运行）。
计时仅覆盖从第一个到最后一个事件/命令/请求的处理过程，不包含库导入、登录和关闭客户端。
REST 结果很大程度上取决于各客户端自身的全局限流策略（多个库约为 50 请求/秒）；基础
XuanQiao 与 `[speedups]` 在 `/bench` 和 REST 上的差异处于运行间波动范围内。完整方法、
min–max 范围、CPU 微基准、导入耗时和注意事项见 [`BENCHMARKS.md`](BENCHMARKS.md)。

## 安装

XuanQiao 已发布到 PyPI：

```bash
python -m pip install xuanqiao
```

额外的 extra 在同一命令中选择：

```bash
python -m pip install "xuanqiao[speedups]"   # orjson、ciso8601、zstd、aiohttp 加速
python -m pip install "xuanqiao[voice]"      # PyNaCl、cryptography、davey、opus 绑定
python -m pip install "xuanqiao[server]"     # 交互服务器所需的 PyNaCl
python -m pip install "xuanqiao[cron]"       # 用于 cron 调度的 croniter
python -m pip install "xuanqiao[dev]"        # 开发时热重载所需的 watchfiles
```

从源码进行开发安装：

```bash
git clone https://github.com/tangsan1337/XuanQiao.git
cd XuanQiao
python -m pip install -e ".[voice]"
```

直接从 git 进行非可编辑安装：

```bash
python -m pip install "xuanqiao[voice] @ git+https://github.com/tangsan1337/XuanQiao.git"
```

libopus 是 PCM 播放与接收所需的原生依赖。请通过操作系统安装（Debian/Ubuntu 上的
`libopus0`，通过 Homebrew 安装 `opus`），或将 `XUANQIAO_OPUS_PATH` 设置为该共享库的路径。

对于 DAVE，可以安装 `davey`（包含在 `voice` extra 中），或让 XuanQiao 使用 Discord
官方构建的 libdave：

```bash
export LIBDAVE_PATH=/path/to/libdave.so   # 或 libdave.dll / libdave.dylib
```

## 性能与优化

在生产环境中使用 CPython 优化级别 1 运行机器人：

```bash
python -O bot.py
```

XuanQiao 会显式验证外部载荷，因此验证在 `-O` 下仍然有效。如果无法启用，请在
`GatewayBot` 或 `RESTBot` 上设置 `suppress_optimization_warning=True` 来关闭启动警告。
详情和 `speedups` extra 参见[性能与优化](docs/development/performance.md)。

## 命令（Command）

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

## 示例

可运行的机器人在 [`examples/`](examples/) 中：Command 命令、组件与模态框、上下文菜单、钩子、
网关事件、投票、Webhook、计划事件以及语音播放/接收。完整列表见
[`examples/README.md`](examples/README.md)。

## 语音

```python
import xuanqiao as xq
from xuanqiao.voice.audio import FFmpegSource

connection = await bot.voice.connect(guild, channel)

# Play a file (decoded to 48 kHz stereo PCM through ffmpeg).
await connection.play(FFmpegSource("music.ogg"))
await connection.wait_for_audio()
await connection.disconnect()
```

接收音频：

```python
def on_audio(user_id: int, pcm: bytes) -> None:
    ...  # 48 kHz, stereo, signed 16-bit little-endian, 20 ms per frame


connection.add_audio_sink(on_audio)
```

关于架构、DAVE 细节和 DAVE 验证码，参见 [`docs/voice/`](docs/voice/)。

## 架构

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

各层仅通过精简的接口通信，因此网关、媒体平面和音频引擎可以独立测试和复用。

## 开发

```bash
python -m venv .venv
.venv/Scripts/pip install -e ".[voice]" pytest pytest-asyncio pyright ruff
.venv/Scripts/python -m pytest tests
.venv/Scripts/ruff check xuanqiao tests examples
.venv/Scripts/pyright
```

开发时的热重载：

```bash
xuanqiao dev bot.py --extensions extensions --guild-id 123456789012345678
```

关于哪些内容会被重载及其限制，参见[热重载](docs/development/hot-reload.md)。
[CLI 参考](docs/development/cli.md)列出了所有 `xuanqiao dev` 选项。

贡献指南以及合并 pull request 前必须通过的检查，参见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可

XuanQiao 版权归 TangSan 所有（Copyright © 2026-present TangSan），以 MIT 许可证分发。
完整许可证文本见 [`LICENSE`](LICENSE)。
