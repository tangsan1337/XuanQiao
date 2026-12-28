import argparse
import asyncio
import json
import logging
import os
import sys
import threading
import time
import traceback
import urllib.request

TOKEN = "MzA4MjkzNjAzNTMxMjkyNjcy.DN9r_A.amogus"
TIMEOUT = float(os.environ.get("BENCH_TIMEOUT", "40"))
REST_CONCURRENCY = int(os.environ.get("BENCH_REST_CONCURRENCY", "16"))
CHANNEL_ID = "400000000000000001"


def get_stats(port: int) -> dict:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/__stats", timeout=5) as resp:
        return json.loads(resp.read())


async def run_xuanqiao(port: int, scenario: str, count: int) -> dict:
    import xuanqiao as xq
    from xuanqiao import command

    base = f"http://127.0.0.1:{port}/api/v10"
    bot = xq.GatewayBot(
        TOKEN,
        rest_url=base,
        banner=None,
        suppress_optimization_warning=True,
        logs=os.environ.get("BENCH_LOGS"),
        auto_chunk_members=False,
    )
    client = command.GatewayClient(bot, autosync=False) if scenario == "commands" else None

    done = asyncio.Event()
    state = {"processed": 0, "failed": 0, "start": 0.0, "end": 0.0}

    def mark_start() -> None:
        if state["start"] == 0.0:
            state["start"] = time.perf_counter()

    def mark_done() -> None:
        state["processed"] += 1
        if state["processed"] == count:
            state["end"] = time.perf_counter()
            done.set()

    if scenario == "messages":
        async def on_message(event: xq.MessageCreateEvent) -> None:
            mark_start()
            mark_done()

        bot.subscribe(xq.MessageCreateEvent, on_message)
    elif scenario == "members":
        async def on_member_update(event: xq.MemberUpdateEvent) -> None:
            mark_start()
            mark_done()

        bot.subscribe(xq.MemberUpdateEvent, on_member_update)
    elif scenario == "commands":
        assert client is not None

        @client.include
        @command.slash_command("bench", "Benchmark command.")
        async def bench(
            ctx: command.GatewayContext,
            text: command.Option[str, command.StrParams("Text")],
        ) -> None:
            mark_start()
            await ctx.respond(f"ok:{text}")
            mark_done()

    else:
        raise ValueError(scenario)

    async def runner() -> None:
        task = asyncio.create_task(bot.start(check_for_updates=False, startup_window_delay=5))
        try:
            await asyncio.wait_for(done.wait(), timeout=TIMEOUT)
        finally:
            await bot.close()
            try:
                await asyncio.wait_for(task, timeout=5)
            except Exception:
                task.cancel()

    await runner()

    stats = await asyncio.to_thread(get_stats, port)
    elapsed = state["end"] - state["start"]
    return {
        "elapsed_s": elapsed,
        "processed": state["processed"],
        "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
        "avg_ms": elapsed / count * 1000 if count else 0,
        "server_stats": stats,
    }


