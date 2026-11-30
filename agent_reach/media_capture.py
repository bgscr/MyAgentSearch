"""Export one unreviewed Stockstar candidate using an injected offline Reader transport."""

from __future__ import annotations

import json
import re
import time
from contextlib import ExitStack
from datetime import date, datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Callable, Protocol
from urllib.request import Request
from zoneinfo import ZoneInfo

from agent_reach.announcement_files import Directories, _write_new
from agent_reach.channels import web

MAX_BYTES = 64 * 1024
TIMEOUT_SECONDS = 3.0
ARTICLE_URL = re.compile(r"https://stock\.stockstar\.com/RB([0-9]{8})[0-9]{8}\.shtml")
BYLINE = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}) +来源：证券之星")
TOUCH = re.compile(
    r"(?:证券之星(?P<month>[0-9]{1,2})月(?P<day>[0-9]{1,2})日盘中消息，)?"
    r"(?P<hour>[0-9]{1,2})点(?P<minute>[0-5][0-9])分张江高科（600895）触及涨停板。"
)


class OfflineTransport(Protocol):
    """Return the complete bounded UTF-8 response to exactly this request, within the budget."""

    def __call__(self, request: Request, *, timeout: float, max_bytes: int) -> bytes: ...


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _source_hash(filename: str) -> str:
    return sha256(Path(filename).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _session(ticker: str, session: str, url: str) -> date:
    if ticker != "600895.SH" or not isinstance(session, str) or not isinstance(url, str):
        raise ValueError("scope")
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", session):
        raise ValueError("session")
    day = date.fromisoformat(session)
    match = ARTICLE_URL.fullmatch(url)
    if not match or match[1] != session.replace("-", ""):
        raise ValueError("source_url")
    return day


def _dispatch(raw: bytes, url: str, day: date, acquired: datetime) -> tuple[str, str]:
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("response_size")
    try:
        text = raw.decode("utf-8").replace("\r\n", "\n")
    except UnicodeDecodeError:
        raise ValueError("response_encoding") from None
    if any(ord(c) < 32 and c not in "\t\n" for c in text):
        raise ValueError("response_control")
    lines = [s for line in text.split("\n") if (s := line.strip(" \t"))]
    if lines.count("Markdown Content:") != 1:
        raise ValueError("reader_envelope")
    split = lines.index("Markdown Content:")
    headers, page = lines[:split], lines[split + 1 :]
    if (
        len(headers) not in {2, 3}
        or not re.fullmatch(r"Title: .{1,512}", headers[0])
        or headers[1] != f"URL Source: {url}"
        or (len(headers) == 3 and not headers[2].startswith("Published Time: "))
    ):
        raise ValueError("reader_envelope")

    title = headers[0].removeprefix("Title: ")
    if page and page[0] in {title, "# " + title}:
        page = page[1:]
    if len(page) != 2:
        raise ValueError("article_layout")
    byline, body = page
    displayed, fact = BYLINE.fullmatch(byline), TOUCH.fullmatch(body)
    if not displayed or not fact:
        raise ValueError("article_content")
    published = datetime.fromisoformat(displayed[1]).replace(tzinfo=ZoneInfo("Asia/Shanghai"))
    if published.date() != day or published > published.replace(hour=15, minute=0, second=0):
        raise ValueError("publication")
    if fact["month"] and (int(fact["month"]), int(fact["day"])) != (day.month, day.day):
        raise ValueError("event_date")
    event = published.replace(hour=int(fact["hour"]), minute=int(fact["minute"]), second=0)
    if event > published or published > acquired:
        raise ValueError("event_order")
    return displayed[1], body


def capture_news(
    ticker: str,
    session: str,
    url: str,
    *,
    transport: OfflineTransport,
    clock: Callable[[], datetime] = _utc_now,
) -> bytes:
    """Read one selected page. An accepted sentence is a candidate for independent review."""
    day = _session(ticker, session, url)
    if not callable(transport):
        raise ValueError("offline_transport_required")
    request = web.reader_request(url)
    deadline = time.monotonic() + TIMEOUT_SECONDS
    try:
        raw = transport(request, timeout=TIMEOUT_SECONDS, max_bytes=MAX_BYTES)
    except TimeoutError:
        raise TimeoutError("reader_timeout") from None
    except Exception:
        raise OSError("reader_unavailable") from None
    if time.monotonic() >= deadline:
        raise TimeoutError("reader_timeout")
    try:
        acquired = clock()
        offset = acquired.utcoffset() if isinstance(acquired, datetime) else None
    except Exception:
        raise ValueError("acquisition_clock") from None
    if offset is None or offset.total_seconds() % 60:
        raise ValueError("acquisition_clock")
    published, body = _dispatch(raw, url, day, acquired)
    article = {
        "publisher": "stockstar",
        "url": url,
        "ticker": ticker,
        "kind": "limit_up_touch",
        "published_local": published,
        "publication_zone": "Asia/Shanghai",
        "acquired": {"precision": "instant", "value": acquired.isoformat()},
        "body": body,
        "body_sha256": sha256(body.encode("utf-8")).hexdigest(),
    }
    packet = {
        "contract": "personal-analysis-news-capture.v2",
        "reader_revision": _source_hash(web.__file__),
        "exporter_sha256": _source_hash(__file__),
        "reader_response_sha256": sha256(raw).hexdigest(),
        "ticker": ticker,
        "session": session,
        "articles": [article],
    }
    result = json.dumps(packet, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if time.monotonic() >= deadline:
        raise TimeoutError("reader_timeout")
    return result


def export_news(
    root: Path,
    ticker: str,
    session: str,
    url: str,
    *,
    transport: OfflineTransport,
    clock: Callable[[], datetime] = _utc_now,
) -> str:
    """Publish new candidate bytes under the existing report root and return their SHA-256."""
    root = Path(root)
    if any(part.casefold() in {".myagentsearch", ".myagentsearch-reviews"} for part in root.parts):
        raise ValueError("report_root")
    raw = capture_news(ticker, session, url, transport=transport, clock=clock)
    pin = sha256(raw).hexdigest()
    with ExitStack() as stack:
        dirs = Directories(stack)
        base = dirs.open(root)
        exchange = dirs.child(base, ".myagentsearch", create=True)
        captures = dirs.child(exchange, "captures", create=True)
        _write_new(captures, pin + ".json", raw)
    return pin
