# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
"""Load and manage command-framework extensions.

Extensions are ordinary Python modules with an ``@command.loader`` callback.
Run with ``python examples/extensions.py`` after setting ``BOT_TOKEN``.
Enable the privileged ``GUILD_MEMBERS`` intent in the Developer Portal for the
member listener in ``extension_modules/greetings.py``.

After editing an extension, call ``client.reload_extension("extension_modules.admin")``.
To remove one at runtime, call ``client.unload_extension("extension_modules.greetings")``;
its plugin, commands, listeners and other tracked registrations are cleaned up.
"""

from __future__ import annotations

import logging
import os

import xuanqiao as xq
from xuanqiao import command

_LOGGER = logging.getLogger("xuanqiao.example.extensions")

bot = xq.GatewayBot(token=os.environ["BOT_TOKEN"], intents=xq.Intents.GUILDS | xq.Intents.GUILD_MEMBERS)
client = command.GatewayClient(bot)

# Extension modules live in examples/extension_modules/ next to this script.
client.load_extension("extension_modules.admin")
client.load_extension("extension_modules.greetings")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    _LOGGER.info("Loaded plugins: %s", ", ".join(client.plugins))
    bot.run()