async def run_hikari(port: int, scenario: str, count: int) -> dict:
    import arc
    import hikari

    base = f"http://127.0.0.1:{port}/api/v10"
    intents = (
        hikari.Intents.ALL_UNPRIVILEGED
        | hikari.Intents.GUILD_MEMBERS
        | hikari.Intents.GUILD_PRESENCES
        | hikari.Intents.MESSAGE_CONTENT
    )
    bot = hikari.GatewayBot(
        TOKEN,
        rest_url=base,
        banner=None,
        logs=None,
        suppress_optimization_warning=True,
        auto_chunk_members=False,
        intents=intents,
    )
    client = arc.GatewayClient(bot, autosync=False) if scenario == "commands" else None
    done = asyncio.Event()
    state = {"processed": 0, "start": 0.0, "end": 0.0}

    def mark_start() -> None:
        if state["start"] == 0.0:
            state["start"] = time.perf_counter()

    def mark_done() -> None:
        state["processed"] += 1
        if state["processed"] == count:
            state["end"] = time.perf_counter()
            done.set()

    if scenario == "messages":
        async def on_message(event: hikari.MessageCreateEvent) -> None:
            mark_start()
            mark_done()

        bot.subscribe(hikari.MessageCreateEvent, on_message)
    elif scenario == "members":
        async def on_member_update(event: hikari.MemberUpdateEvent) -> None:
            mark_start()
            mark_done()

        bot.subscribe(hikari.MemberUpdateEvent, on_member_update)
    elif scenario == "commands":
        assert client is not None

        @client.include
        @arc.slash_command("bench", "Benchmark command.")
        async def bench(
            ctx: arc.GatewayContext,
            text: arc.Option[str, arc.StrParams("Text")],
        ) -> None:
            mark_start()
            await ctx.respond(f"ok:{text}")
            mark_done()
    else:
        raise ValueError(scenario)

    task = asyncio.create_task(bot.start(check_for_updates=False, startup_window_delay=5))
    try:
        await asyncio.wait_for(done.wait(), timeout=TIMEOUT)
    finally:
        await bot.close()
        try:
            await asyncio.wait_for(task, timeout=5)
        except Exception:
            task.cancel()

    stats = await asyncio.to_thread(get_stats, port)
    elapsed = state["end"] - state["start"]
    return {
        "elapsed_s": elapsed,
        "processed": state["processed"],
        "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
        "avg_ms": elapsed / count * 1000 if count else 0,
        "server_stats": stats,
    }


async def run_discordpy(port: int, scenario: str, count: int) -> dict:
    import discord
    import yarl
    from discord import app_commands

    discord.http.Route.BASE = f"http://127.0.0.1:{port}/api/v10"
    discord.gateway.DiscordWebSocket.DEFAULT_GATEWAY = yarl.URL(f"ws://127.0.0.1:{port}/gateway")
    intents = discord.Intents.all()
    client = discord.Client(intents=intents)
    tree = app_commands.CommandTree(client) if scenario == "commands" else None
    done = asyncio.Event()
    state = {"processed": 0, "start": 0.0, "end": 0.0}

    def mark_start() -> None:
        if state["start"] == 0.0:
            state["start"] = time.perf_counter()

    def mark_done() -> None:
        state["processed"] += 1
        if state["processed"] == count:
            state["end"] = time.perf_counter()
            done.set()

    if scenario == "messages":
        @client.event
        async def on_message(message: discord.Message) -> None:
            mark_start()
            mark_done()

    elif scenario == "members":
        @client.event
        async def on_member_update(before: discord.Member, after: discord.Member) -> None:
            mark_start()
            mark_done()

    elif scenario == "commands":
        assert tree is not None

        @tree.command(name="bench", description="Benchmark command.")
        async def bench(interaction: discord.Interaction, text: str) -> None:
            mark_start()
            await interaction.response.send_message(f"ok:{text}")
            mark_done()
    else:
        raise ValueError(scenario)

    task = asyncio.create_task(client.start(TOKEN))
    done_task = asyncio.create_task(done.wait())
    try:
        finished, _ = await asyncio.wait(
            {done_task, task}, timeout=TIMEOUT, return_when=asyncio.FIRST_COMPLETED
        )
        if task in finished:
            task.result()
            raise RuntimeError("client stopped before workload completed")
        if done_task not in finished:
            raise TimeoutError("benchmark timeout")
    finally:
        done_task.cancel()
        await client.close()
        try:
            await asyncio.wait_for(task, timeout=5)
        except Exception as exc:
            if task.done() and not task.cancelled() and task.exception() is not None:
                traceback.print_exception(type(exc), exc, exc.__traceback__)
            task.cancel()

    stats = await asyncio.to_thread(get_stats, port)
    elapsed = state["end"] - state["start"]
    return {
        "elapsed_s": elapsed,
        "processed": state["processed"],
        "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
        "avg_ms": elapsed / count * 1000 if count else 0,
        "server_stats": stats,
    }


