# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
"""Localized command metadata and response strings.

Run with ``python examples/localization.py`` after setting ``BOT_TOKEN``.
The example provides English and Russian locales for ``/greet``.
"""

from __future__ import annotations

import logging
import os

import xuanqiao as xq
from xuanqiao import command

_LOGGER = logging.getLogger("xuanqiao.example.localization")

_TRANSLATIONS: dict[xq.Locale, dict[str, str]] = {
    xq.Locale.EN_US: {
        "command.greet.name": "greet",
        "command.greet.description": "Greet someone.",
        "option.greet.target.name": "target",
        "option.greet.target.description": "Who to greet.",
        "greet": "Hello, {user}!",
    },
    xq.Locale.RU: {
        "command.greet.name": "privet",
        "command.greet.description": "Поприветствовать пользователя.",
        "option.greet.target.name": "kogo",
        "option.greet.target.description": "Кого поприветствовать.",  # noqa: RUF001
        "greet": "Привет, {user}!",
    },
}


def _lookup(locale: xq.Locale, key: str) -> str:
    translations = _TRANSLATIONS.get(locale, _TRANSLATIONS[xq.Locale.EN_US])
    return translations.get(key, key)


def command_locale_provider(request: command.CommandLocaleRequest) -> command.LocaleResponse:
    """Localize command names and descriptions for every provided locale."""
    prefix = f"command.{request.name}"
    return command.LocaleResponse(
        name=_lookup(request.locale, f"{prefix}.name"), description=_lookup(request.locale, f"{prefix}.description")
    )


def option_locale_provider(request: command.OptionLocaleRequest) -> command.LocaleResponse:
    """Localize option names and descriptions."""
    prefix = f"option.{request.command.name}.{request.name}"
    return command.LocaleResponse(
        name=_lookup(request.locale, f"{prefix}.name"), description=_lookup(request.locale, f"{prefix}.description")
    )


def custom_locale_provider(request: command.CustomLocaleRequest) -> str:
    """Localize arbitrary response keys requested with ``ctx.loc(...)``."""
    return _lookup(request.locale, request.key)


bot = xq.GatewayBot(token=os.environ["BOT_TOKEN"], intents=xq.Intents.GUILDS)
client = command.GatewayClient(bot, provided_locales=[xq.Locale.EN_US, xq.Locale.RU])
client.set_command_locale_provider(command_locale_provider)
client.set_option_locale_provider(option_locale_provider)
client.set_custom_locale_provider(custom_locale_provider)


@client.include
@command.slash_command("greet", "Greet someone.")
async def greet(
    ctx: command.GatewayContext, target: command.Option[xq.User, command.UserParams("Who to greet.")]
) -> None:
    """Reply using the invoking user's locale."""
    await ctx.respond(ctx.loc("greet", user=target.mention))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    _LOGGER.info("Starting localized bot")
    bot.run()
