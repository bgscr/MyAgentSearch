"""Synthetic adapter, response-coherence and absolute deadline checks."""

import hashlib
import json
from datetime import datetime, timedelta, timezone
from itertools import count
from urllib.error import URLError

import pytest

from agent_reach.stock_research.quotes import (
    QuoteReply,
    Response,
    TencentQuoteProvider,
    XueqiuQuoteProvider,
    collect_quotes,
)
from agent_reach.stock_research.symbols import SymbolResolver


class Clock:
    def __init__(self):
        self.elapsed = 0.0
        self.waits = []

    def sleep(self, seconds):
        self.waits.append(seconds)
        self.elapsed += seconds

    def wall(self):
        return datetime(2026, 11, 27, 10, tzinfo=timezone.utc) + timedelta(seconds=self.elapsed)


def collect(*providers, code="600519", clock=None, budget=8):
    clock = clock or Clock()
    ids = count()
    return collect_quotes(
        SymbolResolver().resolve(code),
        providers,
        wall_clock=clock.wall,
        monotonic_clock=lambda: clock.elapsed,
        sleep=clock.sleep,
        backoff=lambda _: 0.2,
        id_factory=lambda kind: f"{kind}-{next(ids)}",
        hash_factory=lambda data: hashlib.sha256(data).hexdigest(),
        budget_seconds=budget,
    )


def tencent_body(code="sh600519", overrides=None):
    fields = [""] * 40
    values = {
        1: "合成证券",
        2: code[2:],
        3: "10.10",
        4: "10",
        5: "9.99",
        30: "20261127150102",
        31: "0.10",
        32: "1",
        33: "10.11",
        34: "9.98",
        36: "10000",
        37: "500",
    }
    for index, value in (values | (overrides or {})).items():
        fields[index] = value
    return f'v_{code}="{"~".join(fields)}";'.encode("gbk")


@pytest.mark.parametrize("code", ["sh600519", "sz000001", "bj920002"])
def test_tencent_source_time_units_and_unknown_quantities(code):
    body = tencent_body(code)

    def transport(url, headers, timeout):
        assert url == f"https://qt.gtimg.cn/q={code}"
        assert headers == {}
        assert timeout == 8
        return Response(200, body)

    attempts, (candidate,) = collect(TencentQuoteProvider(transport), code=code)
    assert [a["outcome"] for a in attempts] == ["partial"]
    assert candidate["name"] == "合成证券"
    assert candidate["source"]["provider"] == "tencent"
    assert candidate["source"]["is_official"] is False
    assert candidate["market_fields"] == {
        "current": 10.10,
        "previous_close": 10,
        "open": 9.99,
        "change": 0.10,
        "percent": 1,
        "high": 10.11,
        "low": 9.98,
        "market_time": "2026-11-27T15:01:02+08:00",
    }
    assert candidate["evidence"]["price_scope"] == "unknown"
    assert candidate["evidence"]["volume_scope"] == "unknown"
    assert candidate["evidence"]["amount_scope"] == "unknown"
    assert candidate["evidence"]["raw_payload_hash"] == hashlib.sha256(body).hexdigest()
    assert "q=" not in json.dumps((attempts, candidate))


@pytest.mark.parametrize(
    "body,outcome",
    [
        (b'v_pv_none_match="1";', "not_found"),
        (tencent_body("sz000001"), "invalid_payload"),
        (tencent_body(overrides={2: "000001"}), "invalid_payload"),
        (b"<html>unexpected</html>", "invalid_payload"),
        (b'v_sh600519="0~bad";', "invalid_payload"),
    ],
)
def test_tencent_rejects_empty_and_mismatched_quotes(body, outcome):
    attempts, candidates = collect(TencentQuoteProvider(lambda *_: Response(200, body)))
    assert [a["outcome"] for a in attempts] == [outcome]
    assert candidates == []


def test_tencent_invalid_fields_do_not_become_normalized_facts():
    raw = tencent_body(overrides={3: "0", 31: "nan", 30: "20261356150102", 34: "inf"})
    _, (candidate,) = collect(TencentQuoteProvider(lambda *_: Response(200, raw)))
    assert {"current", "change", "market_time", "low"}.isdisjoint(candidate["market_fields"])
    assert "invalid_quote_field" in candidate["issue_codes"]


def test_xueqiu_audit_only_contains_minimized_native_evidence(monkeypatch, isolated_home):
    monkeypatch.setenv("XUEQIU_COOKIE", "xq_a_token=synthetic-secret")
    body = json.dumps(
        {
            "data": {
                "quote": {
                    "symbol": "SH600519",
                    "name": "合成证券",
                    "current": 10.20,
                    "chg": False,
                    "volume": 100,
                    "timestamp": 1795750200000,
                    "pe_ttm": 7,
                    "extra": "sensitive-provider-details",
                }
            }
        }
    ).encode()

    def transport(url, headers, _timeout):
        assert url == "https://stock.xueqiu.com/v5/stock/quote.json?symbol=SH600519&extend=detail"
        assert headers["Cookie"] == "xq_a_token=synthetic-secret"
        return Response(200, body)

    attempts, (candidate,) = collect(XueqiuQuoteProvider(transport))
    assert not (isolated_home / ".agent-reach").exists()
    assert candidate["source"]["access_class"] == "approved_unofficial"
    assert candidate["source"]["authorization_status"] == "unverified"
    assert candidate["evidence"]["market_time"] is None
    assert candidate["native_fields"] == {
        "current": 10.20,
        "volume": 100,
        "timestamp": 1795750200000,
    }
    assert candidate["valuation_candidates"] == {"pe_ttm": 7}
    assert candidate["market_fields"] == {}
    assert "invalid_quote_field" in candidate["issue_codes"]
    audit = json.dumps((attempts, candidate))
    for forbidden in (
        "token=",
        "synthetic-secret",
        "sensitive-provider-details",
        "extend=detail",
        "?symbol",
    ):
        assert forbidden not in audit