async def run_nextcord(port: int, scenario: str, count: int) -> dict:
    import nextcord

    nextcord.http.Route.BASE = f"http://127.0.0.1:{port}/api/v10"
    client = nextcord.Client(intents=nextcord.Intents.all())
    done = asyncio.Event()
    state = {"processed": 0, "start": 0.0, "end": 0.0}

    def mark_start() -> None:
        if state["start"] == 0.0:
            state["start"] = time.perf_counter()

    def mark_done() -> None:
        state["processed"] += 1
        if state["processed"] == count:
            state["end"] = time.perf_counter()
            done.set()

    if scenario == "messages":
        @client.event
        async def on_message(message: nextcord.Message) -> None:
            mark_start()
            mark_done()

    elif scenario == "members":
        @client.event
        async def on_member_update(before: nextcord.Member, after: nextcord.Member) -> None:
            mark_start()
            mark_done()

    elif scenario == "commands":
        @client.slash_command(name="bench", description="Benchmark command.")
        async def bench(interaction: nextcord.Interaction, text: str) -> None:
            mark_start()
            await interaction.response.send_message(f"ok:{text}")
            mark_done()
    else:
        raise ValueError(scenario)

    task = asyncio.create_task(client.start(TOKEN))
    done_task = asyncio.create_task(done.wait())
    try:
        finished, _ = await asyncio.wait({done_task, task}, timeout=TIMEOUT, return_when=asyncio.FIRST_COMPLETED)
        if task in finished:
            task.result()
            raise RuntimeError("client stopped before workload completed")
        if done_task not in finished:
            raise TimeoutError("benchmark timeout")
    finally:
        done_task.cancel()
        try:
            await asyncio.wait_for(client.close(), timeout=2)
        except BaseException:
            pass
        try:
            await asyncio.wait_for(task, timeout=2)
        except BaseException:
            pass
        if not task.done():
            task.cancel()
            try:
                await task
            except BaseException:
                pass

    stats = await asyncio.to_thread(get_stats, port)
    elapsed = state["end"] - state["start"]
    return {
        "elapsed_s": elapsed,
        "processed": state["processed"],
        "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
        "avg_ms": elapsed / count * 1000 if count else 0,
        "server_stats": stats,
    }


async def run_pycord(port: int, scenario: str, count: int) -> dict:
    import discord

    discord.http.Route.API_BASE_URL = f"http://127.0.0.1:{port}/api/v{{API_VERSION}}"
    bot = discord.Bot(intents=discord.Intents.all())
    done = asyncio.Event()
    state = {"processed": 0, "start": 0.0, "end": 0.0}

    def mark_start() -> None:
        if state["start"] == 0.0:
            state["start"] = time.perf_counter()

    def mark_done() -> None:
        state["processed"] += 1
        if state["processed"] == count:
            state["end"] = time.perf_counter()
            done.set()

    if scenario == "messages":
        @bot.event
        async def on_message(message: discord.Message) -> None:
            mark_start()
            mark_done()

    elif scenario == "members":
        @bot.event
        async def on_member_update(before: discord.Member, after: discord.Member) -> None:
            mark_start()
            mark_done()

    elif scenario == "commands":
        @bot.slash_command(name="bench", description="Benchmark command.")
        async def bench(ctx: discord.ApplicationContext, text: str) -> None:
            mark_start()
            await ctx.respond(f"ok:{text}")
            mark_done()
    else:
        raise ValueError(scenario)

    task = asyncio.create_task(bot.start(TOKEN))
    done_task = asyncio.create_task(done.wait())
    try:
        finished, _ = await asyncio.wait({done_task, task}, timeout=TIMEOUT, return_when=asyncio.FIRST_COMPLETED)
        if task in finished:
            task.result()
            raise RuntimeError("client stopped before workload completed")
        if done_task not in finished:
            raise TimeoutError("benchmark timeout")
    finally:
        done_task.cancel()
        await bot.close()
        try:
            await asyncio.wait_for(task, timeout=5)
        except Exception:
            task.cancel()

    stats = await asyncio.to_thread(get_stats, port)
    elapsed = state["end"] - state["start"]
    return {
        "elapsed_s": elapsed,
        "processed": state["processed"],
        "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
        "avg_ms": elapsed / count * 1000 if count else 0,
        "server_stats": stats,
    }


