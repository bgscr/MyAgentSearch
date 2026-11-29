"""Check the release-gate archive without contacting either exchange."""

import json
from datetime import datetime, timedelta
from queue import Queue
from threading import Event
from urllib.error import HTTPError, URLError

import pytest

from agent_reach.stock_research.sessions import SHANGHAI
from scripts import xueqiu_exchange_reference
from scripts.xueqiu_exchange_reference import sample
from scripts.xueqiu_sse_reference import _project as sse_snapshot


def sample_in_slot(directory, sample_id, *, readers):
    target = datetime.strptime(sample_id, "%Y%m%d%H%M").replace(tzinfo=SHANGHAI)
    return sample(directory, sample_id, readers=readers, now=lambda: target)


def visible_snapshot(time=153000):
    return sse_snapshot({
        "code": "600519", "date": 20261127, "time": time,
        "snap": [10, 10, 0, 0, 100, 1000, 0, 0, "T11"],
    })


@pytest.mark.parametrize("failed_with", [OSError, RuntimeError])
def test_records_an_independent_failure_without_losing_the_other_exchange(tmp_path, failed_with):
    def failing():
        raise failed_with("PRIVATE_DETAILS")

    def observed():
        return {
            "symbol": "SH600519",
            "source": "sse_public_display",
            "source_page": "https://www.sse.com.cn/",
            "market_time": "2026-11-30T10:00:01+08:00",
            "fields": {"volume": {"display_value": "25", "display_unit": "手"}},
            "ignored": "UNPROJECTED_DATA",
        }

    readers = [
        ("SH600519", "sse_public_display", observed),
        ("SZ000001", "szse_public_display", failing),
    ]
    summary, code = sample_in_slot(tmp_path, "202611301000", readers=readers)
    assert code == 3
    content = (tmp_path / summary["filename"]).read_text()
    assert "PRIVATE_DETAILS" not in content and "UNPROJECTED_DATA" not in content
    result = json.loads(content)
    assert result["sample_id"] == "202611301000"
    assert [r["status"] for r in result["rows"]] == ["observed", "unavailable"]
    assert "market_time" not in result["rows"][1]
    assert result["rows"][0]["fields"]["volume"]["display_value"] == "25"
    for sid in ("202611301000", "../x"):
        assert sample(tmp_path, sid, readers=[("x", "y", lambda: pytest.fail("retried"))])[1] == 2
    assert (tmp_path / summary["filename"]).read_text() == content


@pytest.mark.parametrize("last,phase,post_volume,expected_status,expected_code", [
    (None, "T11", None, "unavailable", 3),
    (10, "P1", 1200, "unavailable", 3),
    (10, "T11", None, "unavailable", 3),
    (10, "T11", 0, "observed", 0),
])
def test_quantity_observation_requires_a_visible_quantity(
    tmp_path, last, phase, post_volume, expected_status, expected_code,
):
    def read():
        return sse_snapshot({
            "code": "600519", "date": 20261127, "time": 153000,
            "snap": [last, 10, None, None, None, None, post_volume, None, phase],
        })

    summary, code = sample_in_slot(
        tmp_path, "202611271530", readers=[("SH600519", "sse_public_display", read)]
    )
    assert code == expected_code
    row, = json.loads((tmp_path / summary["filename"]).read_text())["rows"]
    assert row["status"] == expected_status
    assert row["market_time"] == "2026-11-27T15:30:00+08:00"
    assert row["fields"]["post_close_volume"]["raw_value"] == post_volume
    assert row["attempt_count"] == 1
    assert row["error_categories"] == ([] if expected_code == 0 else ["no_quantities"])


def test_stalled_reader_does_not_hold_another_exchanges_archive(tmp_path, monkeypatch):
    release = Event()
    slow_finished = Event()

    def slow():
        try:
            release.wait(timeout=2)
            return {}
        finally:
            slow_finished.set()

    monkeypatch.setattr(xueqiu_exchange_reference, "_SAMPLE_TIMEOUT", 0.25)
    try:
        summary, code = sample_in_slot(tmp_path, "202611271530", readers=[
            ("SZ000001", "szse_public_display", slow),
            ("SH600519", "sse_public_display", visible_snapshot),
        ])
        assert not slow_finished.is_set()
        assert code == 3
        rows = json.loads((tmp_path / summary["filename"]).read_text())["rows"]
        assert [row["status"] for row in rows] == ["unavailable", "observed"]
        assert "market_time" not in rows[0]
        assert "started_at" in rows[0] and "finished_at" in rows[0]
        assert rows[0]["attempt_count"] is None
        assert rows[0]["error_categories"] == ["deadline_exceeded"]
        assert rows[1]["fields"]["volume"]["display_value"] == "1"
    finally:
        release.set()
        slow_finished.wait(timeout=2)


