"""Run one library/scenario benchmark for debugging."""

from __future__ import annotations

import json
import os
import subprocess
import sys

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))


def _host_python() -> str:
    return os.environ.get("BENCH_HOST_PYTHON") or sys.executable


def _python_for(lib: str) -> str:
    override = os.environ.get("BENCH_PY_OVERRIDE")
    if override:
        return override
    venv_root = os.environ.get("BENCH_VENV_ROOT") or BENCH_DIR
    bindir = "Scripts" if os.name == "nt" else "bin"
    executable = "python.exe" if os.name == "nt" else "python"
    return os.path.join(venv_root, f".venv-{lib}", bindir, executable)


def main() -> None:
    lib = sys.argv[1]
    scenario = sys.argv[2]
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    server = subprocess.Popen(
        [_host_python(), os.path.join(BENCH_DIR, "mock_server.py"), "--scenario", scenario, "--count", str(count)],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        line = server.stdout.readline()
        port = json.loads(line)["port"]
        proc = subprocess.run(
            [
                _python_for(lib),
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
            timeout=float(os.environ.get("BENCH_SUBPROCESS_TIMEOUT", "60")),
        )
        print("RC", proc.returncode)
        print(proc.stdout[-4000:])
        if proc.stderr:
            print("STDERR:", proc.stderr[-4000:])
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()


if __name__ == "__main__":
    main()