async def run_disnake(port: int, scenario: str, count: int) -> dict:
    import disnake

    disnake.http.Route.BASE = f"http://127.0.0.1:{port}/api/v10"
    done = asyncio.Event()
    state = {"processed": 0, "start": 0.0, "end": 0.0}

    def mark_start() -> None:
        if state["start"] == 0.0:
            state["start"] = time.perf_counter()

    def mark_done() -> None:
        state["processed"] += 1
        if state["processed"] == count:
            state["end"] = time.perf_counter()
            done.set()

    if scenario == "commands":
        from disnake.ext import commands

        client = commands.Bot(command_prefix="!", intents=disnake.Intents.all())

        @client.slash_command(name="bench", description="Benchmark command.", auto_sync=False)
        async def bench(inter: disnake.ApplicationCommandInteraction, text: str) -> None:
            mark_start()
            await inter.response.send_message(f"ok:{text}")
            mark_done()
    else:
        client = disnake.Client(intents=disnake.Intents.all())
        if scenario == "messages":
            @client.event
            async def on_message(message: disnake.Message) -> None:
                mark_start()
                mark_done()
        elif scenario == "members":
            @client.event
            async def on_member_update(before: disnake.Member, after: disnake.Member) -> None:
                mark_start()
                mark_done()
        else:
            raise ValueError(scenario)

    task = asyncio.create_task(client.start(TOKEN))
    done_task = asyncio.create_task(done.wait())
    try:
        finished, _ = await asyncio.wait({done_task, task}, timeout=TIMEOUT, return_when=asyncio.FIRST_COMPLETED)
        if task in finished:
            task.result()
            raise RuntimeError("client stopped before workload completed")
        if done_task not in finished:
            raise TimeoutError("benchmark timeout")
    finally:
        done_task.cancel()
        await client.close()
        try:
            await asyncio.wait_for(task, timeout=5)
        except Exception:
            task.cancel()

    stats = await asyncio.to_thread(get_stats, port)
    elapsed = state["end"] - state["start"]
    return {
        "elapsed_s": elapsed,
        "processed": state["processed"],
        "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
        "avg_ms": elapsed / count * 1000 if count else 0,
        "server_stats": stats,
    }


async def run_interactions(port: int, scenario: str, count: int) -> dict:
    import interactions

    interactions.api.http.route.Route.BASE = f"http://127.0.0.1:{port}/api/v10"
    client = interactions.Client(token=TOKEN)
    done = asyncio.Event()
    state = {"processed": 0, "start": 0.0, "end": 0.0}

    def mark_start() -> None:
        if state["start"] == 0.0:
            state["start"] = time.perf_counter()

    def mark_done() -> None:
        state["processed"] += 1
        if state["processed"] == count:
            state["end"] = time.perf_counter()
            done.set()

    if scenario == "messages":
        @client.listen("message_create")
        async def on_message(event: interactions.api.events.MessageCreate) -> None:
            mark_start()
            mark_done()
    elif scenario == "members":
        @client.listen("member_update")
        async def on_member_update(event: interactions.api.events.MemberUpdate) -> None:
            mark_start()
            mark_done()
    elif scenario == "commands":
        @interactions.slash_command(name="bench", description="Benchmark command.")
        async def bench(ctx: interactions.SlashContext, text: str) -> None:
            mark_start()
            await ctx.respond(f"ok:{text}")
            mark_done()

        client.add_command(bench)
    else:
        raise ValueError(scenario)

    task = asyncio.create_task(client.astart(TOKEN))
    done_task = asyncio.create_task(done.wait())
    try:
        finished, _ = await asyncio.wait({done_task, task}, timeout=TIMEOUT, return_when=asyncio.FIRST_COMPLETED)
        if task in finished:
            task.result()
            raise RuntimeError("client stopped before workload completed")
        if done_task not in finished:
            raise TimeoutError("benchmark timeout")
    finally:
        done_task.cancel()
        try:
            await asyncio.wait_for(client.stop(), timeout=2)
        except BaseException:
            pass
        try:
            await asyncio.wait_for(task, timeout=2)
        except BaseException:
            pass
        if not task.done():
            task.cancel()
            try:
                await task
            except BaseException:
                pass

    stats = await asyncio.to_thread(get_stats, port)
    elapsed = state["end"] - state["start"]
    return {
        "elapsed_s": elapsed,
        "processed": state["processed"],
        "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
        "avg_ms": elapsed / count * 1000 if count else 0,
        "server_stats": stats,
    }


