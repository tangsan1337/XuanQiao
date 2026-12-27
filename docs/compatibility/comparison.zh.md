# 库对比

XuanQiao 是一个完整的 Python Discord 框架：它在同一个包中集成了 Discord API 核心、
带依赖注入的命令框架与语音栈。本页说明它与其他 Python Discord 库的对比。
XuanQiao 是独立项目，与这些项目没有隶属关系。

## 范围

| 项目 | Discord API 核心 | 命令框架 | 语音 |
|---|---|---|---|
| **XuanQiao** | `xuanqiao` 中的独立核心 | 以内置的 `xuanqiao.command` 提供 | 内置：Voice Gateway v8、Opus/RTP、接收管线以及 DAVE E2EE（`libdave` / `davey`） |
| [discord.py](https://github.com/Rapptz/discord.py) | 自有核心 | 内置 `commands` 扩展 | 内置 |
| [disnake](https://github.com/DisnakeDev/disnake)、[pycord](https://github.com/Pycord-Development/pycord)、[nextcord](https://github.com/nextcord/nextcord) | discord.py 的分支 | 内置 | 继承自 discord.py；细节因分支而异 |
| [interactions.py](https://github.com/interactions-py/interactions.py) | 自有核心 | 内置 | v4 |

## 功能快照

下表将 [libs.advaith.io](https://libs.advaith.io) 收录的 Python 库与 XuanQiao 进行比较。
XuanQiao 一列反映本仓库的 [API 覆盖审计](index.md)与测试；其余列取自 2026-12-27 的
[libs.advaith.io 数据](https://github.com/advaith1/libs/blob/main/libs.ts)。
评级描述的是功能覆盖情况，而不是代码质量或项目成熟度。

| 项目 | API / Gateway | 语音 | 变现 | 投票 | 消息转发 | Components V2 |
|---|---|---|---|---|---|---|
| **XuanQiao** | 10 / 10 | v8 + DAVE E2EE | Yes | Yes | Yes | Yes |
| [discord.py](https://github.com/Rapptz/discord.py) | 10 / 10 | E2EE | Yes | Yes | Yes | Yes |
| [disnake](https://github.com/DisnakeDev/disnake) | 10 / 10 | E2EE | Yes | Yes | Yes | Yes |
| [pycord](https://github.com/Pycord-Development/pycord) | 10 / 10 | E2EE | Yes | Yes | Yes | Yes |
| [nextcord](https://github.com/nextcord/nextcord) | 10 / 10 | E2EE | PR planned | No | Yes | Yes |
| [interactions.py](https://github.com/interactions-py/interactions.py) | 10 / 10 | v4 | Partial | Yes | No | Yes |

## XuanQiao 的增强

XuanQiao 提供：

- **完整的语音子系统** —— Voice Gateway v8 控制平面、UDP/RTP 媒体平面、AEAD 传输加密、
  Opus 播放与接收，以及支持官方 `libdave` 绑定和 `davey` 后端的 DAVE E2EE。
- **更广的 API 覆盖** —— 音效板、订阅、邀请目标用户、应用标识配置、计算权限端点、
  公开公会小部件、`THREAD_MEMBER_UPDATE`、`VOICE_CHANNEL_EFFECT_SEND` 以及网关操作码 31。
  带来源与测试状态的完整矩阵见
  [`API_COVERAGE.md`](https://github.com/tangsan1337/XuanQiao/blob/master/API_COVERAGE.md)。
- **集成的命令框架** —— 通过 `xuanqiao.command` 提供斜杠/消息/用户命令、依赖注入、钩子、
  检查、本地化、插件与扩展。
- **工具链** —— 严格类型化、支持热重载的 CLI、组件构建器以及独立的可视化 Components
  Builder。

这些功能中有不少也存在于其他库中；本列表描述的是 XuanQiao 的范围，而非声称每一项都
独一无二。

## 如何选择

- **discord.py 或其分支** —— 拥有最大的示例、教程与第三方扩展生态，API 封装开箱即用。
- **XuanQiao** —— 独立的严格类型化框架，内置命令框架、语音/DAVE 栈以及更广的 API
  覆盖矩阵，全部放在一个包中。它是较新的项目、社区规模较小，用于生产环境前请评估其
  成熟度。

XuanQiao 是独立项目：公开模块从 `xuanqiao`、`xuanqiao.command` 和 `xuanqiao.di` 导入。
