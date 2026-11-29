"""Save the exchanges' publicly displayed quantities alongside one Xueqiu sample."""

from __future__ import annotations

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path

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


def _observe(reader):
    symbol, source, read = reader
    row = {
        "symbol": symbol,
        "source": source,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "status": "unavailable",
    }
    try:
        result = read()
        if result["symbol"] != symbol or result["source"] != source:
            raise ValueError("exchange identity mismatch")
        row.update(
            market_time=result["market_time"],
            fields=result["fields"],
            source_page=result["source_page"],
            status="observed",
        )
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError, HTTPException):
        # A failed independent source must leave the other markets usable.
        # The exception text may contain request details and is not evidence.
        pass
    row["finished_at"] = datetime.now(timezone.utc).isoformat()
    return row


def sample(directory, sample_id, *, readers=READERS):
    if not re.fullmatch(r"[0-9]{12}", sample_id):
        return {"status": "invalid_sample_id"}, 2
    filename = f"{sample_id}.exchange.json"
    path = directory / filename
    try:
        directory.mkdir(parents=True, exist_ok=True)
        if path.exists():
            return {"status": "duplicate", "filename": filename}, 2
        with ThreadPoolExecutor(max_workers=len(readers)) as pool:
            rows = list(pool.map(_observe, readers))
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