async def run_shoal(port: int, scenario: str, count: int) -> dict:
    import shoal
    from shoal import commands
    from shoal.rest.client import RestClient

    def rest_factory(token: shoal.rest.client.Token) -> RestClient:
        return RestClient(token, base_url=f"http://127.0.0.1:{port}/api", api_version=10)

    options = {
        "intents": shoal.Intents(0),
        "rest": rest_factory,
        "gateway_url": f"ws://127.0.0.1:{port}/gateway",
        "chunk_guilds_at_startup": False,
    }
    done = asyncio.Event()
    state = {"processed": 0, "start": 0.0, "end": 0.0}

    def mark_start() -> None:
        if state["start"] == 0.0:
            state["start"] = time.perf_counter()

    def mark_done() -> None:
        state["processed"] += 1
        if state["processed"] == count:
            state["end"] = time.perf_counter()
            done.set()

    if scenario == "commands":
        client = commands.Bot(command_prefix="!", **options)

        @client.tree.command(name="bench", description="Benchmark command.")
        async def bench(interaction: shoal.Interaction, text: str) -> None:
            mark_start()
            await interaction.response.send_message(f"ok:{text}")
            mark_done()
    else:
        client = shoal.Client(**options)
        if scenario == "messages":
            @client.listen()
            async def on_message(message: shoal.Message) -> None:
                mark_start()
                mark_done()
        elif scenario == "members":
            @client.listen()
            async def on_member_update(before: shoal.Member, after: shoal.Member) -> None:
                mark_start()
                mark_done()
        else:
            raise ValueError(scenario)

    task = asyncio.create_task(client.start(TOKEN))
    done_task = asyncio.create_task(done.wait())
    try:
        finished, _ = await asyncio.wait({done_task, task}, timeout=TIMEOUT, return_when=asyncio.FIRST_COMPLETED)
        if task in finished:
            task.result()
            raise RuntimeError("client stopped before workload completed")
        if done_task not in finished:
            raise TimeoutError("benchmark timeout")
    finally:
        done_task.cancel()
        await client.close()
        try:
            await asyncio.wait_for(task, timeout=5)
        except Exception:
            task.cancel()

    stats = await asyncio.to_thread(get_stats, port)
    elapsed = state["end"] - state["start"]
    return {
        "elapsed_s": elapsed,
        "processed": state["processed"],
        "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
        "avg_ms": elapsed / count * 1000 if count else 0,
        "server_stats": stats,
    }


async def run_discordhttp(port: int, scenario: str, count: int) -> dict:
    def worker() -> dict:
        import discord_http as dh
        from discord_http.gateway import shard as shard_module
        from discord_http.gateway.flags import Intents

        shard_module.DEFAULT_GATEWAY = dh.utils.URL(f"ws://127.0.0.1:{port}/gateway")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        client = dh.Client(
            token=TOKEN,
            api_base_url=f"http://127.0.0.1:{port}/api",
            sync=False,
            disable_http_server=True,
            intents=Intents.all(),
            loop=loop,
            logging_level=logging.WARNING,
        )
        state = {"processed": 0, "start": 0.0, "end": 0.0, "timeout": False}

        def mark_start() -> None:
            if state["start"] == 0.0:
                state["start"] = time.perf_counter()

        def mark_done() -> None:
            state["processed"] += 1
            if state["processed"] == count:
                state["end"] = time.perf_counter()
                loop.call_soon_threadsafe(loop.stop)

        def on_timeout() -> None:
            if state["processed"] < count:
                state["timeout"] = True
                loop.stop()

        if scenario == "messages":
            @client.listener("on_message_create")
            async def on_message_create(message) -> None:
                mark_start()
                mark_done()
        elif scenario == "members":
            @client.listener("on_guild_member_update")
            async def on_guild_member_update(guild, member) -> None:
                mark_start()
                mark_done()
        elif scenario == "commands":
            @client.command(name="bench", description="Benchmark command.")
            async def bench(ctx, text: str):
                mark_start()

                async def after() -> None:
                    mark_done()

                return ctx.response.send_message(f"ok:{text}", call_after=after)
        else:
            raise ValueError(scenario)

        timer = loop.call_later(TIMEOUT, on_timeout)
        try:
            client.start()
        finally:
            timer.cancel()
            try:
                loop.close()
            except Exception:
                pass

        if state["timeout"]:
            raise TimeoutError("benchmark timeout")
        stats = get_stats(port)
        elapsed = state["end"] - state["start"]
        return {
            "elapsed_s": elapsed,
            "processed": state["processed"],
            "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
            "avg_ms": elapsed / count * 1000 if count else 0,
            "server_stats": stats,
        }

    return await asyncio.to_thread(worker)