def http(status, headers=None):
    return HTTPError("https://private.example/path", status, "PRIVATE", headers or {}, None)


@pytest.mark.parametrize("error, category, retry", [
    (TimeoutError("PRIVATE"), "timeout", True),
    (URLError(TimeoutError()), "timeout", True),
    (URLError(ConnectionResetError()), "connection_reset", True),
    (http(502), "http_502", True),
    (http(503), "http_503", True),
    (http(504), "http_504", True),
    (http(503, {"Retry-After": "60"}), "http_503", False),
    (http(401), "access_denied", False),
    (http(403), "access_denied", False),
    (http(429), "rate_limited", False),
    (http(500), "http_error", False),
    (URLError("PRIVATE timeout"), "transport_error", False),
    (ValueError("PRIVATE timed out"), "invalid_response", False),
    (RuntimeError("PRIVATE"), "unexpected_error", False),
])
def test_retry_only_explicit_transient_errors(tmp_path, error, category, retry):
    calls = []

    def read():
        calls.append(1)
        if len(calls) == 1:
            raise error
        return visible_snapshot()

    summary, code = sample_in_slot(
        tmp_path, "202611271530", readers=[("SH600519", "sse_public_display", read)]
    )
    archived = (tmp_path / summary["filename"]).read_text()
    assert "PRIVATE" not in archived and "private.example" not in archived
    row, = json.loads(archived)["rows"]
    assert row["attempt_count"] == len(calls) == (2 if retry else 1)
    assert row["error_categories"] == [category]
    assert row["status"] == ("observed" if retry else "unavailable")
    assert code == (0 if retry else 3)


@pytest.mark.parametrize("second, first_duration, calls_expected", [
    (0, 0, 2),  # Two immediate failures, never a third request.
    (0, 5, 1),  # Seven seconds remain in the total budget.
    (54, 0, 1),  # Six seconds remain in the scheduled minute.
    (-1, 0, 0),  # Before the scheduled minute.
    (60, 0, 0),  # The scheduled minute has already closed.
])
def test_total_and_scheduled_minute_budgets(
    tmp_path, monkeypatch, second, first_duration, calls_expected
):
    target = datetime(2026, 11, 27, 15, 30, tzinfo=SHANGHAI)
    elapsed = [0]
    calls = []
    monkeypatch.setattr(xueqiu_exchange_reference, "monotonic", lambda: elapsed[0])

    def read():
        calls.append(1)
        elapsed[0] += first_duration
        raise TimeoutError()

    def now():
        return target + timedelta(seconds=second + elapsed[0])

    summary, code = sample(
        tmp_path, "202611271530", now=now, readers=[("SH600519", "sse_public_display", read)]
    )
    row, = json.loads((tmp_path / summary["filename"]).read_text())["rows"]
    assert code == 3
    assert row["attempt_count"] == len(calls) == calls_expected
    assert row["error_categories"] == (
        ["timeout"] * calls_expected if calls_expected else ["outside_sample_minute"]
    )


def test_late_result_is_not_used_even_if_worker_has_already_published(monkeypatch):
    target = datetime(2026, 11, 27, 15, 30, tzinfo=SHANGHAI)
    elapsed = [0]
    monkeypatch.setattr(xueqiu_exchange_reference, "monotonic", lambda: elapsed[0])

    def read():
        elapsed[0] += 2
        return visible_snapshot(time=153100)

    completed = Queue()
    xueqiu_exchange_reference._observe(
        read, {"symbol": "SH600519", "source": "sse_public_display", "status": "unavailable"},
        completed, 1, target, lambda: target + timedelta(seconds=59 + elapsed[0]),
    )
    row = completed.get_nowait()
    assert row["attempt_count"] == 1 and row["error_categories"] == ["deadline_exceeded"]
    assert row["status"] == "unavailable" and "fields" not in row
