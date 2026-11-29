"""Bounded, read-only acquisition of A-share quote candidates."""

from __future__ import annotations

import errno
import http.client
import json
import math
import re
import socket
import ssl
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable
from concurrent.futures import Future
from concurrent.futures import TimeoutError as FutureTimeout
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import Any, Literal, Protocol

from .symbols import ResolvedSymbol

_MAX_BYTES = 64 * 1024
_SHANGHAI = timezone(timedelta(hours=8))
_RETRY_STATUS = {408, 429, 500, 502, 503, 504}
_HTTP_OUTCOMES = {
    401: "authentication_failed",
    403: "permission_denied",
    404: "not_found",
    408: "transient_failure",
    429: "rate_limited",
}
_POSITIVE = {"current", "previous_close", "open", "high", "low"}
_TENCENT_FIELDS = {
    "current": 3,
    "previous_close": 4,
    "open": 5,
    "change": 31,
    "percent": 32,
    "high": 33,
    "low": 34,
}


@dataclass
class Response:
    status: int
    body: bytes
    retry_after: str | None = None


Transport = Callable[[str, dict[str, str], float], Response]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _http_get(url: str, headers: dict[str, str], timeout: float) -> Response:
    # Socket timeouts alone cannot bound DNS or a server trickling bytes.
    deadline = time.monotonic() + timeout
    future: Future[Response] = Future()

    def read() -> None:
        try:
            opener = urllib.request.build_opener(_NoRedirect)
            request = urllib.request.Request(url, headers=headers)
            try:
                response = opener.open(request, timeout=timeout)
            except urllib.error.HTTPError as error:
                response = error
            with response:
                body = bytearray()
                while len(body) <= _MAX_BYTES:
                    if time.monotonic() >= deadline:
                        raise TimeoutError
                    chunk = response.read1(min(8192, _MAX_BYTES + 1 - len(body)))
                    if not chunk:
                        break
                    body.extend(chunk)
                if len(body) > _MAX_BYTES:
                    raise ValueError("response too large")
                future.set_result(
                    Response(response.status, bytes(body), response.headers.get("Retry-After"))
                )
        except Exception as exc:
            future.set_exception(exc)

    threading.Thread(target=read, daemon=True).start()
    return future.result(timeout=max(0.0, deadline - time.monotonic()))


@dataclass
class QuoteReply:
    outcome: str
    http_status: int | None = None
    retryable: bool = False
    retry_after: str | None = None
    name: str | None = None
    market_fields: dict[str, Any] = field(default_factory=dict)
    native_fields: dict[str, Any] = field(default_factory=dict)
    valuation_candidates: dict[str, Any] = field(default_factory=dict)
    valuation_fields: dict[str, Any] = field(default_factory=dict)
    price_scope: Literal[
        "unknown", "auction_and_continuous", "official_close", "post_close_fixed_price"
    ] = "unknown"
    volume_scope: Literal[
        "unknown", "auction_and_continuous", "post_close_fixed_price", "consolidated_day"
    ] = "unknown"
    amount_scope: Literal[
        "unknown", "auction_and_continuous", "post_close_fixed_price", "consolidated_day"
    ] = "unknown"
    security_active: bool | None = None
    issue_codes: list[str] = field(default_factory=list)
    raw_body: bytes = field(default=b"", repr=False)


class Provider(Protocol):
    provider_id: str
    publisher: str
    origin: str
    path: str
    endpoint_type: str

    def fetch(self, symbol: ResolvedSymbol, timeout: float) -> QuoteReply: ...


def _number(value: Any) -> int | float | None:
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return None
    try:
        parsed = float(value)
    except (ValueError, OverflowError):
        return None
    return parsed if math.isfinite(parsed) else None


def _name(value: Any) -> str | None:
    # Only emit stock display names; never reflect an arbitrary error or HTML body.
    if isinstance(value, str) and re.fullmatch(r"[\w*\- .（）()]{1,32}", value):
        return value.strip() or None
    return None