async def run_hata(port: int, scenario: str, count: int) -> dict:
    def worker() -> dict:
        import socket as socket_module

        for attr, value in (("AF_UNIX", 1), ("SO_REUSEPORT", 15)):
            if not hasattr(socket_module, attr):
                setattr(socket_module, attr, value)
        os.environ["HATA_API_ENDPOINT"] = f"http://127.0.0.1:{port}/api/v10"
        import hata

        state = {"processed": 0, "start": 0.0, "end": 0.0, "error": None}
        done = threading.Event()

        def mark_start() -> None:
            if state["start"] == 0.0:
                state["start"] = time.perf_counter()

        def mark_done() -> None:
            state["processed"] += 1
            if state["processed"] == count:
                state["end"] = time.perf_counter()
                done.set()

        client = hata.Client(TOKEN)

        if scenario == "messages":
            @client.events
            async def message_create(client, message) -> None:
                mark_start()
                mark_done()
        elif scenario == "members":
            @client.events
            async def guild_user_update(client, guild, user, old_attributes) -> None:
                mark_start()
                mark_done()
        elif scenario == "commands":
            @client.events
            async def interaction_create(client, event) -> None:
                if event.application_command_name != "bench":
                    return
                mark_start()
                text = ""
                options = getattr(event, "options", None) or []
                for option in options:
                    if option.name == "text":
                        text = option.value
                        break
                await client.interaction_response_message_create(event, f"ok:{text}")
                mark_done()
        else:
            raise ValueError(scenario)

        started = client.start()
        if started is not True:
            raise RuntimeError("hata client failed to start")
        try:
            if not done.wait(TIMEOUT):
                raise TimeoutError("benchmark timeout")
        finally:
            client.stop()

        stats = get_stats(port)
        elapsed = state["end"] - state["start"]
        return {
            "elapsed_s": elapsed,
            "processed": state["processed"],
            "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
            "avg_ms": elapsed / count * 1000 if count else 0,
            "server_stats": stats,
        }

    return await asyncio.to_thread(worker)


async def drive_rest(count: int, send) -> dict:
    queue: asyncio.Queue[int] = asyncio.Queue()
    for i in range(count):
        queue.put_nowait(i)
    state = {"processed": 0, "start": 0.0, "end": 0.0}

    def mark_start() -> None:
        if state["start"] == 0.0:
            state["start"] = time.perf_counter()

    def mark_done() -> None:
        state["processed"] += 1
        if state["processed"] == count:
            state["end"] = time.perf_counter()

    async def worker() -> None:
        while True:
            try:
                index = queue.get_nowait()
            except asyncio.QueueEmpty:
                return
            mark_start()
            await send(f"benchmark rest {index}")
            mark_done()

    await asyncio.gather(*(asyncio.create_task(worker()) for _ in range(min(REST_CONCURRENCY, count))))
    elapsed = state["end"] - state["start"]
    return {
        "elapsed_s": elapsed,
        "processed": state["processed"],
        "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
        "avg_ms": elapsed / count * 1000 if count else 0,
    }


async def finish_rest(result: dict, port: int) -> dict:
    result["server_stats"] = await asyncio.to_thread(get_stats, port)
    return result


async def run_rest_xuanqiao(port: int, count: int) -> dict:
    import xuanqiao as xq

    app = xq.RESTApp(
        url=f"http://127.0.0.1:{port}/api/v10",
        max_rate_limit=300.0,
        max_retries=3,
    )
    await app.start()
    try:
        async with app.acquire(TOKEN, "Bot") as client:
            async def send(content: str) -> None:
                await client.create_message(int(CHANNEL_ID), content)

            result = await drive_rest(count, send)
    finally:
        await app.close()
    return await finish_rest(result, port)


