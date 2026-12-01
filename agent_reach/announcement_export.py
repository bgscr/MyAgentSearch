"""Bounded SSE announcement-directory discovery. Only a synthetic file adapter ships."""

from __future__ import annotations

import argparse
import json
import re
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from datetime import time as clock_time
from hashlib import sha256
from pathlib import Path
from typing import Callable, Protocol
from uuid import uuid4

from agent_reach.announcement_files import publish, read_fixture

TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
NON_VERSIONS = frozenset(
    {
        "current",
        "head",
        "latest",
        "n-a",
        "na",
        "none",
        "null",
        "unavailable",
        "undefined",
        "unknown",
        "unspecified",
        "unversioned",
    }
)
SOURCE = re.compile(
    r"https://www\.sse\.com\.cn/disclosure/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.(?:pdf|PDF|html|htm)"
)
INSTANT = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)
ROW_FIELDS = {"ticker", "publisher", "document_id", "version", "url", "published_at"}
MAX_BYTES = 64 * 1024
MAX_ROWS = 64
MAX_CANDIDATES = 12
MAX_TIMEOUT_MS = 4000


def encoded(obj: object) -> bytes:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate_key")
        result[key] = value
    return result


@dataclass(frozen=True)
class Request:
    attempt: str
    ticker: str
    session: str
    start: datetime
    cutoff: datetime

    @classmethod
    def from_arguments(cls, args):
        from agent_reach.stock_research.sessions import SHANGHAI
        from agent_reach.stock_research.symbols import SymbolResolver

        if not re.fullmatch(r"[0-9]{6}\.(SH|SS)", args.ticker):
            raise ValueError("security")
        symbol = SymbolResolver().resolve("SH" + args.ticker[:6])
        session = date.fromisoformat(args.session)
        start = datetime.combine(session - timedelta(days=7), clock_time.min, SHANGHAI)
        cutoff = datetime.combine(session, clock_time(15), SHANGHAI)
        if (session.isoformat(), start.isoformat(), cutoff.isoformat()) != (
            args.session,
            args.start,
            args.cutoff,
        ):
            raise ValueError("window")
        if not 0 <= args.max_requests <= 1 or not 0 <= args.timeout_ms <= MAX_TIMEOUT_MS:
            raise ValueError("budget")
        return cls(uuid4().hex, symbol.code + ".SH", args.session, start, cutoff)


class Directory(Protocol):
    def read(self, request: Request, *, remaining_seconds: float, maximum_bytes: int) -> bytes: ...


@dataclass(frozen=True)
class FixtureDirectory:
    path: Path

    def read(self, request: Request, *, remaining_seconds: float, maximum_bytes: int) -> bytes:
        return read_fixture(self.path, maximum_bytes)


def _candidate(row: dict, request: Request) -> str | None:
    if (
        type(row) is not dict
        or set(row) != ROW_FIELDS
        or not all(type(v) is str for v in row.values())
    ):
        raise ValueError("row_shape")
    ticker = (
        row["ticker"].removesuffix(".SS") + ".SH"
        if row["ticker"].endswith(".SS")
        else row["ticker"]
    )
    if ticker != request.ticker:
        return None
    stamp = row["published_at"]
    if not INSTANT.fullmatch(stamp) or stamp.endswith("-00:00"):
        raise ValueError("imprecise_time")
    published = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if not request.start <= published <= request.cutoff:
        return None
    publisher, document, revision, url = (
        row[k] for k in ("publisher", "document_id", "version", "url")
    )
    if (
        publisher not in {"issuer:" + ticker, "sse"}
        or not TOKEN.fullmatch(document)
        or not TOKEN.fullmatch(revision)
        or revision.casefold() in NON_VERSIONS
        or len(url) > 512
        or not SOURCE.fullmatch(url)
    ):
        raise ValueError("unbound_source")
    return sha256(
        encoded(["announcement-id.v1", ticker, publisher, document, revision, url])
    ).hexdigest()


