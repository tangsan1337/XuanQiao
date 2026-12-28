import argparse
import contextlib
import gc
import json
import os
import platform
import statistics
import time
from typing import Any

TOKEN = "MzA4MjkzNjAzNTMxMjkyNjcy.DN9r_A.amogus"


def _devnull_redirect():
    sink = open(os.devnull, "w", encoding="utf-8")
    return sink


def _load_adapter(name: str) -> dict[str, Any]:
    if name == "xuanqiao":
        import xuanqiao as mod
        from xuanqiao import command

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                colour=0x5865F2,
                url="https://example.com",
            )
            embed.add_field(name="field", value="value", inline=True)
            embed.set_footer(text="footer")
            embed.set_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permissions(104324673)
            mask = mod.Permissions(8)
            return (perms | mask).value, (perms & mask).value

        def command_setup():
            with open(os.devnull, "w", encoding="utf-8") as sink:
                with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
                    bot = mod.GatewayBot(TOKEN, banner=None, suppress_optimization_warning=True)
                    client = command.GatewayClient(bot, autosync=False)
            return client

        def register_commands(client: Any, prefix: str, count: int) -> None:
            for i in range(count):
                async def callback(
                    ctx: command.GatewayContext,
                    text: command.Option[str, command.StrParams("Text")],
                ) -> None:
                    pass

                client.include(command.slash_command(f"{prefix}{i}", "Benchmark command")(callback))

        return {
            "version": mod.__version__,
            "embed": embed_factory,
            "permissions_ops": permissions_ops,
            "command_setup": command_setup,
            "register_commands": register_commands,
        }

    if name == "hikari":
        import arc
        import hikari as mod

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                colour=0x5865F2,
                url="https://example.com",
            )
            embed.add_field(name="field", value="value", inline=True)
            embed.set_footer(text="footer")
            embed.set_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permissions(104324673)
            mask = mod.Permissions(8)
            return (perms | mask).value, (perms & mask).value

        def command_setup():
            with open(os.devnull, "w", encoding="utf-8") as sink:
                with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
                    bot = mod.GatewayBot(TOKEN)
                    client = arc.GatewayClient(bot, autosync=False)
            return client

        def register_commands(client: Any, prefix: str, count: int) -> None:
            for i in range(count):
                async def callback(
                    ctx: arc.GatewayContext,
                    text: arc.Option[str, arc.StrParams("Text")],
                ) -> None:
                    pass

                client.include(arc.slash_command(f"{prefix}{i}", "Benchmark command")(callback))

        return {
            "version": f"hikari {mod.__version__} / hikari-arc 2.3.2",
            "embed": embed_factory,
            "permissions_ops": permissions_ops,
            "command_setup": command_setup,
            "register_commands": register_commands,
        }

    if name == "discordpy":
        import discord as mod
        from discord import app_commands

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                colour=0x5865F2,
                url="https://example.com",
            )
            embed.add_field(name="field", value="value", inline=True)
            embed.set_footer(text="footer")
            embed.set_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permissions(104324673)
            mask = mod.Permissions(8)
            return (perms | mask).value, (perms & mask).value

        def command_setup():
            client = mod.Client(intents=mod.Intents.default())
            return client, app_commands.CommandTree(client)

        def register_commands(env: Any, prefix: str, count: int) -> None:
            _client, tree = env
            for i in range(count):
                async def callback(interaction: mod.Interaction, text: str) -> None:
                    pass

                tree.command(name=f"{prefix}{i}", description="Benchmark command")(callback)

        return {
            "version": mod.__version__,
            "embed": embed_factory,
            "permissions_ops": permissions_ops,
            "command_setup": command_setup,
            "register_commands": register_commands,
        }

    if name == "discordhttp":
        import discord_http as mod

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                colour=0x5865F2,
                url="https://example.com",
            )
            embed.add_field(name="field", value="value", inline=True)
            embed.set_footer(text="footer")
            embed.set_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permissions(104324673)
            mask = mod.Permissions(8)
            return (perms | mask).value, (perms & mask).value

        def command_setup():
            return mod.Client(
                token=TOKEN,
                guild_id=123,
                sync=False,
                disable_http_server=True,
                disable_default_get_path=True,
                logging_level=50,
            )

        def register_commands(client: Any, prefix: str, count: int) -> None:
            for i in range(count):
                async def callback(ctx: mod.commands.Interaction, text: str) -> None:
                    pass

                client.command(name=f"{prefix}{i}", description="Benchmark command")(callback)

        return {
            "version": mod.__version__ if hasattr(mod, "__version__") else "3.4.0",
            "embed": embed_factory,
            "permissions_ops": permissions_ops,
            "command_setup": command_setup,
            "register_commands": register_commands,
        }

    if name == "shoal":
        import shoal as mod
        from shoal import app_commands, commands

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                colour=0x5865F2,
                url="https://example.com",
            )
            embed.add_field(name="field", value="value", inline=True)
            embed.set_footer(text="footer")
            embed.set_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permissions(104324673)
            mask = mod.Permissions(8)
            return int(perms | mask), int(perms & mask)

        def command_setup():
            bot = commands.Bot(command_prefix="!", intents=mod.Intents(0))
            return bot, app_commands.CommandTree(bot)

        def register_commands(env: Any, prefix: str, count: int) -> None:
            _bot, tree = env
            for i in range(count):
                async def callback(interaction: mod.Interaction, text: str) -> None:
                    pass

                tree.command(name=f"{prefix}{i}", description="Benchmark command")(callback)

        return {
            "version": mod.__version__,
            "embed": embed_factory,
            "permissions_ops": permissions_ops,
            "command_setup": command_setup,
            "register_commands": register_commands,
        }

    if name == "hata":
        import socket

        for attr, value in (("AF_UNIX", 1), ("SO_REUSEPORT", 15)):
            if not hasattr(socket, attr):
                setattr(socket, attr, value)
        import hata as mod

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                color=0x5865F2,
                url="https://example.com",
            )
            embed.add_field("field", "value", inline=True)
            embed.add_footer(text="footer")
            embed.add_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permission(104324673)
            mask = mod.Permission(8)
            return int(perms | mask), int(perms & mask)

        return {
            "version": "1.3.102 (Python 3.11)",
            "embed": embed_factory,
            "permissions_ops": permissions_ops,
        }

    if name == "disnake":
        import disnake as mod

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                colour=0x5865F2,
                url="https://example.com",
            )
            embed.add_field(name="field", value="value", inline=True)
            embed.set_footer(text="footer")
            embed.set_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permissions(104324673)
            mask = mod.Permissions(8)
            return (perms | mask).value, (perms & mask).value

        return {"version": mod.__version__, "embed": embed_factory, "permissions_ops": permissions_ops}

    if name == "nextcord":
        import nextcord as mod

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                colour=0x5865F2,
                url="https://example.com",
            )
            embed.add_field(name="field", value="value", inline=True)
            embed.set_footer(text="footer")
            embed.set_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permissions(104324673)
            mask = mod.Permissions(8)
            return perms.value | mask.value, perms.value & mask.value

        def command_setup():
            return mod.Client(intents=mod.Intents.default())

        def register_commands(client: Any, prefix: str, count: int) -> None:
            for i in range(count):
                async def callback(interaction: mod.Interaction, text: str) -> None:
                    pass

                client.slash_command(name=f"{prefix}{i}", description="Benchmark command")(callback)

        return {
            "version": mod.__version__,
            "embed": embed_factory,
            "permissions_ops": permissions_ops,
            "command_setup": command_setup,
            "register_commands": register_commands,
        }

    if name == "pycord":
        import discord as mod

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                colour=0x5865F2,
                url="https://example.com",
            )
            embed.add_field(name="field", value="value", inline=True)
            embed.set_footer(text="footer")
            embed.set_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permissions(104324673)
            mask = mod.Permissions(8)
            return (perms | mask).value, (perms & mask).value

        def command_setup():
            return mod.Bot(intents=mod.Intents.default())

        def register_commands(bot: Any, prefix: str, count: int) -> None:
            for i in range(count):
                async def callback(ctx: Any, text: str) -> None:
                    pass

                bot.slash_command(name=f"{prefix}{i}", description="Benchmark command")(callback)

        return {
            "version": mod.__version__,
            "embed": embed_factory,
            "permissions_ops": permissions_ops,
            "command_setup": command_setup,
            "register_commands": register_commands,
        }

    if name == "interactions":
        import interactions as mod

        def embed_factory():
            embed = mod.Embed(
                title="Benchmark",
                description="A representative message description",
                color=0x5865F2,
                url="https://example.com",
            )
            embed.add_field("field", "value", inline=True)
            embed.set_footer(text="footer")
            embed.set_author(name="author")
            return embed

        def permissions_ops():
            perms = mod.Permissions(104324673)
            mask = mod.Permissions(8)
            return (perms | mask).value, (perms & mask).value

        def command_setup():
            return mod.Client(token="x")

        def register_commands(client: Any, prefix: str, count: int) -> None:
            for i in range(count):
                async def callback(ctx: mod.SlashContext, text: str) -> None:
                    pass

                cmd = mod.slash_command(name=f"{prefix}{i}", description="Benchmark command")(callback)
                client.add_command(cmd)

        return {
            "version": getattr(mod, "__version__", "unknown"),
            "embed": embed_factory,
            "permissions_ops": permissions_ops,
            "command_setup": command_setup,
            "register_commands": register_commands,
        }

    raise SystemExit(f"unknown library: {name}")


