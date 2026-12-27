# Справочник API

Публичный API повторяет структуру пакета.

## Верхний уровень

```python
import xuanqiao as xq
```

`xuanqiao` реэкспортирует модели Discord, события, интенты, разрешения и классы
реализации (`GatewayBot`, `RESTBot`, `RESTClientImpl`, ...).

Относительно новые ресурсы:

- `xuanqiao.soundboard.SoundboardSound` — звуки звуковой панели по умолчанию и на
  уровне гильдии, с `make_url()` для файла MP3/OGG на CDN.
- `xuanqiao.monetization.Subscription` — подписки приложений и их статус.
- `xuanqiao.invites.InviteTargetUsersJobStatus` — статус асинхронной задачи
  импорта целевых пользователей из CSV.
- `xuanqiao.application_identity.ApplicationIdentity` — связь между пользователем
  Discord и внешним аккаунтом, а также `ApplicationIdentityProfile`, `ProfileData`,
  `PrimaryProfileData` и модели динамических полей, используемые виджетами игровой
  статистики.
- `xuanqiao.guilds.GuildWidgetSnapshot` — публичный виджет гильдии, возвращаемый
  `GET /guilds/{guild}/widget.json`, вместе с `GuildWidgetChannel` и
  `GuildWidgetMember`. `GuildWidget` по-прежнему остаётся объектом *настроек* виджета.
- `fetch_guild_widget_image` возвращает необработанные байты PNG из
  `GET /guilds/{guild}/widget.png`.

`RESTClient` предоставляет соответствующие методы, а соответствующие события шлюза
находятся в `xuanqiao.events`.

## Голос

```python
from xuanqiao.voice import VoiceConnectionImpl, VoiceGateway, DaveConfig
from xuanqiao.voice.audio import AudioPlayer, FFmpegSource, PCMFileSource
from xuanqiao.voice.dave import LibdaveBackend, DaveyBackend
```

- `xuanqiao.voice.errors` — исключения, специфичные для голоса.
- `xuanqiao.voice.events` — `VoiceReadyEvent`, `VoiceSpeakingUpdateEvent`,
  `VoiceClientConnectEvent`, `VoiceClientDisconnectEvent`, `VoiceDaveStateEvent`.
- `xuanqiao.voice.encryption` — `EncryptionMode`, `TransportEncryption`,
  `negotiate_mode`.
- `xuanqiao.voice.rtp` — `RTPPacket`, `parse_rtp`.
- `xuanqiao.voice.udp` — `VoiceUDP`.

Использование описано в разделе [Голос](../voice/index.md).

## Компоненты

```python
import xuanqiao as xq

container = xq.impl.ContainerComponentBuilder(
    components=[xq.impl.TextDisplayComponentBuilder(content="Hello")],
)
await ctx.respond(components=[container], flags=xq.MessageFlag.IS_COMPONENTS_V2)
```

`xuanqiao.components` содержит принимаемые модели и перечисление `ComponentType`;
`xuanqiao.impl` содержит билдеры для всех 23 типов компонентов, включая
`Label`, `File Upload`, `Radio Group`, `Checkbox Group`, `Checkbox`,
`Collapsible`, `Overflow Menu`, `Menu Action Item` и `Color Picker`.
Полученные компонентные embed-превью доступны как `EmbedType.COMPONENTS` с
`ContainerComponent` в `Embed.components`, включая Collapsible и Overflow Menu
со ссылочными элементами.
Полное руководство по билдерам см. в разделе
[Компоненты и модальные окна](../components/index.md), а автономный визуальный
конструктор — в файле [`docs/components/components_builder.html`](https://tangsan1337.github.io/XuanQiao/components/components_builder.html).

## Команды

```python
import xuanqiao.command as command
```

`command.GatewayClient`, `command.RESTClient`, `command.slash_command`, `command.message_command`,
`command.user_command`, `command.plugin`, `command.loader`, `command.inject`.

См. [Команды](../commands/index.md).

### Расширения и перезагрузка

- `Client.load_extension(path)` и
  `Client.load_extensions_from(dir_path, recursive=False)`.
- `Client.reload_extension(path, *, modules=())` — выгружает расширение, очищает модуль
  и его приватные помощники из `sys.modules`, импортирует и загружает снова.
- `Client.reload_extensions(paths, *, modules=())` — перезагружает несколько расширений
  за один проход, поэтому общий модуль-помощник импортируется один раз и используется
  всеми ими.
- `Client.unload_extension(path)` — обратный вызов `@command.unloader` необязателен, если
  XuanQiao отслеживал регистрации расширения.
- `Client.resync_commands(*, guild=None)` — синхронизирует команды глобально или
  принудительно переносит все команды в одну гильдию.
- `command.dev.enable_hot_reload(...)` — следит за каталогами и перезагружает расширения;
  возвращает `command.dev.HotReloadHandle` с методами `start()`, `stop()` и `wait()`.

См. [Горячую перезагрузку](../development/hot-reload.md) и
[CLI](../development/cli.md) — там описаны наблюдатель, флаги и ограничения.

## Сгенерированный справочник модулей

`docs/reference/` содержит по странице на каждый публичный модуль, сгруппированной по
моделям, протоколам API, реализациям, голосу, взаимодействиям и системе команд. Каждая страница —
короткая директива `mkdocstrings`, поэтому аннотации, сигнатуры и docstring'и
отрисовываются прямо из исходников. Страницы хранятся в репозитории вместе с остальной
документацией; при добавлении публичного модуля добавьте его страницу и пункт в
`docs/reference/SUMMARY.md`.

Начните с [`xuanqiao.api.rest`](https://tangsan1337.github.io/XuanQiao/reference/api/rest/),
[`xuanqiao.channels`](https://tangsan1337.github.io/XuanQiao/reference/channels/) или
[`xuanqiao.command.client`](https://tangsan1337.github.io/XuanQiao/reference/command/client/).
Справочник существует только на английском, потому что собирается из docstring'ов.

## Сборка документации

`docs/` содержит справочник, написанный вручную. Docstring'и на каждой публичной
модели, билдере и методе REST являются источником истины. Дополнение `docs`
устанавливает `mkdocstrings`, чтобы при необходимости добавлять сгенерированные
страницы:

```bash
pip install -e ".[docs]"
mkdocs serve
```
