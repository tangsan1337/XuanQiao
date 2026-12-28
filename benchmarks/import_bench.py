"""Measure module import time in each per-library virtualenv."""

from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))
LIBS = {
    "xuanqiao": ["xuanqiao", "xuanqiao.command"],
    "hikari": ["hikari", "arc"],
    "discordpy": ["discord", "discord.ext.commands"],
    "discordhttp": ["discord_http", "discord_http.commands"],
    "shoal": ["shoal", "shoal.commands", "shoal.app_commands"],
    "disnake": ["disnake", "disnake.ext.commands"],
    "nextcord": ["nextcord", "nextcord.ext.commands"],
    "pycord": ["discord", "discord.ext.commands"],
    "interactions": ["interactions"],
    "hata": ["hata"],
}
RUNS = 9


def _python_for(lib: str) -> str:
    override = os.environ.get(f"BENCH_PY_{lib.upper()}") or os.environ.get("BENCH_PY_OVERRIDE")
    if override:
        return override
    venv_root = os.environ.get("BENCH_VENV_ROOT") or BENCH_DIR
    bindir = "Scripts" if os.name == "nt" else "bin"
    executable = "python.exe" if os.name == "nt" else "python"
    return os.path.join(venv_root, f".venv-{lib}", bindir, executable)


def measure(py: str, module: str, *, shim: bool = False) -> dict[str, object]:
    setup = ""
    if shim:
        setup = (
            "import socket; "
            "[setattr(socket, a, v) for a, v in (('AF_UNIX', 1), ('SO_REUSEPORT', 15)) if not hasattr(socket, a)]; "
        )
    code = (
        "import importlib, time; "
        + setup
        + "t = time.perf_counter(); "
        + f"importlib.import_module({module!r}); "
        + "print(time.perf_counter() - t)"
    )
    samples: list[float] = []
    for _ in range(RUNS):
        proc = subprocess.run([py, "-c", code], capture_output=True, text=True, check=True)
        samples.append(float(proc.stdout.strip().splitlines()[-1]))
    return {
        "median_s": statistics.median(samples),
        "min_s": min(samples),
        "samples_s": samples,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=os.path.join(os.getcwd(), "import_results.json"))
    args = parser.parse_args()

    results = {}
    for lib, modules in LIBS.items():
        py = _python_for(lib)
        results[lib] = {module: measure(py, module, shim=(lib == "hata")) for module in modules}
        print(lib, {m: round(float(v["median_s"]), 4) for m, v in results[lib].items()})
    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)


if __name__ == "__main__":
    main()