def _failure(response: Response) -> QuoteReply:
    status = response.status
    default = "transient_failure" if status in _RETRY_STATUS else "permanent_failure"
    return QuoteReply(
        _HTTP_OUTCOMES.get(status, default),
        status,
        retryable=status in _RETRY_STATUS,
        retry_after=response.retry_after,
    )


class TencentQuoteProvider:
    """Read Tencent Finance's single-symbol quote, using the upstream field mapping."""

    provider_id = "tencent"
    publisher = "腾讯财经"
    origin = "https://qt.gtimg.cn"
    path = "/"
    endpoint_type = "undocumented_text_api"

    def __init__(self, transport: Transport = _http_get):
        self.transport = transport

    def fetch(self, symbol: ResolvedSymbol, timeout: float) -> QuoteReply:
        code = symbol.normalized_symbol.lower()
        response = self.transport(f"{self.origin}/q={code}", {}, timeout)
        if response.status != 200:
            return _failure(response)
        text = response.body.decode("gbk").strip()
        if text in ('v_pv_none_match="1";', f'v_{code}="";', ""):
            return QuoteReply("not_found", 200)
        match = re.fullmatch(r'v_([a-z]{2}[0-9]{6})="([^"\r\n]*)";?', text)
        if not match or match.group(1) != code:
            return QuoteReply("invalid_payload", 200)
        fields = match.group(2).split("~")
        if len(fields) < 35 or fields[2] != symbol.code:
            return QuoteReply("invalid_payload", 200)

        market: dict[str, Any] = {}
        issues = ["market_scope_unknown", "quantity_scope_unknown", "missing_quote_fields"]
        for name, index in _TENCENT_FIELDS.items():
            value = _number(fields[index])
            if value is not None and (name not in _POSITIVE or value > 0):
                market[name] = value
            elif fields[index] and "invalid_quote_field" not in issues:
                issues.append("invalid_quote_field")
        if re.fullmatch(r"[0-9]{14}", fields[30]):
            try:
                stamp = datetime.strptime(fields[30], "%Y%m%d%H%M%S")
                market["market_time"] = stamp.replace(tzinfo=_SHANGHAI).isoformat()
            except ValueError:
                pass
        if "market_time" not in market and "invalid_quote_field" not in issues:
            issues.append("invalid_quote_field")
        return QuoteReply(
            "partial",
            200,
            name=_name(fields[1]),
            market_fields=market,
            issue_codes=issues,
            raw_body=response.body,
        )


def _configured_cookie() -> str | None:
    from agent_reach.config import Config

    value = Config(read_only=True).get("xueqiu_cookie")
    return value if isinstance(value, str) else None


