"""Run the application-level Discord library benchmark against the local mock server."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))

LIBS = [
    "xuanqiao",
    "hikari",
    "discordpy",
    "nextcord",
    "pycord",
    "disnake",
    "interactions",
    "shoal",
    "discordhttp",
    "hata",
]

DEFAULT_COUNTS = {
    "messages": 3000,
    "members": 3000,
    "commands": 100,
    "rest": 200,
}


def _host_python() -> str:
    return os.environ.get("BENCH_HOST_PYTHON") or sys.executable


def _python_for(lib: str) -> str:
    override = os.environ.get(f"BENCH_PY_{lib.upper()}") or os.environ.get("BENCH_PY_OVERRIDE")
    if override:
        return override
    venv_root = os.environ.get("BENCH_VENV_ROOT") or BENCH_DIR
    bindir = "Scripts" if os.name == "nt" else "bin"
    executable = "python.exe" if os.name == "nt" else "python"
    return os.path.join(venv_root, f".venv-{lib}", bindir, executable)


def run_once(lib: str, scenario: str, count: int, timeout: float) -> dict:
    host_python = _host_python()
    server = subprocess.Popen(
        [host_python, os.path.join(BENCH_DIR, "mock_server.py"), "--scenario", scenario, "--count", str(count)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        line = server.stdout.readline()
        if not line:
            raise RuntimeError("mock server failed to start: " + server.stderr.read())
        port = json.loads(line)["port"]
        py = _python_for(lib)
        env = os.environ.copy()
        env.setdefault("BENCH_TIMEOUT", "40")
        env.setdefault("BENCH_REST_CONCURRENCY", "16")
        started = time.perf_counter()
        proc = subprocess.run(
            [
                py,
                os.path.join(BENCH_DIR, "runner.py"),
                "--lib",
                lib,
                "--port",
                str(port),
                "--scenario",
                scenario,
                "--count",
                str(count),
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        wall = time.perf_counter() - started
        record: dict
        parsed = None
        for out_line in proc.stdout.splitlines():
            if out_line.startswith("BENCH_RESULT "):
                parsed = json.loads(out_line.removeprefix("BENCH_RESULT "))
        if parsed is None:
            record = {
                "library": lib,
                "scenario": scenario,
                "count": count,
                "error": f"no BENCH_RESULT (rc={proc.returncode})",
                "stdout": proc.stdout[-2000:],
                "stderr": proc.stderr[-3000:],
            }
        else:
            record = parsed
            if proc.returncode != 0:
                record.setdefault("warning", f"returncode={proc.returncode}")
        record["process_wall_s"] = wall
        return record
    except subprocess.TimeoutExpired as exc:
        return {
            "library": lib,
            "scenario": scenario,
            "count": count,
            "error": f"timeout after {timeout}s",
            "stdout": (exc.stdout or "")[-1000:] if isinstance(exc.stdout, str) else "",
            "stderr": (exc.stderr or "")[-2000:] if isinstance(exc.stderr, str) else "",
        }
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--libs", nargs="*", default=LIBS)
    parser.add_argument("--scenarios", nargs="*", default=list(DEFAULT_COUNTS))
    parser.add_argument("--reps", type=int, default=3)
    parser.add_argument("--counts", nargs="*", default=None, help="override counts like messages=3000")
    parser.add_argument("--timeout", type=float, default=90.0)
    parser.add_argument("--output", default=os.path.join(os.getcwd(), "app_results.json"))
    parser.add_argument("--round-robin", action="store_true", help="run rep-major order and alternate library order")
    args = parser.parse_args()

    counts = dict(DEFAULT_COUNTS)
    for item in args.counts or []:
        name, value = item.split("=", 1)
        counts[name] = int(value)

    results: dict = {}
    if os.path.exists(args.output):
        try:
            with open(args.output, "r", encoding="utf-8") as fh:
                results = json.load(fh)
        except Exception:
            results = {}

    def execute(lib: str, scenario: str) -> None:
        key = f"{lib}:{scenario}"
        results.setdefault(key, [])
        if len(results[key]) >= args.reps:
            return
        print(f"run {key} [{len(results[key]) + 1}/{args.reps}] count={counts[scenario]}", flush=True)
        record = run_once(lib, scenario, counts[scenario], args.timeout)
        record["rep"] = len(results[key]) + 1
        results[key].append(record)
        with open(args.output, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=2)
        status = record.get("error") or f"{record.get('ops_per_s', 0):.1f} ops/s"
        print(f"  -> {status}", flush=True)

    if args.round_robin:
        for rep_index in range(args.reps):
            order = list(args.libs)
            if rep_index % 2 == 1:
                order.reverse()
            for scenario in args.scenarios:
                for lib in order:
                    execute(lib, scenario)
    else:
        for lib in args.libs:
            for scenario in args.scenarios:
                key = f"{lib}:{scenario}"
                while len(results.get(key, [])) < args.reps:
                    execute(lib, scenario)


if __name__ == "__main__":
    main()
