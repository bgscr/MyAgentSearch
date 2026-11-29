"""Check the secondary reference's CLI, minimal fields and write-once records."""

import json
import subprocess
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from agent_reach.stock_research import StockResearchService, default_dependencies
from agent_reach.stock_research.quotes import QuoteReply, TencentQuoteProvider
from scripts.xueqiu_reference import SYMBOLS, run_cli, sample

NOW = datetime(2026, 11, 27, 7, 40, tzinfo=timezone.utc)


class SyntheticTencent(TencentQuoteProvider):
    def fetch(self, symbol, timeout):
        return QuoteReply(
            "partial",
            200,
            name="SYNTHETIC_NAME",
            market_fields={
                "current": 10.25,
                "previous_close": 10,
                "change": 0.25,
                "percent": 2.5,
                "market_time": "2026-11-27T14:59:50+08:00",
            },
            raw_body=b"SIMULATED_RAW_PAYLOAD",
        )


def runner(symbol):
    deps = replace(
        default_dependencies(), quote_provider=SyntheticTencent(), wall_clock=lambda: NOW
    )
    card = StockResearchService(deps).research(symbol)
    return subprocess.CompletedProcess([], 0, json.dumps(card).encode(), b"")


def test_uses_explicit_existing_tencent_cli(monkeypatch):
    def fake(argv, **options):
        assert argv[1:] == [
            "-m",
            "agent_reach.cli",
            "stock-card",
            "BJ920002",
            "--provider",
            "tencent",
        ]
        assert options["capture_output"]
        assert options["timeout"] > 0
        return 17

    monkeypatch.setattr(subprocess, "run", fake)
    assert run_cli("BJ920002") == 17


def test_all_three_compact_reference_rows_are_written_once(tmp_path):
    summary, code = sample(tmp_path, "normal01", runner=runner, now=lambda: NOW)
    assert code == 0 and summary["status"] == "observed"
    path = tmp_path / "normal01.reference.json"
    saved = path.read_text()
    assert "SIMULATED_RAW_PAYLOAD" not in saved and "SYNTHETIC_NAME" not in saved
    record = json.loads(saved)
    assert record["source"] == "tencent"
    assert record["authoritative_unit_reference"] is False
    assert record["quantity_reference_available"] is False
    assert record["started_at"] == record["finished_at"] == NOW.isoformat()
    assert tuple(row["symbol"] for row in record["rows"]) == SYMBOLS
    for row in record["rows"]:
        assert row["fields"] == {
            "price": 10.25,
            "previous_close": 10,
            "change": 0.25,
            "percent": 2.5,
            "time": "2026-11-27T14:59:50+08:00",
        }
        assert row["started_at"] == row["finished_at"] == NOW.isoformat()
    assert sample(tmp_path, "normal01", runner=lambda _: pytest.fail("duplicate run"))[1] == 2
    assert path.read_text() == saved


def test_failures_are_sanitized_and_other_symbols_still_run(tmp_path):
    def flaky(symbol):
        if symbol == SYMBOLS[0]:
            raise subprocess.TimeoutExpired("SECRET_REQUEST", 25)
        if symbol == SYMBOLS[1]:
            return subprocess.CompletedProcess([], 1, b"SECRET_RESPONSE", b"SECRET_STDERR")
        return runner(symbol)

    summary, code = sample(tmp_path, "bad", runner=flaky)
    assert code == 3 and summary["status"] == "incomplete"
    text = (tmp_path / summary["filename"]).read_text()
    assert "SECRET" not in text
    rows = json.loads(text)["rows"]
    assert [r["status"] for r in rows] == ["timeout", "cli_failure", "observed"]
    assert rows[0]["fields"] == rows[1]["fields"] == {}


@pytest.mark.parametrize("unsafe", ["../bad", "a.b", "con", "", "a" * 65])
def test_rejects_unsafe_file_names_before_any_requests(tmp_path, unsafe):
    directory = tmp_path / "references"
    assert sample(directory, unsafe, runner=lambda _: pytest.fail("unexpected request"))[1] == 2
    assert not directory.exists()
