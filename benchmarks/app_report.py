"""Aggregate app_results.json into medians and Markdown tables."""

from __future__ import annotations

import argparse
import json
import os
import statistics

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

LABELS = {
    "xuanqiao": "XuanQiao",
    "hikari": "Hikari + arc",
    "discordpy": "discord.py",
    "nextcord": "nextcord",
    "pycord": "py-cord",
    "disnake": "disnake",
    "interactions": "interactions.py",
    "shoal": "Shoal",
    "discordhttp": "discord.http",
    "hata": "hata",
}

SCENARIO_TITLES = {
    "messages": "Gateway: MESSAGE_CREATE",
    "members": "Gateway: GUILD_MEMBER_UPDATE",
    "commands": "Slash command /bench (gateway + HTTP callback)",
    "rest": "REST: POST /channels/{id}/messages (concurrency 16, periodic 429)",
}


def fmt(value: float | None, digits: int = 1) -> str:
    if value is None:
        return "—"
    return f"{value:,.{digits}f}".replace(",", " ")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=os.path.join(os.getcwd(), "app_results.json"))
    parser.add_argument("--output", default=os.path.join(os.getcwd(), "app_summary.md"))
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as fh:
        results = json.load(fh)

    summary: dict = {}
    lines = ["# Application benchmark: Discord Python libraries", ""]
    lines.append("Local Discord REST + Gateway mock server, same scenario for every library; medians over runs.")
    lines.append("")

    for scenario in ["messages", "members", "commands", "rest"]:
        rows = []
        for lib in LIBS:
            runs = results.get(f"{lib}:{scenario}", [])
            good = [r for r in runs if not r.get("error") and "ops_per_s" in r]
            if not good:
                rows.append((lib, None, None, None, None, None, None))
                continue
            ops = [float(r["ops_per_s"]) for r in good]
            elapsed = [float(r["elapsed_s"]) for r in good]
            avg = [float(r["avg_ms"]) for r in good]
            attempts = [r.get("server_stats", {}).get("rest_requests") for r in good]
            attempts = [a for a in attempts if a is not None]
            summary[f"{lib}:{scenario}"] = {
                "runs": len(good),
                "ops_per_s_median": statistics.median(ops),
                "ops_per_s_min": min(ops),
                "ops_per_s_max": max(ops),
                "elapsed_s_median": statistics.median(elapsed),
                "avg_ms_median": statistics.median(avg),
                "rest_attempts_median": statistics.median(attempts) if attempts else None,
                "errors": [r.get("error") for r in runs if r.get("error")],
            }
            rows.append(
                (
                    lib,
                    statistics.median(ops),
                    min(ops),
                    max(ops),
                    statistics.median(avg),
                    len(good),
                    statistics.median(attempts) if attempts else None,
                )
            )
        base = next((r[1] for r in rows if r[0] == "xuanqiao" and r[1] is not None), None)
        sample = next((results.get(f"{lib}:{scenario}", []) for lib in LIBS if results.get(f"{lib}:{scenario}")), [])
        count = sample[0].get("count") if sample else None
        reps = max(
            (len([r for r in results.get(f"{lib}:{scenario}", []) if not r.get("error")]) for lib in LIBS), default=0
        )
        title = SCENARIO_TITLES.get(scenario, scenario)
        if count is not None:
            title += f" — {count} ops"
        title += f", median over {reps} runs"
        lines.append(f"## {title}")
        lines.append("")
        lines.append("| Library | ops/s (median) | min–max | ms/op | vs XuanQiao | runs | HTTP attempts |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|")
        for lib, med, lo, hi, avg, n, attempts in rows:
            ratio = f"{med / base:.2f}×" if med is not None and base else "—"
            rng = f"{fmt(lo)}–{fmt(hi)}" if lo is not None else "—"
            lines.append(
                f"| {LABELS.get(lib, lib)} | {fmt(med)} | {rng} | {fmt(avg, 3)} | {ratio} | {n or 0} | "
                f"{fmt(attempts, 0) if attempts is not None else '—'} |"
            )
        lines.append("")

    errors = []
    for key, runs in results.items():
        for run in runs:
            if run.get("error"):
                errors.append((key, run.get("rep"), run["error"]))
    if errors:
        lines.append("## Errors")
        lines.append("")
        for key, rep, err in errors:
            lines.append(f"- `{key}` rep {rep}: {err}")
        lines.append("")

    with open(args.output, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    summary_path = os.path.join(os.path.dirname(os.path.abspath(args.output)), "app_summary.json")
    with open(summary_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
