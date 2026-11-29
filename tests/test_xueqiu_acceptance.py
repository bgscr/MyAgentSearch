"""Offline tests of release-sample provenance, time windows and no-clobber storage."""

import json
import subprocess
from dataclasses import replace
from datetime import datetime, timedelta

import pytest

from agent_reach.stock_research import StockResearchService, default_dependencies
from agent_reach.stock_research.quotes import Response, XueqiuQuoteProvider
from agent_reach.stock_research.sessions import SHANGHAI
from scripts.xueqiu_acceptance import SYMBOLS, run_cli, sample, save_new, slot

NORMAL = datetime(2026, 11, 27, 10, tzinfo=SHANGHAI)


def captured_card(symbol, *, at=NORMAL, raw=None):
    body = json.dumps(
        {
            "data": {
                "quote": {
                    "symbol": symbol,
                    "name": "SENTINEL_NAME",
                    "timestamp": 1795744800000,
                    "current": 42,
                    "last_close": 41.5,
                    "percent": 1.2,
                    "volume": 12000,
                    "amount": 500000,
                    "unrelated": "SENTINEL_BODY",
                }
            }
        }
    ).encode()
    provider = XueqiuQuoteProvider(lambda *_: raw or Response(200, body), lambda: None)
    deps = replace(default_dependencies("xueqiu"), quote_provider=provider, wall_clock=lambda: at)
    card = StockResearchService(deps).research(symbol)
    return subprocess.CompletedProcess([], 3, json.dumps(card).encode(), b"")


def test_real_cli_command_selects_only_xueqiu(monkeypatch):
    def fake(argv, **options):
        assert argv[1:] == [
            "-m",
            "agent_reach.cli",
            "stock-card",
            "BJ920002",
            "--provider",
            "xueqiu",
        ]
        assert options["env"]["PYTHONIOENCODING"] == "utf-8"
        assert options["capture_output"] and options["timeout"] > 0
        return 17

    monkeypatch.setattr(subprocess, "run", fake)
    assert run_cli("BJ920002") == 17


def test_sample_records_projected_native_evidence_without_claiming_usable_quote(tmp_path):
    summary, code = sample("normal", tmp_path, "01", now=lambda: NORMAL, runner=captured_card)
    assert code == 0 and summary["status"] == "observed"
    saved = (tmp_path / summary["filename"]).read_text()
    assert all(
        text not in saved
        for text in (
            "SENTINEL",
            "https:",
            "canonical_url",
            "publisher",
            "error_code",
            "valuation_candidates",
            "trace_id",
        )
    )
    rows = json.loads(saved)["rows"]
    assert [row["symbol"] for row in rows] == [symbol for _, symbol in SYMBOLS]
    for row in rows:
        assert row["provider_identity_matches"] and row["within_window"]
        assert row["quote_status"] == "unavailable" and row["exit_code"] == 3
        assert row["evidence"][0]["native_fields"]["volume"] == 12000
        assert row["evidence"][0]["volume_scope"] == "unknown"
        assert row["evidence"][0]["phase_matches"] and row["observed_market"] == {}


@pytest.mark.parametrize(
    ("hour", "minute", "window"),
    [
        (9, 30, "normal"),
        (11, 30, None),
        (13, 0, "normal"),
        (14, 57, None),
        (15, 0, "intermission"),
        (15, 5, "fixed-price"),
        (15, 30, "closed"),
    ],
)
def test_window_boundaries(hour, minute, window):
    stamp = NORMAL.replace(hour=hour, minute=minute)
    assert [w for w in ("normal", "intermission", "fixed-price", "closed") if slot(w, stamp)] == (
        [window] if window else []
    )


def test_weekend_and_preflight_make_no_requests_or_artifacts(tmp_path):
    def unexpected(_):
        pytest.fail("preflight must stay offline")

    for when, preflight, expected in [
        (NORMAL, True, "ready"),
        (NORMAL + timedelta(days=1), False, "outside_window"),
    ]:
        summary, _ = sample(
            "normal", tmp_path / "absent", preflight=preflight, runner=unexpected, now=lambda: when
        )
        assert summary["status"] == expected
        assert not (tmp_path / "absent").exists()


def test_second_sample_is_distinct_and_existing_sample_cannot_be_replaced(tmp_path):
    first, _ = sample("normal", tmp_path, "1", runner=captured_card, now=lambda: NORMAL)
    second, _ = sample("normal", tmp_path, "2", runner=captured_card, now=lambda: NORMAL)
    assert first["filename"] != second["filename"]
    old = tmp_path / first["filename"]
    original = old.read_bytes()
    summary, code = sample(
        "normal",
        tmp_path,
        "1",
        now=lambda: NORMAL,
        runner=lambda _: pytest.fail("duplicate may not probe again"),
    )
    assert code == 2 and summary["status"] == "duplicate"
    with pytest.raises(FileExistsError):
        save_new(old, {})
    assert old.read_bytes() == original
    assert not list(tmp_path.glob(".xueqiu-*"))


def test_crossing_short_window_stops_remaining_cli_calls(tmp_path):
    before = NORMAL.replace(hour=15, minute=4, second=59)
    after = before + timedelta(seconds=2)
    clock = iter([before, before, after, after, after, after, after, after])
    called = []

    def runner(symbol):
        called.append(symbol)
        return captured_card(symbol, at=after)

    summary, code = sample("intermission", tmp_path, now=lambda: next(clock), runner=runner)
    assert code == 3 and summary["status"] == "window_crossed" and called == ["SH600519"]
    rows = json.loads((tmp_path / summary["filename"]).read_text())["rows"]
    assert (
        rows[0]["start_phase"] == "post_close_intermission"
        and rows[0]["end_phase"] == "post_close_fixed_price"
    )
    assert rows[2]["document_status"] == "not_run" and rows[2]["end_phase"] == "closed"


@pytest.mark.parametrize(
    "response", ["authentication_failed", "malformed", "stderr", "identity", "semantic"]
)
def test_unsuitable_output_stays_incomplete_and_redacted(response, tmp_path):
    def runner(symbol):
        if response == "authentication_failed":
            return captured_card(symbol, raw=Response(401, b"SENTINEL_SECRET"))
        if response == "malformed":
            return subprocess.CompletedProcess([], 1, b"{}\nSENTINEL_SECRET", b"SENTINEL_STDERR")
        if response == "identity":
            symbol = "SH600519"
        result = captured_card(symbol)
        if response == "stderr":
            result.stderr = b"SENTINEL_STDERR"
        if response == "semantic":
            doc = json.loads(result.stdout)
            doc["data_quality"]["data"]["evidence"][0]["source_id"] = "SENTINEL_SECRET"
            result.stdout = json.dumps(doc).encode()
        return result

    summary, code = sample("normal", tmp_path, "3", now=lambda: NORMAL, runner=runner)
    assert code == 3 and summary["status"] == "incomplete"
    text = (tmp_path / summary["filename"]).read_text()
    assert "SENTINEL" not in text
    if response == "authentication_failed":
        assert json.loads(text)["rows"][0]["attempts"][0]["http_status"] == 401