class XueqiuQuoteProvider:
    """Keep undocumented units, valuation bases and timestamp semantics unselected."""

    provider_id = "xueqiu"
    publisher = "雪球"
    origin = "https://stock.xueqiu.com"
    path = "/v5/stock/quote.json"
    endpoint_type = "undocumented_json_api"

    def __init__(
        self,
        transport: Transport = _http_get,
        cookie_reader: Callable[[], str | None] = _configured_cookie,
    ):
        self.transport = transport
        self.cookie_reader = cookie_reader

    def fetch(self, symbol: ResolvedSymbol, timeout: float) -> QuoteReply:
        headers = {"Referer": "https://xueqiu.com/", "User-Agent": "Mozilla/5.0"}
        cookie = self.cookie_reader()
        if cookie:
            if not cookie.isascii() or any(ord(char) < 32 or ord(char) == 127 for char in cookie):
                return QuoteReply("authentication_failed")
            headers["Cookie"] = cookie
        response = self.transport(
            f"{self.origin}{self.path}?symbol={symbol.normalized_symbol}&extend=detail",
            headers,
            timeout,
        )
        if response.status != 200:
            failure = _failure(response)
            if response.status == 400:
                try:
                    error = json.loads(response.body)
                    if isinstance(error, dict) and str(error.get("error_code")) == "400016":
                        failure.outcome = "authentication_failed"
                except (ValueError, UnicodeError):
                    pass
            return failure
        try:
            payload = json.loads(response.body)
        except (ValueError, UnicodeError):
            return QuoteReply("invalid_payload", 200)
        if not isinstance(payload, dict):
            return QuoteReply("invalid_payload", 200)
        if str(payload.get("error_code", 0)) == "400016":
            return QuoteReply("authentication_failed", 200)
        if str(payload.get("error_code", 0)) != "0":
            return QuoteReply("permanent_failure", 200)
        if "data" not in payload or not isinstance(payload["data"], (dict, type(None))):
            return QuoteReply("invalid_payload", 200)
        quote = (payload["data"] or {}).get("quote")
        if quote is None or quote == {}:
            return QuoteReply("not_found", 200)
        if not isinstance(quote, dict) or quote.get("symbol") != symbol.normalized_symbol:
            return QuoteReply("invalid_payload", 200)
        native: dict[str, Any] = {}
        valuation: dict[str, Any] = {}
        issues = ["normalization_unverified", "market_scope_unknown", "quantity_scope_unknown"]
        for group, keys in (
            (
                native,
                (
                    "current",
                    "chg",
                    "percent",
                    "last_close",
                    "open",
                    "high",
                    "low",
                    "volume",
                    "amount",
                    "timestamp",
                ),
            ),
            (valuation, ("market_capital", "pe_ttm", "pb", "eps")),
        ):
            for key in keys:
                if quote.get(key) is None:
                    continue
                number = _number(quote[key])
                if number is not None:
                    group[key] = number
                elif "invalid_quote_field" not in issues:
                    issues.append("invalid_quote_field")
        if valuation:
            issues.append("valuation_basis_unverified")
        if len(native) < 10:
            issues.append("missing_quote_fields")
        return QuoteReply(
            "partial",
            200,
            name=_name(quote.get("name")),
            native_fields=native,
            valuation_candidates=valuation,
            issue_codes=issues,
            raw_body=response.body,
        )


def _fetch(provider: Provider, symbol: ResolvedSymbol, timeout: float) -> QuoteReply:
    try:
        return provider.fetch(symbol, timeout)
    except (OSError, FutureTimeout, http.client.HTTPException) as exc:
        reason = exc.reason if isinstance(exc, urllib.error.URLError) else exc
        retryable = isinstance(
            reason, (TimeoutError, FutureTimeout, ConnectionError, socket.gaierror)
        )
        if isinstance(reason, OSError):
            retryable |= reason.errno in {errno.ENETUNREACH, errno.EHOSTUNREACH, errno.ETIMEDOUT}
        if isinstance(reason, ssl.SSLError):
            retryable = False
        return QuoteReply(
            "transient_failure" if retryable else "permanent_failure", retryable=retryable
        )
    except (ValueError, UnicodeError, RecursionError):
        return QuoteReply("invalid_payload")


def _retry_delay(header: str | None, at: datetime, backoff: Callable[[int], float]) -> float:
    if header:
        if re.fullmatch(r"[0-9]+", header):
            return float(header)
        try:
            return max(0.0, (parsedate_to_datetime(header) - at).total_seconds())
        except (TypeError, ValueError, OverflowError):
            pass
    return min(1.0, max(0.0, backoff(1)))


