# Commands

The integrated command framework is available as `xuanqiao.command`. It shares the
XuanQiao model layer, event system and interaction response builders.

## Clients

```python
import xuanqiao as xq
import xuanqiao.command as command

bot = xq.GatewayBot(token, intents=xq.Intents.GUILD_MESSAGES)
client = command.GatewayClient(bot)
```

`command.RESTClient` is available for HTTP-only applications.

## Slash commands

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

Options are declared as `command.Option[type, command.<Type>Params(...)]`. The description,
limits, choices and autocomplete callback live in the params object, while the
argument type controls the Discord option type. Supported types: `str`, `int`,
`float`, `bool`, `xuanqiao.User`, `xuanqiao.Member`, `xuanqiao.Role`,
`xuanqiao.Channel`, `xuanqiao.Attachment`, mentionables, colours and emoji.

Channel options can be restricted by annotating a concrete channel type, for
example `command.Option[xuanqiao.GuildVoiceChannel, command.ChannelParams("Voice channel")]`.

## Groups and subcommands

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

## Autocomplete

Autocomplete callbacks are passed to the option via `autocomplete_with` and
return choices; the client sends the response.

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

## Hooks and checks

- `command.with_hook`, `command.with_post_hook`
- `command.guild_only`, `command.dm_only`, `command.owner_only`
- `command.bot_has_permissions`, `command.invoker_has_permissions`
- `command.global_limiter`, `command.guild_limiter`, `command.channel_limiter`
- custom error handlers with `@command.set_error_handler`

Hooks are async generators and may return `command.HookResult(abort=True)` to stop
execution.

## Dependency injection

```python
class Database:
    ...


@client.include
@command.slash_command("profile", "Show profile")
async def profile(ctx: command.GatewayContext, db: Database = command.inject()) -> None:
    ...
```

`client.set_type_dependency(Database, database)` registers a dependency. Scoped
overrides are available through `command.InjectorOverridingContext`.

## Plugins and extensions

Plugins subclass `command.GatewayPlugin` / `command.RESTPlugin`. Extensions are Python modules
with a loader registered by `@command.loader`; `@command.unloader` is optional and only needed for
cleanup that XuanQiao cannot infer:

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

Reloading removes everything the previous loader registered (plugins, commands,
listeners, subscriptions, type dependencies and tasks), so an unloader is not required.
See [Hot reload](../development/hot-reload.md) for the file watcher, CLI and limitations.

## Error handling

`command.CommandErrorEvent` is dispatched with the exception and context. The default
handler logs and lets the exception propagate; set a custom handler on the client or a
specific command to respond gracefully.
