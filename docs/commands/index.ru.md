# Команды

Встроенная система команд доступна как `xuanqiao.command`. Она использует общий с XuanQiao
слой моделей, систему событий и билдеры ответов на взаимодействия.

## Клиенты

```python
import xuanqiao as xq
import xuanqiao.command as command

bot = xq.GatewayBot(token, intents=xq.Intents.GUILD_MESSAGES)
client = command.GatewayClient(bot)
```

`command.RESTClient` доступен для приложений, работающих только по HTTP.

## Слэш-команды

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

Опции объявляются как `command.Option[type, command.<Type>Params(...)]`. Описание, ограничения,
варианты выбора и колбэк автодополнения находятся в объекте params, а тип аргумента
определяет тип опции Discord. Поддерживаемые типы: `str`, `int`, `float`, `bool`,
`xuanqiao.User`, `xuanqiao.Member`, `xuanqiao.Role`, `xuanqiao.Channel`,
`xuanqiao.Attachment`, упоминаемые сущности, цвета и эмодзи.

Опции каналов можно ограничить, указав конкретный тип канала, например
`command.Option[xuanqiao.GuildVoiceChannel, command.ChannelParams("Voice channel")]`.

## Группы и подкоманды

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

## Автодополнение

Колбэки автодополнения передаются опции через `autocomplete_with` и возвращают варианты;
ответ отправляет клиент.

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

## Хуки и проверки

- `command.with_hook`, `command.with_post_hook`
- `command.guild_only`, `command.dm_only`, `command.owner_only`
- `command.bot_has_permissions`, `command.invoker_has_permissions`
- `command.global_limiter`, `command.guild_limiter`, `command.channel_limiter`
- пользовательские обработчики ошибок через `@command.set_error_handler`

Хуки — это асинхронные генераторы; они могут вернуть `command.HookResult(abort=True)`, чтобы
остановить выполнение.

## Внедрение зависимостей

```python
class Database:
    ...


@client.include
@command.slash_command("profile", "Show profile")
async def profile(ctx: command.GatewayContext, db: Database = command.inject()) -> None:
    ...
```

`client.set_type_dependency(Database, database)` регистрирует зависимость. Переопределения
в рамках области действия доступны через `command.InjectorOverridingContext`.

## Плагины и расширения

Плагины наследуют `command.GatewayPlugin` / `command.RESTPlugin`. Расширения — это модули Python
с загрузчиком, зарегистрированным через `@command.loader`; `@command.unloader` необязателен и нужен
только для очистки, которую XuanQiao не может вывести сам:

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

Перезагрузка удаляет всё, что зарегистрировал предыдущий загрузчик (плагины, команды,
слушатели, подписки, зависимости по типам и задачи), поэтому unloader не требуется.
О файловом наблюдателе, CLI и ограничениях см.
[горячую перезагрузку](../development/hot-reload.md).

## Обработка ошибок

`command.CommandErrorEvent` диспатчится вместе с исключением и контекстом. Обработчик по
умолчанию логирует событие и позволяет исключению распространяться дальше; установите
собственный обработчик на клиенте или конкретной команде, чтобы отвечать корректно.