def discover(
    directory: Directory | None, request: Request, max_requests: int, remaining: Callable[[], float]
) -> tuple[str, dict, str | None]:
    """Admit one bounded local read. A future network adapter requires its own authorization."""
    if directory is None:
        return "unavailable", {}, None
    if max_requests == 0:
        return "budget_exhausted", {}, None
    try:
        raw = directory.read(request, remaining_seconds=remaining(), maximum_bytes=MAX_BYTES)
        remaining()
        if type(raw) is not bytes or len(raw) > MAX_BYTES:
            raise ValueError("response_size")
        packet = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
        if (
            type(packet) is not dict
            or set(packet) != {"contract", "outcome", "rows"}
            or packet["contract"] != "synthetic-sse-directory.v1"
            or type(packet["rows"]) is not list
            or len(packet["rows"]) > MAX_ROWS
        ):
            raise ValueError("response_shape")
        if packet["outcome"] in ("timeout", "unavailable") and not packet["rows"]:
            return packet["outcome"], {}, None
        if packet["outcome"] != "ok":
            raise ValueError("outcome")
        locators = {}
        for row in packet["rows"]:
            remaining()
            value = _candidate(row, request)
            if value is not None:
                locator = {**row, "ticker": request.ticker}
                if value in locators and locators[value] != locator:
                    raise ValueError("ambiguous_locator")
                locators[value] = locator
            if len(locators) > MAX_CANDIDATES:
                raise ValueError("candidate_limit")
        remaining()
        return "ok", dict(sorted(locators.items())), sha256(raw).hexdigest()
    except TimeoutError:
        return "timeout", {}, None
    except OSError:
        return "unavailable", {}, None
    except (ValueError, RecursionError, OverflowError):
        return "invalid_response", {}, None


def export(args) -> dict:
    started = time.monotonic()
    request = Request.from_arguments(args)
    deadline = started + args.timeout_ms / 1000

    def remaining():
        seconds = deadline - time.monotonic()
        if seconds <= 0:
            raise TimeoutError
        return seconds

    directory = FixtureDirectory(args.fixture) if args.fixture is not None else None
    status, locators, response_hash = discover(directory, request, args.max_requests, remaining)
    fingerprint = sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    locator_bytes = None
    if status == "ok":
        locator_bytes = encoded(
            {
                "contract": "announcement-locators.v1",
                "attempt": request.attempt,
                "source_response_sha256": response_hash,
                "locators": locators,
            }
        )
        if time.monotonic() >= deadline:
            status, locators, locator_bytes = "timeout", {}, None
    result = {
        "contract": "myagentsearch-attempt.v2",
        "attempt": request.attempt,
        "source_sha256": fingerprint,
        "ticker": request.ticker,
        "session": request.session,
        "start": request.start.isoformat(),
        "cutoff": request.cutoff.isoformat(),
        "status": status,
        "candidates": list(locators),
        "locators_sha256": sha256(locator_bytes).hexdigest() if locator_bytes is not None else None,
        "mode": "offline_fixture" if directory else "disabled",
        "external_requests": 0,
    }
    data = encoded(result)
    publish(args.root, request.attempt, data, locator_bytes)
    return {"attempt": request.attempt, "status": status, "sha256": sha256(data).hexdigest()}


def arguments(parser: argparse.ArgumentParser):
    for option in ("ticker", "session", "start", "cutoff"):
        parser.add_argument("--" + option, required=True)
    parser.add_argument(
        "--root", type=Path, required=True, help="Existing absolute local personal report root"
    )
    parser.add_argument(
        "--fixture", type=Path, help="Explicit synthetic directory JSON; default is disabled"
    )
    parser.add_argument(
        "--max-requests", type=int, default=1, help="Logical directory reads (0 or 1)"
    )
    parser.add_argument(
        "--timeout-ms", type=int, default=MAX_TIMEOUT_MS, help="Discovery deadline (0..4000 ms)"
    )


def command(args):
    try:
        ticket = export(args)
    except (OSError, ValueError, OverflowError):
        print('{"status":"invalid_request_or_publication_failed"}')
        raise SystemExit(2) from None
    print(encoded(ticket).decode("ascii"))
    raise SystemExit(0 if ticket["status"] == "ok" else 3)
