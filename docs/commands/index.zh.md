# 命令

集成的命令框架以 `xuanqiao.command` 的形式提供。它与 XuanQiao 共享模型层、事件系统和交互
响应构建器。

## 客户端

```python
import xuanqiao as xq
import xuanqiao.command as command

bot = xq.GatewayBot(token, intents=xq.Intents.GUILD_MESSAGES)
client = command.GatewayClient(bot)
```

`command.RESTClient` 可用于纯 HTTP 应用。

## 斜杠命令

```python
@client.include
@command.slash_command("echo", "Repeat text")
async def echo(
    ctx: command.GatewayContext,
    text: command.Option[str, command.StrParams("Text to repeat")],
    times: command.Option[int, command.IntParams("How many times", min=1, max=5)] = 1,
) -> None:
    await ctx.respond(text * times)
```

选项通过 `command.Option[type, command.<Type>Params(...)]` 声明。描述、限制、候选项和自动补全
回调都放在 params 对象中，而参数类型决定 Discord 选项类型。支持的类型包括 `str`、
`int`、`float`、`bool`、`xuanqiao.User`、`xuanqiao.Member`、`xuanqiao.Role`、
`xuanqiao.Channel`、`xuanqiao.Attachment`、可提及实体、颜色和表情。

频道选项可以通过标注具体频道类型来加以限制，例如
`command.Option[xuanqiao.GuildVoiceChannel, command.ChannelParams("Voice channel")]`。

## 命令组与子命令

```python
group = client.include_slash_group("config", "Configuration")


@group.include
@command.slash_subcommand("show", "Show configuration")
async def show(ctx: command.GatewayContext) -> None: ...


@group.include
@command.slash_subcommand("set", "Set a value")
async def set_value(
    ctx: command.GatewayContext,
    key: command.Option[str, command.StrParams("Key")],
    value: command.Option[str, command.StrParams("Value")],
) -> None: ...
```

## 自动补全

自动补全回调通过 `autocomplete_with` 传给选项并返回候选项；响应由客户端发送。

```python
def fruit_autocomplete(ctx: command.AutocompleteData) -> dict[str, str]:
    return {"Apple": "apple", "Banana": "banana"}


@client.include
@command.slash_command("fruit", "Pick a fruit")
async def fruit(
    ctx: command.GatewayContext,
    value: command.Option[str, command.StrParams("Fruit", autocomplete_with=fruit_autocomplete)],
) -> None:
    await ctx.respond(f"You picked **{value}**.")
```

## 钩子与检查

- `command.with_hook`、`command.with_post_hook`
- `command.guild_only`、`command.dm_only`、`command.owner_only`
- `command.bot_has_permissions`、`command.invoker_has_permissions`
- `command.global_limiter`、`command.guild_limiter`、`command.channel_limiter`
- 通过 `@command.set_error_handler` 设置的自定义错误处理器

钩子是异步生成器，可以返回 `command.HookResult(abort=True)` 以停止执行。

## 依赖注入

```python
class Database:
    ...


@client.include
@command.slash_command("profile", "Show profile")
async def profile(ctx: command.GatewayContext, db: Database = command.inject()) -> None:
    ...
```

`client.set_type_dependency(Database, database)` 用于注册依赖。作用域内的覆盖可通过
`command.InjectorOverridingContext` 使用。

## 插件与扩展

插件继承 `command.GatewayPlugin` / `command.RESTPlugin`。扩展是带有通过 `@command.loader` 注册的
加载器的 Python 模块；`@command.unloader` 是可选的，仅用于 XuanQiao 无法推断的清理：

```python
# extensions/admin.py
from xuanqiao import command

plugin = command.GatewayPlugin("admin")


@plugin.include
@command.slash_command("ban", "Ban a member")
async def ban(ctx: command.GatewayContext) -> None: ...


@command.loader
def load(client: command.GatewayClient) -> None:
    client.add_plugin(plugin)
```

```python
client.load_extension("extensions.admin")   # or load_extensions_from("extensions")
client.reload_extension("extensions.admin") # manual reload
```

重新加载会移除上一个加载器注册的所有内容（插件、命令、监听器、订阅、类型依赖和
任务），因此不需要单独的 unloader。关于文件监视器、CLI 和限制，见
[热重载](../development/hot-reload.md)。

## 错误处理

`command.CommandErrorEvent` 会携带异常和上下文被分发。默认处理器记录日志并让异常向上
传播；可以在客户端或特定命令上设置自定义处理器，以优雅地响应。
