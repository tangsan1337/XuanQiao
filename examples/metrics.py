# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
"""Expose Prometheus metrics and record a custom command counter.

Run with ``python examples/metrics.py`` after setting ``BOT_TOKEN``. The Prometheus
endpoint listens on ``METRICS_HOST``:``METRICS_PORT`` (default ``127.0.0.1:9090``)
and serves ``GET /metrics`` in the Prometheus text format.
"""

from __future__ import annotations

import asyncio
import logging
import os

from aiohttp import web

import xuanqiao

_LOGGER = logging.getLogger("xuanqiao.example.metrics")

bot = xuanqiao.GatewayBot(token=os.environ["BOT_TOKEN"])
commands_total = bot.metrics.counter(
    "xuanqiao_example_commands_total", "Example !ping commands handled", label_names=("command",)
)


@bot.listen()
async def on_message(event: xuanqiao.MessageCreateEvent) -> None:
    """Count and answer example !ping commands."""
    if event.is_human and event.content == "!ping":
        commands_total.inc({"command": "ping"})
        await event.message.respond("Pong!")


async def handle_metrics(_request: web.Request) -> web.Response:
    """Serve the registry in the Prometheus text exposition format."""
    body = await asyncio.to_thread(bot.metrics.render)
    return web.Response(body=body.encode("utf-8"), headers={"Content-Type": "text/plain; version=0.0.4; charset=utf-8"})


async def main() -> None:
    """Start the metrics HTTP server and the gateway bot together."""
    host = os.environ.get("METRICS_HOST", "127.0.0.1")
    port = int(os.environ.get("METRICS_PORT", "9090"))
    app = web.Application()
    app.router.add_get("/metrics", handle_metrics)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host, port)
    await site.start()
    _LOGGER.info("Prometheus metrics available at http://%s:%s/metrics", host, port)

    try:
        await bot.start()
        await bot.join()
    finally:
        if bot.is_alive:
            await bot.close()
        await runner.cleanup()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
