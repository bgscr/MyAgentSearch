"""Sample Tencent quotes for an independent numeric comparison with a Xueqiu capture.

Run with --output-dir DIR --sample-id NAME. A reference captures a secondary
display feed. Exchange-confirmed units, trade timestamps and quantities require
a separately qualified reference.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from agent_reach.stock_research import OutputValidationError, validate_output

SYMBOLS = ("SH600519", "SZ000001", "BJ920002")
FIELDS = {
    "price": "current",
    "previous_close": "previous_close",
    "change": "change",
    "percent": "percent",
    "time": "market_time",
}


def _now():
    return datetime.now(timezone.utc)


def run_cli(symbol):
    return subprocess.run(
        [sys.executable, "-m", "agent_reach.cli", "stock-card", symbol, "--provider", "tencent"],
        capture_output=True,
        timeout=25,
        check=False,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


def _fields(result, symbol):
    if result.stderr or result.returncode not in (0, 3):
        return "cli_failure", {}
    card = json.loads(result.stdout.decode("utf-8"))
    if not isinstance(card, dict):
        return "invalid_card", {}
    validate_output(card)
    if card.get("normalized_symbol") != symbol or card.get("input_symbol") != symbol:
        return "identity_mismatch", {}
    if (card["overall_status"] == "unavailable") != (result.returncode == 3):
        return "invalid_card", {}
    quality = card["data_quality"]["data"]
    attempts = quality["provider_attempts"]
    if not attempts or any(a["provider_id"] != "tencent" for a in attempts):
        return "source_mismatch", {}
    if result.returncode == 3:
        return "unavailable", {}
    sources = {s["source_id"] for s in quality["sources"] if s["provider"] == "tencent"}
    selected = [
        e
        for e in quality["evidence"]
        if e["selection_status"] == "selected" and e["source_id"] in sources
    ]
    if len(selected) != 1:
        return "source_mismatch", {}
    evidence = selected[0]
    market = card["quote"]["data"]["market_snapshot"]
    fields = {}
    for output_key, input_key in FIELDS.items():
        observed = market[input_key]
        if observed["observation_status"] == "observed" and observed["evidence_refs"] == [
            evidence["evidence_id"]
        ]:
            fields[output_key] = observed["value"]
    return ("observed" if len(fields) == len(FIELDS) else "partial"), fields


def collect(sample_id, *, runner=run_cli, now=_now):
    started = now()
    rows = []
    for symbol in SYMBOLS:
        row_start = now()
        try:
            result = runner(symbol)
            status, fields = _fields(result, symbol)
        except subprocess.TimeoutExpired:
            status, fields = "timeout", {}
        except OSError:
            status, fields = "cli_failure", {}
        except (UnicodeError, ValueError, TypeError, RecursionError, OutputValidationError):
            status, fields = "invalid_card", {}
        rows.append(
            {
                "symbol": symbol,
                "started_at": row_start.isoformat(),
                "finished_at": now().isoformat(),
                "status": status,
                "fields": fields,
            }
        )
    return {
        "format_version": 1,
        "sample_id": sample_id,
        "started_at": started.isoformat(),
        "finished_at": now().isoformat(),
        "source": "tencent",
        "provenance_tier": "secondary_aggregator",
        "reference_kind": "secondary_numeric_cross_check",
        "authoritative_unit_reference": False,
        "quantity_reference_available": False,
        "market_scope": "unknown",
        "time_basis": "provider_snapshot",
        "field_units": {
            "price": "CNY/share",
            "previous_close": "CNY/share",
            "change": "CNY/share",
            "percent": "percentage_point",
            "time": "ISO 8601 with UTC offset",
        },
        "rows": rows,
    }


def sample(output_dir, sample_id, *, runner=run_cli, now=_now):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", sample_id):
        return {"status": "invalid_sample_id"}, 2
    filename = f"{sample_id}.reference.json"
    path = output_dir / filename
    if re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", sample_id, re.IGNORECASE):
        return {"status": "invalid_sample_id"}, 2
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        if path.exists():
            return {"status": "duplicate", "filename": filename}, 2
        record = collect(sample_id, runner=runner, now=now)
        # Link a fully written file atomically. A concurrent run cannot replace it.
        stream = tempfile.NamedTemporaryFile(
            dir=output_dir, prefix=".reference-", mode="w", encoding="utf-8", delete=False
        )
        temporary = Path(stream.name)
        try:
            with stream:
                json.dump(record, stream, indent=2, allow_nan=False)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            if os.name == "nt":
                temporary.rename(path)
            else:
                os.link(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
    except FileExistsError:
        return {"status": "duplicate", "filename": filename}, 2
    except OSError:
        return {"status": "output_unavailable"}, 1
    status = (
        "observed" if all(row["status"] == "observed" for row in record["rows"]) else "incomplete"
    )
    return {"status": status, "filename": filename}, 0 if status == "observed" else 3


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument(
        "--sample-id", required=True, help="Unique identifier shared with the paired capture"
    )
    args = parser.parse_args(argv)
    summary, code = sample(args.output_dir, args.sample_id)
    print(json.dumps(summary))
    return code


if __name__ == "__main__":
    sys.exit(main())
