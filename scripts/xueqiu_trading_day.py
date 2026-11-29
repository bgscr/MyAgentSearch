"""Capture the requested windows on one Shanghai trading date."""

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path

from agent_reach.stock_research.sessions import SHANGHAI, exchange_calendar

SCRIPTS = Path(__file__).resolve().parent
SLOTS = (
    ("10:00", "normal"),
    ("10:02", "normal"),
    ("14:54", "normal"),
    ("15:02", "intermission"),
    ("15:12", "fixed-price"),
    ("15:25", "fixed-price"),
    ("15:35", "closed"),
)


def day_plan(day: date):
    if not all(exchange_calendar(exchange, day) is True for exchange in ("SSE", "SZSE", "BSE")):
        raise ValueError("The date is outside the verified three-market trading calendar.")
    return [
        (datetime.fromisoformat(f"{day.isoformat()}T{clock}").replace(tzinfo=SHANGHAI), window)
        for clock, window in SLOTS
    ]


def run_probe(script, args):
    # Each collector owns its sanitized evidence file. The day log only needs an exit code.
    try:
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / script), *args],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=180,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return "timeout"
    except OSError:
        return "launch_failed"
    return result.returncode


def capture_day(plan, destination, *, now, sleep, has_session, probe=run_probe):
    destination.mkdir(parents=True, exist_ok=True)
    for target, window in plan:
        while (remaining := (target - now()).total_seconds()) > 0:
            sleep(min(remaining, 30))
        sample = target.strftime("%Y%m%d%H%M")
        # A claim prevents a restarted or duplicate runner from issuing a duplicate read.
        try:
            handle = (destination / f"{sample}.slot.jsonl").open("x", encoding="utf-8")
        except FileExistsError:
            continue
        with handle:

            def record(status, **details):
                line = {
                    "sample_id": sample,
                    "window": window,
                    "scheduled_at": target.isoformat(),
                    "recorded_at": now().isoformat(),
                    "status": status,
                    **details,
                }
                handle.write(json.dumps(line, sort_keys=True) + "\n")
                handle.flush()
                print(f"{sample} {window} {status}", flush=True)

            if now() >= target + timedelta(minutes=1):
                record("missed")
                continue
            try:
                session_issue = None if has_session() else "session_required"
            except (OSError, ValueError, RuntimeError):
                session_issue = "session_check_failed"
            common = ["--output-dir", str(destination), "--sample-id", sample]
            record("started")
            with ThreadPoolExecutor(max_workers=3) as pool:
                probes = {
                    "reference_exit": pool.submit(probe, "xueqiu_reference.py", common),
                    "exchange_exit": pool.submit(probe, "xueqiu_exchange_reference.py", common),
                }
                if not session_issue:
                    probes["xueqiu_exit"] = pool.submit(
                        probe, "xueqiu_acceptance.py", [*common, "--window", window]
                    )
                record(
                    session_issue or "finished",
                    **{k: future.result() for k, future in probes.items()},
                )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--date", required=True, type=date.fromisoformat, help="Shanghai YYYY-MM-DD"
    )
    parser.add_argument("--output-dir", type=Path, help="Directory for this day's local records")
    parser.add_argument(
        "--run", action="store_true", help="Wait for the listed times and capture once"
    )
    args = parser.parse_args()
    try:
        plan = day_plan(args.date)
    except ValueError as error:
        parser.error(str(error))
    for target, window in plan:
        print(target.isoformat(), window, flush=True)
    if args.run:
        from agent_reach.stock_research.xueqiu_session import session_configured

        directory = args.output_dir or SCRIPTS.parent / "artifacts" / "xueqiu-acceptance" / str(
            args.date
        )
        directory.mkdir(parents=True, exist_ok=True)
        report_args = ["--output-dir", str(directory), "--date", str(args.date)]
        if run_probe("xueqiu_report.py", report_args) != 0:
            print("Initial report unavailable", flush=True)
        for slot in plan:
            capture_day(
                [slot],
                directory,
                now=lambda: datetime.now(SHANGHAI),
                sleep=time.sleep,
                has_session=session_configured,
            )
            if run_probe("xueqiu_report.py", report_args) != 0:
                print("Report refresh failed; see the slot and sample files", flush=True)


if __name__ == "__main__":
    main()
