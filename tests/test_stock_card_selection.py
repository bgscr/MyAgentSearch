"""Canonical quote selection and audit validation through the installed command's entry point."""

import io
import json
import sys
from dataclasses import replace
from datetime import datetime
from itertools import count
from pathlib import Path
from unittest.mock import patch

import pytest

from agent_reach.cli import main
from agent_reach.stock_research import StockResearchService, default_dependencies
from agent_reach.stock_research.quotes import QuoteReply, TencentQuoteProvider

FIXED_TIME = "2026-11-27T10:00:00+08:00"
FIXTURE = Path(__file__).parent / "fixtures" / "stock_card_quote.json"


class SyntheticQuote(TencentQuoteProvider):
    """Exercise verified scopes and valuation fields with invented values."""

    def __init__(self, *, drop=(), value=10.25, stamp=FIXED_TIME, outcome="complete"):
        self.drop = drop
        self.value = value
        self.stamp = stamp
        self.outcome = outcome

    def fetch(self, symbol, timeout):
        market = {
            "current": self.value,
            "change": 0.25,
            "percent": 2.5,
            "previous_close": 10,
            "open": 10,
            "high": 11,
            "low": 9,
            "volume": 100,
            "amount": 1025,
            "market_time": self.stamp,
        }
        for key in self.drop:
            del market[key]
        return QuoteReply(
            self.outcome,
            200,
            name="合成证券",
            market_fields=market,
            raw_body=b"synthetic",
            valuation_fields={
                "market_capital": 102500,
                "pe_ttm": 8.2,
                "pb": 1.1,
                "eps": 1.25,
                "valuation_as_of": "2026-11-26T15:00:00+08:00",
                "valuation_basis": "synthetic",
            },
            price_scope="auction_and_continuous",
            volume_scope="auction_and_continuous",
            amount_scope="auction_and_continuous",
            security_active=True,
        )


def fixed(provider):
    serial = count()
    return replace(
        default_dependencies(),
        quote_provider=provider,
        wall_clock=lambda: datetime.fromisoformat(FIXED_TIME),
        monotonic_clock=lambda: 1.0,
        id_factory=lambda kind: f"{kind}-{next(serial)}",
    )


def invoke(deps, capsys, *, expected):
    with patch.object(sys, "argv", ["agent-reach", "stock-card", "600519"]):
        with pytest.raises(SystemExit) as exc:
            main(stock_research_dependencies=deps)
    captured = capsys.readouterr()
    assert exc.value.code == expected, captured.out
    assert captured.err == ""
    return json.loads(captured.out), captured.out


def test_complete_quote_and_canonical_fixture(capsys):
    card, output = invoke(fixed(SyntheticQuote()), capsys, expected=0)
    assert card["overall_status"] == "degraded"
    assert card["quote"]["status"] == "complete"
    assert (
        card["quote"]["data"]["valuation_snapshot"]["eps"]["as_of"] == "2026-11-26T15:00:00+08:00"
    )
    assert (
        card["data_quality"]["data"]["evidence"][0]["rule_set_id"]
        == "sse_stock_sessions_2026_07_06"
    )
    assert output == FIXTURE.read_text(encoding="utf-8")


def test_partial_then_complete_chooses_whole_evidence(capsys):
    deps = fixed((SyntheticQuote(drop=("volume",), outcome="partial"), SyntheticQuote()))
    card, _ = invoke(deps, capsys, expected=0)
    events = card["data_quality"]["data"]["evidence"]
    assert [ev["selection_status"] for ev in events] == ["superseded", "selected"]
    assert all(
        f["evidence_refs"] == [events[1]["evidence_id"]]
        for f in card["quote"]["data"]["market_snapshot"].values()
    )


