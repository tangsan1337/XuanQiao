# XuanQiao examples

Runnable examples for the XuanQiao gateway, REST and command APIs. Run them from the
repository root after installing the package:

```bash
python -m pip install -e ".[voice]"
python examples/commands.py
```

Most examples read the bot token from `BOT_TOKEN`; the REST-only scripts use
`DISCORD_TOKEN`, matching the rest of the documentation.

| Example | What it shows | Environment |
|---|---|---|
| `hello_world.py` | Gateway listener and a `!ping` prefix command | `BOT_TOKEN` |
| `slash.py` | Manual slash-command registration through REST | `BOT_TOKEN` |
| `commands.py` | Command framework options, choices, autocomplete and groups | `BOT_TOKEN` |
| `components.py` | Command framework buttons, select menus and modals | `BOT_TOKEN` |
| `context_menu.py` | Command framework user and message context-menu commands | `BOT_TOKEN` |
| `hooks.py` | Command framework checks, cooldowns, dependency injection and error handlers | `BOT_TOKEN` |
| `plugins.py` | Reusable plugin with commands, a group, hooks, a listener and an error handler | `BOT_TOKEN` |
| `extensions.py` | Loading and managing extensions from `extension_modules/` | `BOT_TOKEN` |
| `dependency_injection.py` | Type dependencies, per-invocation injection hooks and injected helpers | `BOT_TOKEN` |
| `localization.py` | Localized command/option metadata and response strings | `BOT_TOKEN` |
| `events.py` | Gateway events without the command framework | `BOT_TOKEN` |
| `metrics.py` | Prometheus metrics endpoint and a custom command counter | `BOT_TOKEN`, optional `METRICS_HOST`, `METRICS_PORT` |
| `polls.py` | Creating polls and receiving vote events | `BOT_TOKEN` |
| `image_resources.py` | Using XuanQiao objects as attachments | `BOT_TOKEN` |
| `webhooks.py` | Create, execute, edit and delete a webhook | `DISCORD_TOKEN`, `CHANNEL_ID` |
| `scheduled_events.py` | Create, list and delete a scheduled voice event | `DISCORD_TOKEN`, `GUILD_ID`, `VOICE_CHANNEL_ID` |
| `soundboard.py` | List and play soundboard sounds | `DISCORD_TOKEN`, `GUILD_ID`, `VOICE_CHANNEL_ID` |
| `voice_player.py` | Play an audio file in a voice channel | `DISCORD_TOKEN`, `GUILD_ID`, `VOICE_CHANNEL_ID`, `AUDIO_FILE` |
| `voice_receiver.py` | Receive decoded audio and report levels per speaker | `DISCORD_TOKEN`, `GUILD_ID`, `VOICE_CHANNEL_ID` |
| `oauth.py` | OAuth2 authorization-code flow with an aiohttp server | `CLIENT_ID`, `CLIENT_SECRET`, `BOT_TOKEN`, `CHANNEL_ID` |
| `game_stats.py` | Publish application identity profiles (game stats) | `DISCORD_TOKEN`, `APPLICATION_ID`, `USER_ID`, `PROVIDER_ISSUED_USER_ID` |
| `voice_message/` | Send a WAV file as a Discord voice message | `BOT_TOKEN` |

The `extensions.py` example loads the helper modules in `extension_modules/`; keep that
directory next to the script when copying the example. The `events.py` and `extensions.py`
examples use the privileged `GUILD_MEMBERS` intent, so enable **Server Members Intent** in
the Discord Developer Portal.

The voice examples need a working Opus library (`XUANQIAO_OPUS_PATH` or a system
`libopus`). DAVE requires `libdave` or `davey`; without a backend XuanQiao refuses the
connection instead of silently downgrading to transport-only encryption.
