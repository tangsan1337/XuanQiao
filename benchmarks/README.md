# Discord library benchmarks

Reproducible benchmark harness comparing XuanQiao with other Python Discord libraries. Published results live in [`BENCHMARKS.md`](../BENCHMARKS.md).

## What is measured

`mock_server.py` is a local mock Discord REST + Gateway server (HELLO / IDENTIFY / READY / GUILD_CREATE / heartbeat / resume, zlib-stream and zstd-stream compression). It serves four scenarios:

| Scenario | Workload |
|---|---|
| `messages` | Burst of `MESSAGE_CREATE` events with embed, member and message fields |
| `members` | Burst of `GUILD_MEMBER_UPDATE` events updating cached members |
| `commands` | Slash command `/bench` via `INTERACTION_CREATE` plus HTTP callback |
| `rest` | Concurrent `POST /channels/{id}/messages` with `X-RateLimit-*` headers and periodic `429` responses |

Every library uses its real application path: gateway connection, event parsing and dispatch, cache, command framework, REST client and rate-limit handling. `runner.py` contains the per-library adapters for XuanQiao, Hikari + arc, discord.py, nextcord, py-cord, disnake, interactions.py, Shoal, discord.http and hata.

## Prerequisites

- Windows/Linux/macOS with Python 3.13+ for the host mock server (`aiohttp` required; Python 3.14 is needed only if a client negotiates `zstd-stream`, e.g. XuanQiao with `[speedups]`).
- One isolated virtualenv per library, named `.venv-<lib>` where `<lib>` is one of:
  `xuanqiao`, `hikari`, `discordpy`, `nextcord`, `pycord`, `disnake`, `interactions`, `shoal`, `discordhttp`, `hata`.
- By default venvs are looked up next to this folder. Override the folder with `BENCH_VENV_ROOT`, a single interpreter with `BENCH_PY_OVERRIDE`, or per-library `BENCH_PY_<LIB>` (e.g. `BENCH_PY_XUANQIAO`).
- `hata` requires Python < 3.12; `runner.py` applies the Windows `AF_UNIX` / `SO_REUSEPORT` socket shims and sets `HATA_API_ENDPOINT` automatically.

Install XuanQiao in its venv with `pip install -e .` (or `.[speedups]` for the optional speedups row in the report).

## Usage

Run the host script with a Python that has `aiohttp` (for example the project's `.venv`). `BENCH_HOST_PYTHON` overrides the interpreter used to launch `mock_server.py`.

```bash
# Full application benchmark, round-robin repetition order
python benchmarks/run_app_bench.py --round-robin \
  --libs xuanqiao hikari discordpy nextcord pycord disnake interactions shoal discordhttp hata \
  --scenarios messages members --counts messages=3000 members=3000 --reps 5 \
  --output app_results.json

python benchmarks/run_app_bench.py --round-robin \
  --libs xuanqiao hikari discordpy nextcord pycord disnake interactions shoal discordhttp hata \
  --scenarios commands rest --counts commands=100 rest=200 --reps 3 \
  --output app_results.json

# Markdown/JSON summary
python benchmarks/app_report.py --input app_results.json --output app_summary.md

# Single run for debugging
python benchmarks/run_one.py xuanqiao messages 300
```

To benchmark a single library against the last published numbers of the others:

```bash
python benchmarks/run_app_bench.py --libs xuanqiao --round-robin \
  --scenarios messages members --counts messages=3000 members=3000 --reps 5 \
  --output xuanqiao_results.json
```

The runner excludes import and login/startup time from `ops/s`; `wall_s` and `process_wall_s` in the JSON include process overhead. `--output` is resumable and appends missing repetitions.

## Optional CPU and import microbenchmarks

```bash
# Run inside each library's venv; writes result-<lib>.json
python benchmarks/bench.py --output result-xuanqiao.json

# Import time across 9 fresh interpreters (venv layout as above)
python benchmarks/import_bench.py --output import_results.json

# Print microbenchmark/import report from JSON files in BENCH_RESULTS_DIR (default: current directory)
BENCH_RESULTS_DIR=. python benchmarks/report.py
```

`bench.py` covers embed creation, permission bitwise operations and slash-command registration (XuanQiao, Hikari + arc and discord.py only). These microbenchmarks are supplemental; they do not exercise networking, gateway dispatch, cache or rate limits.

## Notes

- Results depend on the host CPU, Python version and installed optional packages; use the same machine/environment when comparing runs.
- The mock server is local, so absolute throughput is much higher than with real Discord; the benchmark measures client-side overhead and local protocol/HTTP handling.
- Voice and DAVE are not covered because they require real Discord credentials and a voice server.
