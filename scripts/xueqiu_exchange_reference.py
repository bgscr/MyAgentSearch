"""Save the exchanges' publicly displayed quantities alongside one Xueqiu sample."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from time import monotonic
from urllib.error import HTTPError, URLError

from agent_reach.stock_research.sessions import SHANGHAI

if __package__:
    from .xueqiu_acceptance import save_new
    from .xueqiu_sse_reference import read_reference as read_sse
    from .xueqiu_szse_reference import read_reference as read_szse
else:
    from xueqiu_acceptance import save_new
    from xueqiu_sse_reference import read_reference as read_sse
    from xueqiu_szse_reference import read_reference as read_szse

READERS = (
    ("SH600519", "sse_public_display", read_sse),
    ("SZ000001", "szse_public_display", read_szse),
)
_QUANTITIES = ("volume", "amount", "post_close_volume", "post_close_amount")
_SAMPLE_TIMEOUT = 12
# Both public adapters use an eight-second socket timeout.
_RETRY_BUDGET = 8
_RETRYABLE_HTTP = {502: "http_502", 503: "http_503", 504: "http_504"}


def _utc_now():
    return datetime.now(timezone.utc)


def _failure(error):
    if isinstance(error, HTTPError):
        if error.code in _RETRYABLE_HTTP:
            retry_after = error.headers.get("Retry-After") if error.headers else None
            return _RETRYABLE_HTTP[error.code], retry_after in (None, "0")
        if error.code in {401, 403}:
            return "access_denied", False
        if error.code == 429:
            return "rate_limited", False
        return "http_error", False
    reason = error.reason if isinstance(error, URLError) else error
    if isinstance(reason, TimeoutError):
        return "timeout", True
    if isinstance(reason, ConnectionResetError):
        return "connection_reset", True
    if isinstance(error, OSError):
        return "transport_error", False
    if isinstance(error, (ValueError, TypeError, KeyError, ArithmeticError)):
        return "invalid_response", False
    return "unexpected_error", False


def _observe(read, row, completed, deadline, target, now):
    minute_end = target + timedelta(minutes=1)
    errors = []
    observation = {}
    for attempt in (1, 2):
        current = now()
        remaining = min(deadline - monotonic(), (minute_end - current).total_seconds())
        if current < target or remaining <= 0 or (attempt == 2 and remaining < _RETRY_BUDGET):
            break
        row["attempt_count"] = attempt
        try:
            result = read()
            if result["symbol"] != row["symbol"] or result["source"] != row["source"]:
                raise ValueError("exchange identity mismatch")
            fields = result["fields"]
            has_quantities = any(
                fields.get(key, {}).get("display_value") is not None for key in _QUANTITIES
            )
            observation = dict(
                market_time=result["market_time"], fields=fields, source_page=result["source_page"],
                status="observed" if has_quantities else "unavailable",
            )
            if not has_quantities:
                errors.append("no_quantities")
            break
        except Exception as error:
            # Preserve only known categories, never exception messages or HTTP bodies.
            category, retryable = _failure(error)
            if isinstance(error, HTTPError):
                error.close()
            errors.append(category)
            if not retryable:
                break
    finished = now()
    if monotonic() >= deadline or not target <= finished < minute_end:
        errors.append("deadline_exceeded")
    else:
        row.update(observation)
    row.update(error_categories=errors, finished_at=finished.isoformat())
    completed.put(row)


def _collect(readers, target, now):
    started_clock = monotonic()
    started = now()
    until = (target + timedelta(minutes=1) - started).total_seconds()
    deadline = started_clock + min(_SAMPLE_TIMEOUT, until)
    pending = []
    for symbol, source, read in readers:
        row = {
            "symbol": symbol,
            "source": source,
            "started_at": started.isoformat(),
            "status": "unavailable",
            "attempt_count": 0,
        }
        completed: Queue[dict] = Queue(maxsize=1)
        if started < target or until <= 0:
            row.update(finished_at=started.isoformat(), error_categories=["outside_sample_minute"])
            completed.put(row)
        else:
            # DNS and slow streaming responses may outlast the per-socket timeout.
            args = (read, row.copy(), completed, deadline, target, now)
            Thread(target=_observe, args=args, daemon=True).start()
        pending.append((row, completed))
    rows = []
    for row, completed in pending:
        try:
            row = completed.get(timeout=max(0.0, deadline - monotonic()))
        except Empty:
            # The worker can still be in either request. Its final attempt count is unknown.
            row.update(
                attempt_count=None,
                error_categories=["deadline_exceeded"],
                finished_at=now().isoformat(),
            )
        rows.append(row)
    return rows


def sample(directory, sample_id, *, readers=READERS, now=_utc_now):
    if not re.fullmatch(r"[0-9]{12}", sample_id):
        return {"status": "invalid_sample_id"}, 2
    try:
        target = datetime.strptime(sample_id, "%Y%m%d%H%M").replace(tzinfo=SHANGHAI)
    except ValueError:
        return {"status": "invalid_sample_id"}, 2
    filename = f"{sample_id}.exchange.json"
    path = directory / filename
    try:
        directory.mkdir(parents=True, exist_ok=True)
        if path.exists():
            return {"status": "duplicate", "filename": filename}, 2
        rows = _collect(readers, target, now)
        save_new(path, {"format_version": 1, "sample_id": sample_id, "rows": rows})
    except FileExistsError:
        return {"status": "duplicate", "filename": filename}, 2
    except OSError:
        return {"status": "output_unavailable"}, 1
    complete = all(row["status"] == "observed" for row in rows)
    return {
        "status": "observed" if complete else "incomplete",
        "filename": filename,
    }, 0 if complete else 3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--sample-id", required=True)
    args = parser.parse_args()
    summary, code = sample(args.output_dir, args.sample_id)
    print(json.dumps(summary))
    return code


if __name__ == "__main__":
    sys.exit(main())