async def run_rest_hikari(port: int, count: int) -> dict:
    import hikari

    app = hikari.RESTApp(
        url=f"http://127.0.0.1:{port}/api/v10",
        max_rate_limit=300.0,
        max_retries=3,
    )
    await app.start()
    try:
        async with app.acquire(TOKEN, "Bot") as client:
            async def send(content: str) -> None:
                await client.create_message(int(CHANNEL_ID), content)

            result = await drive_rest(count, send)
    finally:
        await app.close()
    return await finish_rest(result, port)


async def run_rest_discordpy(port: int, count: int) -> dict:
    import discord

    discord.http.Route.BASE = f"http://127.0.0.1:{port}/api/v10"
    client = discord.Client(intents=discord.Intents.none())
    await client.login(TOKEN)
    try:
        async def send(content: str) -> None:
            params = discord.http.handle_message_parameters(content=content)
            await client.http.send_message(int(CHANNEL_ID), params=params)

        result = await drive_rest(count, send)
    finally:
        await client.close()
    return await finish_rest(result, port)


async def run_rest_discordpy_fork(lib: str, port: int, count: int) -> dict:
    if lib == "disnake":
        import disnake as mod
        mod.http.Route.BASE = f"http://127.0.0.1:{port}/api/v10"
        client = mod.Client(intents=mod.Intents.none())
    elif lib == "nextcord":
        import nextcord as mod
        mod.http.Route.BASE = f"http://127.0.0.1:{port}/api/v10"
        client = mod.Client(intents=mod.Intents.none())
    elif lib == "pycord":
        import discord as mod
        mod.http.Route.API_BASE_URL = f"http://127.0.0.1:{port}/api/v{{API_VERSION}}"
        client = mod.Client(intents=mod.Intents.none())
    else:
        raise ValueError(lib)
    await client.login(TOKEN)
    try:
        async def send(content: str) -> None:
            await client.http.send_message(int(CHANNEL_ID), content)

        result = await drive_rest(count, send)
    finally:
        await client.close()
    return await finish_rest(result, port)


async def run_rest_interactions(port: int, count: int) -> dict:
    import interactions
    from interactions.api.http.http_client import HTTPClient

    interactions.api.http.route.Route.BASE = f"http://127.0.0.1:{port}/api/v10"
    http = HTTPClient()
    await http.login(TOKEN)
    try:
        async def send(content: str) -> None:
            await http.create_message({"content": content}, CHANNEL_ID)

        result = await drive_rest(count, send)
    finally:
        try:
            await asyncio.wait_for(http.close(), timeout=2)
        except BaseException:
            pass
    return await finish_rest(result, port)


async def run_rest_shoal(port: int, count: int) -> dict:
    from shoal.payloads.message import CreateMessageParams
    from shoal.rest.client import RestClient, Token

    rest = RestClient(Token.bot(TOKEN), base_url=f"http://127.0.0.1:{port}/api", api_version=10)
    try:
        async def send(content: str) -> None:
            await rest.messages.create(int(CHANNEL_ID), CreateMessageParams(content=content))

        result = await drive_rest(count, send)
    finally:
        try:
            await rest.close()
        except BaseException:
            pass
    return await finish_rest(result, port)


async def run_rest_discordhttp(port: int, count: int) -> dict:
    def worker() -> dict:
        import discord_http as dh

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        client = dh.Client(
            token=TOKEN,
            api_base_url=f"http://127.0.0.1:{port}/api",
            sync=False,
            disable_http_server=True,
            loop=loop,
            logging_level=logging.WARNING,
        )
        try:
            loop.run_until_complete(client._fetch_application())

            async def send(content: str) -> None:
                await client.state.query(
                    "POST",
                    f"/channels/{CHANNEL_ID}/messages",
                    json={"content": content},
                    res_method="json",
                )

            result = loop.run_until_complete(drive_rest(count, send))
            result["server_stats"] = get_stats(port)
            return result
        finally:
            try:
                loop.run_until_complete(client.state.http._close_session())
            except Exception:
                pass
            try:
                loop.close()
            except Exception:
                pass

    return await asyncio.to_thread(worker)


