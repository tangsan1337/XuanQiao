# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

from __future__ import annotations
import importlib.util
import subprocess
import sys
import textwrap
import time
import typing as t
from pathlib import Path
import pytest

pytestmark = pytest.mark.skipif(
    importlib.util.find_spec("watchfiles") is None, reason='watchfiles is not installed; install "xuanqiao[dev]"'
)
_MAIN = '\nimport asyncio\n\nimport xuanqiao\nfrom xuanqiao import command as cmd\n\n\ndef main() -> None:\n    client = cmd.RESTClient(xuanqiao.RESTBot("token"))\n    client.load_extensions_from("extensions")\n\n    handle = cmd.dev.enable_hot_reload(\n        client,\n        paths=["extensions"],\n        debounce=0.05,\n        sync_commands=False,\n    )\n\n    async def run() -> None:\n        handle.start()\n        await asyncio.sleep(120)\n\n    asyncio.run(run())\n\n\nif __name__ == "__main__":\n    main()\n'
_PROBE = '\nimport pathlib\n\nfrom xuanqiao import command as cmd\n\nVERSION = {version}\n\nplugin = cmd.RESTPlugin("probe")\n\n\n@plugin.include\n@cmd.slash_command("probe", "Probe")\nasync def probe(ctx: cmd.RESTContext) -> None:\n    ...\n\n\n@cmd.loader\ndef loader(client: cmd.RESTClient) -> None:\n    client.add_plugin(plugin)\n    pathlib.Path("loaded.txt").write_text(str(VERSION), encoding="utf-8")\n'
_EXTRA = '\nimport pathlib\n\nfrom xuanqiao import command as cmd\n\nplugin = cmd.RESTPlugin("extra")\n\n\n@plugin.include\n@cmd.slash_command("extra", "Extra")\nasync def extra(ctx: cmd.RESTContext) -> None:\n    ...\n\n\n@cmd.loader\ndef loader(client: cmd.RESTClient) -> None:\n    client.add_plugin(plugin)\n    pathlib.Path("extra.txt").write_text("loaded", encoding="utf-8")\n'


def _write(path: Path, source: str) -> None:
    path.write_text(textwrap.dedent(source), encoding="utf-8")


def _wait_for(process: subprocess.Popen[t.Any], path: Path, expected: str, timeout: float = 30.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.exists():
            try:
                if path.read_text(encoding="utf-8") == expected:
                    return
            except OSError:
                pass
        if process.poll() is not None:
            break
        time.sleep(0.05)
    raise AssertionError(f"timed out waiting for '{path.name}' to become {expected!r}")


def test_watcher_reloads_and_loads_new_extensions(tmp_path: Path) -> None:
    extensions = tmp_path / "extensions"
    extensions.mkdir()
    (tmp_path / "main.py").write_text(_MAIN, encoding="utf-8")
    _write(extensions / "probe.py", _PROBE.format(version=1))
    log_path = tmp_path / "child.log"
    log = log_path.open("w", encoding="utf-8")
    process = subprocess.Popen(
        [sys.executable, "main.py"], cwd=tmp_path, stdout=log, stderr=subprocess.STDOUT, text=True
    )
    failure: AssertionError | None = None
    try:
        _wait_for(process, tmp_path / "loaded.txt", "1")
        time.sleep(0.5)
        _write(extensions / "probe.py", _PROBE.format(version=2))
        _wait_for(process, tmp_path / "loaded.txt", "2")
        _write(extensions / "extra.py", _EXTRA)
        _wait_for(process, tmp_path / "extra.txt", "loaded")
    except AssertionError as exc:
        failure = exc
    finally:
        process.kill()
        process.communicate(timeout=10)
        log.close()
    if failure is not None:
        output = log_path.read_text(encoding="utf-8", errors="replace")
        pytest.fail(f"{failure}\n--- child output ---\n{output}")
