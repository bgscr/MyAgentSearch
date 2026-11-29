"""Render local sampling journals and minimal evidence without live services."""

import json
from datetime import date

import pytest

from scripts.xueqiu_report import write_report

DAY = date(2026, 11, 30)
SYMBOL = "SH600519"


def primary(tmp, clock, price, *, across=False):
    sid = f"20261130{clock}"
    stamp = f"2026-11-30T{clock[:2]}:{clock[2:]}:12+08:00"
    row = {
        "symbol": SYMBOL,
        "started_at": stamp,
        "document_status": "valid_card",
        "observation_collected": True,
        "identity_matches": True,
        "exit_matches": True,
        "stderr_status": "empty",
        "provider_identity_matches": True,
        "within_window": not across,
        "attempts": [{"outcome": "partial", "http_status": 200}],
        "evidence": [
            {
                "native_fields": {
                    "timestamp": 1796000000123,
                    "volume": 1000 + int(price),
                    "amount": 3000,
                    "current": price,
                },
                "retrieved_at": stamp,
                "phase_matches": True,
                "market_time": None,
            }
        ],
    }
    target = tmp / f"{DAY}.normal.{sid}.json"
    data = {
        "format_version": 1,
        "sample_id": sid,
        "trading_date": str(DAY),
        "started_at": stamp,
        "status": "window_crossed" if across else "observed",
        "window": "normal",
        "rows": [row],
    }
    target.write_text(json.dumps(data))
    return target


def log(tmp, clock, status):
    sid = "20261130" + clock
    record = {"sample_id": sid, "window": "normal", "status": status}
    path = tmp / f"{sid}.slot.jsonl"
    path.write_text(json.dumps(record) + "\n")
    return path


def test_report_uses_same_market_prior_qualified_sample_and_is_repeatable(tmp_path):
    first = primary(tmp_path, "1000", 10.1)
    primary(tmp_path, "1001", 15, across=True)
    primary(tmp_path, "1002", 11.2)
    before = first.read_bytes()
    rawref = {
        "source": "tencent",
        "sample_id": "202611301002",
        "rows": [
            {
                "symbol": SYMBOL,
                "started_at": "2026-11-30T02:02:05Z",
                "status": "observed",
                "fields": {"price": 11.21, "percent": 1.1, "time": "2026-11-30T10:01:59+08:00"},
            }
        ],
    }
    (tmp_path / "202611301002.reference.json").write_text(json.dumps(rawref))
    target = write_report(tmp_path, DAY)
    text = target.read_text(encoding="utf-8")
    assert target.name == "2026-11-30.report.md"
    assert "11.2 (+1.1)" in text and "15 (+4.9)" not in text
    assert "跨窗" in text and "1796000000123" in text
    assert "11.21 元/股，1.1% @ 11-30 10:01:59" in text
    assert "10.1" not in text.split("## SZSE", 1)[1]
    assert write_report(tmp_path, DAY).read_text(encoding="utf-8") == text
    assert first.read_bytes() == before


def test_unfinished_denied_missing_and_sessionless_are_distinct(tmp_path):
    journal = log(tmp_path, "1000", "started")
    with journal.open("a") as stream:
        stream.write('{"status":"fin')
    journal = log(tmp_path, "1002", "session_required")
    event = json.loads(journal.read_text())
    journal.write_text(json.dumps({**event, "reference_exit": 0}) + "\n")
    path = primary(tmp_path, "1454", 8)
    obj = json.loads(path.read_text())
    obj["rows"][0].update(
        provider_identity_matches=False,
        attempts=[{"outcome": "authentication_failed", "http_status": 400}],
    )
    path.write_text(json.dumps(obj))
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert "已开始，未见结束" in text and "缺少会话 · 参照 0" in text
    assert "认证被拒 | 400 | — | — | — | — | 未采" in text
    assert "未见日程记录" in text


def test_post_close_rows_use_each_exchanges_own_phase(tmp_path):
    report = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    shanghai, shenzhen_beijing = report.split("## SZSE")
    shenzhen, beijing = shenzhen_beijing.split("## BSE")
    for section in (shanghai, shenzhen):
        assert "202611301502 | 盘后间隔" in section
        assert "202611301512 | 盘后定价" in section
        assert "202611301535 | 收市后" in section
    for clock in ("1502", "1512", "1525", "1535"):
        assert f"20261130{clock} | 收市后" in beijing
    assert "202611301454 | 连续竞价" in beijing


def test_malformed_data_and_injected_text_never_reach_report(tmp_path):
    primary(tmp_path, "1000", 10)
    victim = tmp_path / "2026-11-30.normal.202611301002.json"
    victim.write_bytes(b"SENTINEL_SECRET incomplete")
    log(tmp_path, "1002", "SENTINEL_LOG")
    other = tmp_path / "2026-12-01.normal.202612011000.json"
    other.write_text("SENTINEL_OTHER")
    reference = tmp_path / "202611301000.reference.json"
    reference.write_text(
        json.dumps(
            {
                "rows": [{"symbol": SYMBOL, "started_at": "x", "status": {}}],
                "sample_id": "SENTINEL",
                "source": "SENTINEL",
            }
        )
    )
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert "SENTINEL" not in text and "20261201" not in text
    assert "记录无效" in text and victim.read_bytes() == b"SENTINEL_SECRET incomplete"
    assert "已采 10:00:12" in text


def test_failed_publication_keeps_previous_report(tmp_path, monkeypatch):
    saved = write_report(tmp_path, DAY)
    before = saved.read_bytes()
    primary(tmp_path, "1000", 12)
    originals = set(tmp_path.iterdir())

    def fail(*_):
        raise OSError("private error")

    monkeypatch.setattr("scripts.xueqiu_report.os.replace", fail)
    with pytest.raises(OSError):
        write_report(tmp_path, DAY)
    assert saved.read_bytes() == before
    assert set(tmp_path.iterdir()) == originals