def _candidate(
    provider: Provider,
    reply: QuoteReply,
    retrieved: datetime,
    source_id: str,
    evidence_id: str,
    attempt_id: str,
    hash_factory: Callable[[bytes], str],
) -> dict:
    source = {
        "source_id": source_id,
        "provider": provider.provider_id,
        "source_family": provider.provider_id,
        "independence_group": provider.provider_id,
        "publisher": provider.publisher,
        "provenance_tier": "secondary_aggregator",
        "access_class": "approved_unofficial",
        "is_official": False,
        "authorization_status": "unverified",
        "upstream_provider": None,
        "authorization_scope": None,
        "terms_url": None,
        "endpoint_type": provider.endpoint_type,
        "endpoint_origin": provider.origin,
        "endpoint_path": provider.path,
        "endpoint_documentation_url": None,
    }
    content = {
        "name": reply.name,
        "market_fields": reply.market_fields,
        "native_fields": reply.native_fields,
        "valuation_candidates": reply.valuation_candidates,
        "valuation_fields": reply.valuation_fields,
    }
    scope = {
        "price_scope": reply.price_scope,
        "volume_scope": reply.volume_scope,
        "amount_scope": reply.amount_scope,
        "security_active": reply.security_active,
    }
    semantic_bytes = json.dumps(
        {**content, **scope}, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()
    evidence = {
        "evidence_id": evidence_id,
        "attempt_id": attempt_id,
        "source_id": source_id,
        "retrieved_at": retrieved.isoformat(),
        "canonical_url": provider.origin + provider.path,
        "content_hash": hash_factory(semantic_bytes),
        "raw_payload_hash": hash_factory(reply.raw_body),
        "market_time": reply.market_fields.get("market_time"),
        "is_delayed": None,
        "delay_seconds": None,
        **scope,
    }
    return {"source": source, "evidence": evidence, "issue_codes": reply.issue_codes, **content}


def collect_quotes(
    symbol: ResolvedSymbol,
    providers: Iterable[Provider],
    *,
    wall_clock: Callable[[], datetime],
    monotonic_clock: Callable[[], float],
    sleep: Callable[[float], None],
    backoff: Callable[[int], float],
    id_factory: Callable[[str], str],
    hash_factory: Callable[[bytes], str],
    budget_seconds: float = 8.0,
) -> tuple[list[dict], list[dict]]:
    """Collect whole responses for later selection under one capability deadline."""
    attempts: list[dict] = []
    candidates: list[dict] = []
    source_ids: dict[tuple[str, str, str], str] = {}
    deadline = monotonic_clock() + budget_seconds
    for provider in providers:
        for index in range(2):
            start = monotonic_clock()
            if start >= deadline:
                return attempts, candidates
            started_at = wall_clock()
            reply = _fetch(provider, symbol, deadline - start)
            finished = monotonic_clock()
            finished_at = wall_clock()
            if finished >= deadline:
                reply = QuoteReply("deadline_exceeded", reply.http_status)
            remaining = max(0.0, deadline - finished)
            attempt_id = id_factory(f"attempt-{len(attempts) + 1}")
            attempt = {
                "attempt_id": attempt_id,
                "capability": "quote",
                "provider_id": provider.provider_id,
                "attempt_number": len(attempts) + 1,
                "started_at": started_at.isoformat(),
                "finished_at": finished_at.isoformat(),
                "duration_ms": round(max(0.0, finished - start) * 1000),
                "remaining_budget_ms": int(remaining * 1000),
                "outcome": reply.outcome,
                "http_status": reply.http_status,
                "issue_refs": [],
                "retry_reason": None,
                "fallback_reason": None,
            }
            attempts.append(attempt)
            if reply.outcome in {"complete", "partial"}:
                source_key = (provider.provider_id, provider.origin, provider.path)
                if source_key not in source_ids:
                    source_ids[source_key] = id_factory(f"source-{provider.provider_id}")
                candidates.append(
                    _candidate(
                        provider,
                        reply,
                        finished_at,
                        source_ids[source_key],
                        id_factory(f"evidence-quote-{len(candidates) + 1}"),
                        attempt_id,
                        hash_factory,
                    )
                )
            if reply.outcome == "complete":
                return attempts, candidates
            if reply.retryable and index == 0:
                delay = _retry_delay(reply.retry_after, finished_at, backoff)
                if delay < deadline - monotonic_clock():
                    attempt["retry_reason"] = reply.outcome
                    if delay:
                        sleep(delay)
                    continue
            attempt["fallback_reason"] = reply.outcome
            break
    return attempts, candidates