def _measure(func: Any, *, repeat: int, number: int, warmup: int = 2) -> dict[str, Any]:
    for _ in range(warmup):
        func()
    gc.collect()
    times: list[float] = []
    for _ in range(repeat):
        gc.collect()
        start = time.perf_counter()
        for _ in range(number):
            func()
        times.append(time.perf_counter() - start)
    median = statistics.median(times)
    best = min(times)
    return {
        "iterations": number,
        "median_s": median,
        "best_s": best,
        "median_ops_per_s": number / median,
        "best_ops_per_s": number / best,
        "samples_s": times,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lib", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()

    adapter = _load_adapter(args.lib)
    result: dict[str, Any] = {
        "library": args.lib,
        "version": adapter["version"],
        "python": platform.python_version(),
        "platform": platform.platform(),
        "benchmarks": {},
    }

    embed_n = 3000
    result["benchmarks"]["embed_build"] = _measure(adapter["embed"], repeat=7, number=embed_n)

    perm_n = 500000
    result["benchmarks"]["permissions_ops"] = _measure(adapter["permissions_ops"], repeat=5, number=perm_n)

    if "command_setup" in adapter:
        command_n = 80
        repeat = 5
        warmup = 2
        samples: list[float] = []
        for run in range(warmup + repeat):
            env = adapter["command_setup"]()
            prefix = f"b{run}_"
            start = time.perf_counter()
            adapter["register_commands"](env, prefix, command_n)
            elapsed = time.perf_counter() - start
            if run >= warmup:
                samples.append(elapsed)
        median = statistics.median(samples)
        best = min(samples)
        result["benchmarks"]["command_register"] = {
            "iterations": command_n,
            "median_s": median,
            "best_s": best,
            "median_ops_per_s": command_n / median,
            "best_ops_per_s": command_n / best,
            "samples_s": samples,
        }

    output = json.dumps(result, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(output)
    else:
        print(output)


if __name__ == "__main__":
    main()