def test_conflicting_comparable_prices_do_not_get_averaged(capsys):
    deps = fixed((SyntheticQuote(value=10.25, outcome="partial"), SyntheticQuote(value=10.5)))
    card, _ = invoke(deps, capsys, expected=3)
    events = card["data_quality"]["data"]["evidence"]
    assert [ev["selection_status"] for ev in events] == ["conflicting", "conflicting"]
    assert [ev["market_fields"]["current"] for ev in events] == [10.25, 10.5]
    assert card["quote"]["data"]["market_snapshot"]["current"]["value"] is None


@pytest.mark.parametrize(
    ("provider", "reason"),
    [
        (SyntheticQuote(drop=("previous_close",)), "missing_usable_core"),
        (SyntheticQuote(stamp="2026-11-27T09:50:00+08:00"), "hard_stale"),
        (SyntheticQuote(stamp="2026-11-27T10:01:00+08:00"), "future_market_time"),
    ],
)
def test_ineligible_quote_keeps_unselected_evidence(capsys, provider, reason):
    card, _ = invoke(fixed(provider), capsys, expected=3)
    evidence = card["data_quality"]["data"]["evidence"][0]
    assert evidence["selection_status"] == "rejected"
    assert evidence["selection_reason"] == reason


def test_single_partial_snapshot(capsys):
    card, _ = invoke(fixed(SyntheticQuote(drop=("open",))), capsys, expected=0)
    assert card["quote"]["status"] == "partial"
    assert card["quote"]["data"]["market_snapshot"]["open"]["issue_refs"]


def test_failed_provider_returns_one_error_without_payload(capsys):
    class Broken:
        def get_quote(self, _):
            raise RuntimeError("test-only-sensitive-body")

    card, output = invoke(fixed(Broken()), capsys, expected=1)
    assert card["error_code"] == "internal_error"
    assert "test-only-sensitive-body" not in output


def test_redirected_ascii_terminal_prints_unicode_json():
    sink = io.BytesIO()
    stream = io.TextIOWrapper(sink, encoding="ascii")
    with (
        patch.object(sys, "stdout", stream),
        patch.object(sys, "argv", ["agent-reach", "stock-card", "600519"]),
    ):
        with pytest.raises(SystemExit) as result:
            main(stock_research_dependencies=fixed(SyntheticQuote()))
        stream.flush()
    assert result.value.code == 0
    assert json.loads(sink.getvalue())["identity"]["data"]["name"]["value"] == "合成证券"


@pytest.mark.parametrize(
    ("location", "replacement"),
    [
        (("quote", "data", "market_snapshot", "current", "value"), 99),
        (("quote", "data", "market_snapshot", "current", "evidence_refs"), ["missing"]),
        (("quote", "data", "market_snapshot", "current", "freshness"), "unknown"),
        (("data_quality", "data", "evidence", 0, "attempt_id"), "missing"),
        (("data_quality", "data", "evidence", 0, "selection_status"), "rejected"),
        (
            ("data_quality", "data", "evidence", 0, "canonical_url"),
            "https://user:secret@example.org/?query",
        ),
        (
            ("data_quality", "data", "derivations", 0, "input_refs", 0, "path"),
            "/data_quality/data/derivations/0",
        ),
        (("data_quality", "data", "derivations", 0, "input_refs", 0, "path"), "/"),
        (("data_quality", "data", "issues", 0, "path"), "/bad~7path"),
        (("data_quality", "data", "issues", 0, "path"), "/missing"),
        (("data_quality", "data", "issues", 0, "issue_id"), "attempt-1-0"),
        (("quote", "data", "valuation_snapshot", "pe_ttm", "value"), float("nan")),
        (("quote", "status"), "partial"),
    ],
)
def test_invalid_cross_record_contract_never_emits_success(capsys, location, replacement):
    deps = fixed(SyntheticQuote())
    card = StockResearchService(deps).research("600519")
    node = card
    for key in location[:-1]:
        node = node[key]
    node[location[-1]] = replacement
    with patch.object(StockResearchService, "research", return_value=card):
        envelope, output = invoke(deps, capsys, expected=4)
    assert envelope["error_code"] == "canonical_output_validation_failed"
    assert "user:secret" not in output