@pytest.mark.parametrize(
    "status,data,outcome",
    [
        (400, {}, "permanent_failure"),
        (400, {"error_code": "400016"}, "authentication_failed"),
        (401, {}, "authentication_failed"),
        (403, {}, "permission_denied"),
        (404, {}, "not_found"),
        (409, {}, "permanent_failure"),
        (422, {}, "permanent_failure"),
        (501, {}, "permanent_failure"),
        (505, {}, "permanent_failure"),
        (200, None, "invalid_payload"),
        (200, {"data": []}, "invalid_payload"),
        (200, b"invalid JSON", "invalid_payload"),
        (200, {"data": {}}, "not_found"),
        (200, {"data": {"quote": {"symbol": "SZ000001"}}}, "invalid_payload"),
    ],
)
def test_xueqiu_failures_are_classified_without_retries(status, data, outcome):
    body = data if isinstance(data, bytes) else json.dumps(data).encode()
    provider = XueqiuQuoteProvider(lambda *_: Response(status, body), lambda: None)
    attempts, candidates = collect(provider)
    assert [row["outcome"] for row in attempts] == [outcome]
    assert attempts[0]["http_status"] == status
    assert candidates == []


@pytest.mark.parametrize("status", [408, 429, 500, 502, 503, 504])
def test_retry_once_within_shared_budget(status):
    clock = Clock()
    timeouts = []

    def transport(_url, _headers, timeout):
        timeouts.append(timeout)
        clock.elapsed += 0.5
        return Response(status, b"sensitive-upstream-body", retry_after="1")

    attempts, candidates = collect(TencentQuoteProvider(transport), clock=clock)
    assert candidates == []
    assert [a["attempt_number"] for a in attempts] == [1, 2]
    assert attempts[0]["retry_reason"] == attempts[0]["outcome"]
    assert attempts[-1]["retry_reason"] is None
    assert timeouts == [8, 6.5]
    assert clock.waits == [1.0]
    assert "sensitive-upstream-body" not in json.dumps(attempts)


def test_excessive_retry_after_falls_back_to_another_provider_without_sleep():
    clock = Clock()
    xueqiu = XueqiuQuoteProvider(lambda *_: Response(429, b"", "9"), lambda: None)
    tencent = TencentQuoteProvider(lambda *_: Response(200, tencent_body()))
    attempts, (candidate,) = collect(xueqiu, tencent, clock=clock)
    assert [row["provider_id"] for row in attempts] == ["xueqiu", "tencent"]
    assert attempts[0]["fallback_reason"] == "rate_limited"
    assert clock.waits == []
    assert candidate["source"]["provider"] == "tencent"


def test_late_payload_is_discarded_and_no_new_attempt_starts():
    clock = Clock()

    def late(*_):
        clock.elapsed = 9
        return Response(200, tencent_body())

    provider = TencentQuoteProvider(late)
    attempts, candidates = collect(provider, provider, clock=clock)
    assert [row["outcome"] for row in attempts] == ["deadline_exceeded"]
    assert candidates == []


def test_connect_timeout_retry_redacts_exception():
    clock = Clock()

    def timeout(*_):
        raise URLError(TimeoutError("secret-cookie"))

    attempts, _ = collect(TencentQuoteProvider(timeout), clock=clock)
    assert [row["outcome"] for row in attempts] == ["transient_failure", "transient_failure"]
    assert "secret-cookie" not in json.dumps(attempts)
    assert clock.waits == [0.2]


def test_repeat_source_reuses_identity_and_links_attempts_to_discrete_snapshots():
    class QualifiedProvider(TencentQuoteProvider):
        def fetch(self, _symbol, _timeout):
            return QuoteReply(
                "partial",
                200,
                market_fields={"current": 10.0},
                volume_scope="consolidated_day",
                price_scope="official_close",
                amount_scope="auction_and_continuous",
                security_active=True,
                valuation_fields={"valuation_basis": "reported", "eps": 2.0},
            )

    provider = QualifiedProvider()
    attempts, candidates = collect(provider, provider)
    first, second = [c["evidence"] for c in candidates]
    assert first["source_id"] == second["source_id"]
    assert first["evidence_id"] != second["evidence_id"]
    assert [first["attempt_id"], second["attempt_id"]] == [a["attempt_id"] for a in attempts]
    assert first["price_scope"] == "official_close"
    assert first["volume_scope"] == "consolidated_day"
    assert first["amount_scope"] == "auction_and_continuous"
    assert first["security_active"] is True
    assert candidates[0]["valuation_fields"]["eps"] == 2
