"""Collect one three-exchange Xueqiu observation through the installed stock-card CLI."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from agent_reach.stock_research import OutputValidationError, validate_output
from agent_reach.stock_research.sessions import SHANGHAI, analyze_time, exchange_calendar

SYMBOLS = (("SSE", "SH600519"), ("SZSE", "SZ000001"), ("BSE", "BJ920002"))
WINDOWS = ("normal", "intermission", "fixed-price", "closed")
NATIVE = ("timestamp", "current", "last_close", "chg", "percent", "volume", "amount")
MARKET = ("current", "previous_close", "change", "percent", "volume", "amount")
NEEDED_NATIVE = {"timestamp", "current", "percent", "volume", "amount"}


def local_now():
    return datetime.now(SHANGHAI)


def slot(window, now):
    """Return the specific continuous interval, or None outside this trading window."""
    local = now.astimezone(SHANGHAI)
    if exchange_calendar("SSE", local.date()) is not True:
        return None
    phase = analyze_time("SSE", None, local, "unknown", "unknown", "unknown").session_phase
    expected = {
        "normal": "continuous_trading",
        "intermission": "post_close_intermission",
        "fixed-price": "post_close_fixed_price",
        "closed": "closed",
    }[window]
    if phase != expected:
        return None
    segment = "morning" if local.hour < 12 else "afternoon"
    return (local.date(), segment, phase)


def run_cli(symbol):
    # Keep stdout/stderr in memory. The former contains the complete canonical card.
    return subprocess.run(
        [sys.executable, "-m", "agent_reach.cli", "stock-card", symbol, "--provider", "xueqiu"],
        capture_output=True,
        timeout=25,
        check=False,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def _time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00").replace("z", "+00:00"))


def _numbers(values, keys):
    return {
        k: values[k]
        for k in keys
        if type(values.get(k)) in (int, float)
        and abs(values[k]) <= 10**30
        and math.isfinite(values[k])
    }


def _digest(value):
    return value if re.fullmatch(r"[a-f0-9]{64}", value) else None


def _project(row, result, window, interval, start, finish):
    row["exit_code"] = result.returncode
    row["stderr_status"] = "nonempty" if result.stderr else "empty"
    try:
        doc = json.loads(result.stdout.decode("utf-8"), object_pairs_hook=_unique_object)
        if not isinstance(doc, dict):
            raise ValueError("invalid document")
        validate_output(doc)
    except (UnicodeError, ValueError, TypeError, OutputValidationError, RecursionError):
        row["document_status"] = "invalid"
        return
    if "error_schema_version" in doc:
        row["document_status"] = "error_envelope"
        row["exit_matches"] = doc["exit_code"] == result.returncode
        return
    row["document_status"] = "valid_card"
    row["identity_matches"] = doc["input_symbol"] == doc["normalized_symbol"] == row["symbol"]
    row["quote_status"] = doc["quote"]["status"]
    row["exit_matches"] = result.returncode == (3 if doc["overall_status"] == "unavailable" else 0)
    quality = doc["data_quality"]["data"]
    sources = {s["source_id"]: s["provider"] for s in quality["sources"]}
    for item in quality["provider_attempts"]:
        when, until = _time(item["started_at"]), _time(item["finished_at"])
        row["within_window"] &= (
            start <= when <= until <= finish
            and slot(window, when) == slot(window, until) == interval
        )
        row["attempts"].append(
            {
                "xueqiu": item["provider_id"] == "xueqiu",
                "outcome": item["outcome"],
                "http_status": item["http_status"],
                "started_at": when.isoformat(),
                "finished_at": until.isoformat(),
            }
        )
    # Echo only bounded numeric values, hashes, enums and parsed times. Provider
    # identity checks precede projection; no name, URLs, raw logs or issue text.
    market = doc["quote"]["data"]["market_snapshot"]
    row["observed_market"] = {
        key: {"value": obs["value"], "unit": obs["unit"], "freshness": obs["freshness"]}
        for key, obs in market.items()
        if key in MARKET and obs["observation_status"] == "observed"
    }
    for ev in quality["evidence"]:
        if sources.get(ev["source_id"]) != "xueqiu":
            continue
        received = _time(ev["retrieved_at"])
        expected = analyze_time(row["exchange"], None, received, "unknown", "unknown", "unknown")
        phase_matches = (
            ev["rule_set_id"] == expected.rule_set_id
            and ev["session_phase"] == expected.session_phase
        )
        row["within_window"] &= start <= received <= finish and slot(window, received) == interval
        row["evidence"].append(
            {
                "retrieved_at": received.isoformat(),
                "market_time": (
                    _time(ev["market_time"]).isoformat() if ev["market_time"] else None
                ),
                "rule_set_id": expected.rule_set_id if phase_matches else None,
                "session_phase": ev["session_phase"],
                "phase_matches": phase_matches,
                "price_scope": ev["price_scope"],
                "volume_scope": ev["volume_scope"],
                "amount_scope": ev["amount_scope"],
                "raw_payload_hash": _digest(ev["raw_payload_hash"]),
                "content_hash": _digest(ev["content_hash"]),
                "native_fields": _numbers(ev["native_fields"], NATIVE),
            }
        )
    row["provider_identity_matches"] = bool(
        row["identity_matches"]
        and row["attempts"]
        and all(a["xueqiu"] for a in row["attempts"])
        and row["evidence"]
        and len(row["evidence"]) == len(quality["evidence"])
    )


def _row(exchange, symbol, window, interval, *, now, runner):
    start = now()
    timing = analyze_time(exchange, None, start, "unknown", "unknown", "unknown")
    row = {
        "exchange": exchange,
        "symbol": symbol,
        "started_at": start.isoformat(),
        "start_phase": timing.session_phase,
        "expected_rule_set_id": timing.rule_set_id,
        "exit_code": None,
        "stderr_status": "unavailable",
        "document_status": "not_run",
        "identity_matches": False,
        "provider_identity_matches": False,
        "exit_matches": False,
        "quote_status": None,
        "attempts": [],
        "observed_market": {},
        "evidence": [],
    }
    result = None
    if slot(window, start) == interval:
        try:
            result = runner(symbol)
        except subprocess.TimeoutExpired:
            row["document_status"] = "timeout"
        except OSError:
            row["document_status"] = "launch_failure"
    finish = now()
    row.update(
        finished_at=finish.isoformat(),
        end_phase=analyze_time(
            exchange, None, finish, "unknown", "unknown", "unknown"
        ).session_phase,
        within_window=start <= finish and slot(window, start) == slot(window, finish) == interval,
    )
    if result is not None:
        _project(row, result, window, interval, start, finish)
    row["observation_collected"] = bool(
        row["within_window"]
        and row["provider_identity_matches"]
        and row["exit_matches"]
        and row["stderr_status"] == "empty"
        and any(
            ev["phase_matches"]
            and ev["content_hash"]
            and ev["raw_payload_hash"]
            and NEEDED_NATIVE.issubset(ev["native_fields"])
            for ev in row["evidence"]
        )
    )
    return row


def save_new(path, record):
    # Publish a completed file atomically. A colliding run cannot truncate a prior sample.
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=".xueqiu-", suffix=".tmp", mode="w", encoding="utf-8", delete=False
    ) as stream:
        tmp = Path(stream.name)
        try:
            json.dump(record, stream, ensure_ascii=True, allow_nan=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        if os.name == "nt":
            tmp.rename(path)
        else:
            os.link(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def sample(window, output_dir, sample_id=None, preflight=False, *, now=local_now, runner=run_cli):
    start = now()
    interval = slot(window, start)
    sample_id = sample_id or start.astimezone(SHANGHAI).strftime("%H%M%S%f")
    if re.fullmatch(r"[0-9]{1,12}", sample_id) is None:
        return {"status": "invalid_sample_id"}, 2
    trading_date = start.astimezone(SHANGHAI).date().isoformat()
    filename = f"{trading_date}.{window}.{sample_id}.json"
    path = output_dir / filename
    try:
        if path.exists():
            return {"status": "duplicate", "filename": filename}, 2
        if not interval or preflight:
            summary = {
                "status": "ready" if interval else "outside_window",
                "window": window,
                "trading_date": trading_date,
                "checked_at": start.isoformat(),
                "filename": filename,
            }
            return summary, 0 if interval else 2
        output_dir.mkdir(parents=True, exist_ok=True)
        rows = [
            _row(exchange, symbol, window, interval, now=now, runner=runner)
            for exchange, symbol in SYMBOLS
        ]
        finish = now()
        status = "observed" if all(r["observation_collected"] for r in rows) else "incomplete"
        if slot(window, finish) != interval or not all(r["within_window"] for r in rows):
            status = "window_crossed"
        record = {
            "format_version": 1,
            "window": window,
            "trading_date": trading_date,
            "sample_id": sample_id,
            "status": status,
            "started_at": start.isoformat(),
            "finished_at": finish.isoformat(),
            "rows": rows,
        }
        save_new(path, record)
        return {"status": status, "filename": filename}, 0 if status == "observed" else 3
    except FileExistsError:
        return {"status": "duplicate", "filename": filename}, 2
    except OSError:
        return {"status": "output_unavailable"}, 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window", required=True, choices=WINDOWS)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--sample-id", help="Repeat identifier (1–12 digits, default local time)")
    parser.add_argument(
        "--preflight", action="store_true", help="Check the window without making requests"
    )
    args = parser.parse_args()
    summary, code = sample(args.window, args.output_dir, args.sample_id, args.preflight)
    print(json.dumps(summary, ensure_ascii=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
