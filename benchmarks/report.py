"""Print microbenchmark and import-time report from result JSON files."""

from __future__ import annotations

import json
import os
from pathlib import Path

BENCH = Path(os.environ.get("BENCH_RESULTS_DIR", os.getcwd()))
LIBS = [
    "xuanqiao",
    "hikari",
    "discordpy",
    "discordhttp",
    "shoal",
    "disnake",
    "nextcord",
    "pycord",
    "interactions",
    "hata",
]
LABELS = {
    "xuanqiao": "XuanQiao",
    "hikari": "Hikari + Arc",
    "discordpy": "discord.py",
    "discordhttp": "discord.http",
    "shoal": "Shoal",
    "disnake": "disnake",
    "nextcord": "nextcord",
    "pycord": "py-cord",
    "interactions": "interactions.py",
    "hata": "hata*",
}
BENCH_LABELS = {
    "embed_build": "Embed build",
    "permissions_ops": "Permissions construct + OR/AND",
    "command_register": "Slash command registration",
}
IMPORT_LABELS = {
    "xuanqiao": ("xuanqiao", "xuanqiao.command"),
    "hikari": ("hikari", "arc"),
    "discordpy": ("discord", "discord.ext.commands"),
    "discordhttp": ("discord_http", "discord_http.commands"),
    "shoal": ("shoal", "shoal.commands + app_commands"),
    "disnake": ("disnake", "disnake.ext.commands"),
    "nextcord": ("nextcord", "nextcord.ext.commands"),
    "pycord": ("discord", "discord.ext.commands"),
    "interactions": ("interactions", None),
    "hata": ("hata (py3.11*)", None),
}


def fmt(n: float) -> str:
    return f"{n:,.0f}"


def main() -> None:
    results = {
        lib: json.loads((BENCH / f"result-{lib}.json").read_text(encoding="utf-8"))
        for lib in LIBS
        if (BENCH / f"result-{lib}.json").exists()
    }
    imports_path = BENCH / "import_results.json"
    imports = json.loads(imports_path.read_text(encoding="utf-8")) if imports_path.exists() else {}

    print("## Versions\n")
    for lib, data in results.items():
        print(f"- **{LABELS[lib]}**: {data['version']} (Python {data['python']})")

    print("\n## Microbenchmarks (median ops/s, higher is better)\n")
    header = "| Library | " + " | ".join(BENCH_LABELS.values()) + " |"
    sep = "|---|" + "---:|" * len(BENCH_LABELS)
    print(header)
    print(sep)
    for lib, data in results.items():
        cells = []
        for key in BENCH_LABELS:
            b = data["benchmarks"].get(key)
            cells.append(fmt(b["median_ops_per_s"]) if b else "—")
        print(f"| {LABELS[lib]} | " + " | ".join(cells) + " |")

    print("\n## Relative to XuanQiao (median ops/s)\n")
    xq = results.get("xuanqiao", {})
    print("| Library | " + " | ".join(BENCH_LABELS.values()) + " |")
    print(sep)
    for lib, data in results.items():
        cells = []
        for key in BENCH_LABELS:
            b = data["benchmarks"].get(key)
            xqb = xq.get("benchmarks", {}).get(key)
            if b and xqb:
                cells.append(f"{b['median_ops_per_s'] / xqb['median_ops_per_s'] * 100:.1f}%")
            else:
                cells.append("—")
        print(f"| {LABELS[lib]} | " + " | ".join(cells) + " |")

    if imports:
        print("\n## Import time (median ms, lower is better)\n")
        print("| Library | Core import | Command/framework import |")
        print("|---|---:|---:|")
        for lib in LIBS:
            row = imports.get(lib, {})
            items = list(row.items())
            if not items:
                continue
            first, second = IMPORT_LABELS[lib]
            core = items[0][1]["median_s"] * 1000
            if second is not None and len(items) > 1:
                cmd = items[1][1]["median_s"] * 1000
                for candidate in items[1:]:
                    name, value = candidate
                    if "commands" in name or "app_commands" in name:
                        cmd = value["median_s"] * 1000
            else:
                cmd = None
            print(f"| {LABELS[lib]} | {core:.1f} ms | {f'{cmd:.1f} ms' if cmd else '—'} |")


if __name__ == "__main__":
    main()
