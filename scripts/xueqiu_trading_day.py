"""Capture the requested windows on one Shanghai trading date."""

import argparse
import errno
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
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


def _claim_slot(path, event):
    # OS locks are released on close or process exit. An empty journal left by a
    # stopped process is reusable; any nonempty evidence is preserved as written.
    with path.open("a+b") as stream:
        stream.seek(0)
        try:
            if sys.platform == "win32":
                import msvcrt

                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            if error.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                return False
            raise
        if stream.seek(0, os.SEEK_END):
            return False
        stream.write((json.dumps(event, sort_keys=True) + "\n").encode("utf-8"))
        stream.flush()
        os.fsync(stream.fileno())
    return True


def _capture_slot(target, window, destination, now, sleep, has_session, probe):
    while (remaining := (target - now()).total_seconds()) > 0:
        sleep(min(remaining, 30))
    sample = target.strftime("%Y%m%d%H%M")
    deadline = target + timedelta(minutes=1)
    started = now()
    status = "missed" if started >= deadline else "started"
    event = {
        "sample_id": sample,
        "window": window,
        "scheduled_at": target.isoformat(),
        "recorded_at": started.isoformat(),
        "status": status,
    }
    journal = destination / f"{sample}.slot.jsonl"
    if not _claim_slot(journal, event):
        return
    print(f"{sample} {window} {status}", flush=True)
    if status == "missed":
        return

    common = ["--output-dir", str(destination), "--sample-id", sample]
    with ThreadPoolExecutor(max_workers=3) as pool:
        probes = {
            "reference_exit": pool.submit(probe, "xueqiu_reference.py", common),
            "exchange_exit": pool.submit(probe, "xueqiu_exchange_reference.py", common),
        }
        try:
            status = "finished" if has_session() else "session_required"
        except (OSError, ValueError, RuntimeError):
            status = "session_check_failed"
        if status == "finished":
            if now() >= deadline:
                status = "xueqiu_missed"
            else:
                probes["xueqiu_exit"] = pool.submit(
                    probe, "xueqiu_acceptance.py", [*common, "--window", window]
                )
        exits = {name: future.result() for name, future in probes.items()}
    event.update(recorded_at=now().isoformat(), status=status, **exits)
    with journal.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, sort_keys=True) + "\n")
    print(f"{sample} {window} {status}", flush=True)


def capture_day(
    plan, destination, *, now, sleep, has_session, probe=run_probe, on_ready=None, after_slot=None
):
    destination.mkdir(parents=True, exist_ok=True)
    # Each of the seven windows has its own waiter. Reports are refreshed serially.
    failed = False
    with ThreadPoolExecutor(max_workers=len(SLOTS)) as pool:
        pending = {
            pool.submit(
                _capture_slot, target, window, destination, now, sleep, has_session, probe
            ): target
            for target, window in plan
        }
        if on_ready:
            on_ready()
        for completed in as_completed(pending):
            try:
                completed.result()
            except OSError:
                failed = True
                print(f"{pending[completed].isoformat()} slot journal unavailable", flush=True)
            if after_slot:
                after_slot()
    if failed:
        raise OSError("Unable to record one or more scheduled slots")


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

        def refresh_report():
            if run_probe("xueqiu_report.py", report_args) != 0:
                print("Report refresh failed; see the slot and sample files", flush=True)

        capture_day(
            plan,
            directory,
            now=lambda: datetime.now(SHANGHAI),
            sleep=time.sleep,
            has_session=session_configured,
            on_ready=refresh_report,
            after_slot=refresh_report,
        )


if __name__ == "__main__":
    main()