async def run_rest_hata(port: int, count: int) -> dict:
    def worker() -> dict:
        import socket as socket_module

        for attr, value in (("AF_UNIX", 1), ("SO_REUSEPORT", 15)):
            if not hasattr(socket_module, attr):
                setattr(socket_module, attr, value)
        os.environ["HATA_API_ENDPOINT"] = f"http://127.0.0.1:{port}/api/v10"
        import hata
        from hata import KOKORO
        from scarletio import Task, run_coroutine

        client = hata.Client(TOKEN)

        async def main_rest() -> dict:
            state = {"processed": 0, "start": 0.0, "end": 0.0}
            workers = min(REST_CONCURRENCY, count)

            def mark_start() -> None:
                if state["start"] == 0.0:
                    state["start"] = time.perf_counter()

            def mark_done() -> None:
                state["processed"] += 1
                if state["processed"] == count:
                    state["end"] = time.perf_counter()

            async def worker(offset: int, step: int) -> None:
                for index in range(offset, count, step):
                    mark_start()
                    await client.message_create(int(CHANNEL_ID), f"benchmark rest {index}")
                    mark_done()

            tasks = [Task(KOKORO, worker(i, workers)) for i in range(workers)]
            for task in tasks:
                await task
            elapsed = state["end"] - state["start"]
            return {
                "elapsed_s": elapsed,
                "processed": state["processed"],
                "ops_per_s": count / elapsed if elapsed > 0 else float("inf"),
                "avg_ms": elapsed / count * 1000 if count else 0,
            }

        result = run_coroutine(main_rest(), KOKORO)
        result["server_stats"] = get_stats(port)
        return result

    return await asyncio.to_thread(worker)


async def dispatch(lib: str, port: int, scenario: str, count: int) -> dict:
    if scenario == "rest":
        if lib == "xuanqiao":
            return await run_rest_xuanqiao(port, count)
        if lib == "hikari":
            return await run_rest_hikari(port, count)
        if lib == "discordpy":
            return await run_rest_discordpy(port, count)
        if lib in {"disnake", "nextcord", "pycord"}:
            return await run_rest_discordpy_fork(lib, port, count)
        if lib == "interactions":
            return await run_rest_interactions(port, count)
        if lib == "shoal":
            return await run_rest_shoal(port, count)
        if lib == "discordhttp":
            return await run_rest_discordhttp(port, count)
        if lib == "hata":
            return await run_rest_hata(port, count)
        raise ValueError(f"unsupported library: {lib}")
    if lib == "xuanqiao":
        return await run_xuanqiao(port, scenario, count)
    if lib == "hikari":
        return await run_hikari(port, scenario, count)
    if lib == "discordpy":
        return await run_discordpy(port, scenario, count)
    if lib == "nextcord":
        return await run_nextcord(port, scenario, count)
    if lib == "pycord":
        return await run_pycord(port, scenario, count)
    if lib == "disnake":
        return await run_disnake(port, scenario, count)
    if lib == "interactions":
        return await run_interactions(port, scenario, count)
    if lib == "shoal":
        return await run_shoal(port, scenario, count)
    if lib == "discordhttp":
        return await run_discordhttp(port, scenario, count)
    if lib == "hata":
        return await run_hata(port, scenario, count)
    raise ValueError(f"unsupported library: {lib}")


def main() -> None:
    if os.environ.get("BENCH_DEBUG"):
        logging.basicConfig(level=logging.DEBUG)
    parser = argparse.ArgumentParser()
    parser.add_argument("--lib", required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--count", type=int, default=1000)
    args = parser.parse_args()
    started = time.perf_counter()
    try:
        result = asyncio.run(dispatch(args.lib, args.port, args.scenario, args.count))
    except Exception as exc:
        traceback.print_exc()
        result = {"error": f"{type(exc).__name__}: {exc}"}
    result["library"] = args.lib
    result["scenario"] = args.scenario
    result["count"] = args.count
    result["wall_s"] = time.perf_counter() - started
    print("BENCH_RESULT " + json.dumps(result), flush=True)
    if args.lib == "hata":
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(0)


if __name__ == "__main__":
    main()
