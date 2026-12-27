# Library comparison

XuanQiao is a complete Discord framework for Python: it combines a Discord API core, an
integrated command framework with dependency injection, and a voice stack in one package.
This page explains how it compares with other Python Discord libraries. XuanQiao is an
independent project and is not affiliated with them.

## Scope

| Project | Discord API core | Command framework | Voice |
|---|---|---|---|
| **XuanQiao** | Standalone core in `xuanqiao` | Integrated as `xuanqiao.command` | Built in: Voice Gateway v8, Opus/RTP, receive pipeline and DAVE E2EE (`libdave` / `davey`) |
| [discord.py](https://github.com/Rapptz/discord.py) | Own core | Built-in `commands` extension | Built in |
| [disnake](https://github.com/DisnakeDev/disnake), [pycord](https://github.com/Pycord-Development/pycord), [nextcord](https://github.com/nextcord/nextcord) | Forks of discord.py | Built in | Inherited from discord.py; details vary by fork |
| [interactions.py](https://github.com/interactions-py/interactions.py) | Own core | Built in | v4 |

## Feature snapshot

The table compares the Python libraries tracked by
[libs.advaith.io](https://libs.advaith.io) with XuanQiao. The XuanQiao column reflects this
repository's [API coverage audit](index.md) and tests; the other columns are taken from the
[libs.advaith.io data](https://github.com/advaith1/libs/blob/main/libs.ts) on 2026-12-27.
Ratings describe feature coverage, not code quality or project maturity.

| Project | API / Gateway | Voice | Monetization | Polls | Forwarding | Components V2 |
|---|---|---|---|---|---|---|
| **XuanQiao** | 10 / 10 | v8 + DAVE E2EE | Yes | Yes | Yes | Yes |
| [discord.py](https://github.com/Rapptz/discord.py) | 10 / 10 | E2EE | Yes | Yes | Yes | Yes |
| [disnake](https://github.com/DisnakeDev/disnake) | 10 / 10 | E2EE | Yes | Yes | Yes | Yes |
| [pycord](https://github.com/Pycord-Development/pycord) | 10 / 10 | E2EE | Yes | Yes | Yes | Yes |
| [nextcord](https://github.com/nextcord/nextcord) | 10 / 10 | E2EE | PR planned | No | Yes | Yes |
| [interactions.py](https://github.com/interactions-py/interactions.py) | 10 / 10 | v4 | Partial | Yes | No | Yes |

## XuanQiao highlights

XuanQiao ships:

- **Complete voice subsystem** — Voice Gateway v8 control plane, UDP/RTP media plane, AEAD
  transport encryption, Opus playback/receive and DAVE E2EE with official `libdave`
  bindings and a `davey` backend.
- **Broad API coverage** — soundboard, subscriptions, invite target users, application
  identity profiles, computed permission endpoints, public guild widgets,
  `THREAD_MEMBER_UPDATE`, `VOICE_CHANNEL_EFFECT_SEND` and Gateway opcode 31. The full
  source-and-test matrix is in
  [`API_COVERAGE.md`](https://github.com/tangsan1337/XuanQiao/blob/master/API_COVERAGE.md).
- **Integrated command framework** — slash, message and user commands, dependency
  injection, hooks, checks, localization, plugins and extensions through `xuanqiao.command`.
- **Tooling** — strict typing, CLI with hot reload, component builders and a standalone
  visual Components Builder.

Several of these features also exist in other libraries; this list describes XuanQiao's
scope rather than claiming that every item is unique.

## Choosing between them

- **discord.py or a fork** — the largest ecosystem of examples, tutorials and third-party
  extensions, with a batteries-included API wrapper.
- **XuanQiao** — a standalone, strictly typed framework with an integrated command
  framework, a bundled voice/DAVE stack and a wider API coverage matrix in one package.
  It is a newer project with a smaller community, so evaluate its maturity for your
  production requirements.

XuanQiao is an independent project: its public modules are imported from `xuanqiao`,
`xuanqiao.command` and `xuanqiao.di`.
