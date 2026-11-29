"""Render local sampling journals and minimal evidence without live services."""

import json
from datetime import date, datetime

import pytest

from scripts.xueqiu_report import write_report

DAY = date(2026, 11, 30)
SYMBOL = "SH600519"


def primary(tmp, clock, price, *, across=False, day=DAY, window="normal"):
    sid = day.strftime("%Y%m%d") + clock
    stamp = f"{day}T{clock[:2]}:{clock[2:]}:12+08:00"
    row = {
        "symbol": SYMBOL,
        "exchange": "SSE",
        "started_at": stamp,
        "finished_at": stamp,
        "document_status": "valid_card",
        "observation_collected": True,
        "identity_matches": True,
        "exit_matches": True,
        "stderr_status": "empty",
        "provider_identity_matches": True,
        "within_window": not across,
        "attempts": [{"xueqiu": True, "outcome": "partial", "http_status": 200}],
        "evidence": [
            {
                "native_fields": {
                    "timestamp": int(datetime.fromisoformat(stamp).timestamp()) * 1000,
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
    target = tmp / f"{day}.{window}.{sid}.json"
    data = {
        "format_version": 1,
        "sample_id": sid,
        "trading_date": str(day),
        "started_at": stamp,
        "status": "window_crossed" if across else "observed",
        "window": window,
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
        "format_version": 1,
        "source": "tencent",
        "sample_id": "202611301002",
        "rows": [
            {
                "symbol": SYMBOL,
                "started_at": "2026-11-30T02:02:05Z",
                "finished_at": "2026-11-30T02:02:06Z",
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
    assert "跨窗" in text and "1796004012000" in text
    assert "行情与采集跨分钟，11.21 元/股，1.1% @ 11-30 10:01:59" in text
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
        attempts=[{"xueqiu": True, "outcome": "authentication_failed", "http_status": 400}],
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


@pytest.mark.parametrize(
    ("source_stamp", "normalized", "expected"),
    [
        ("2026-11-27T15:00:00+08:00", None, "原生时间戳日期或单位待核验"),
        ("2026-11-30T10:01:13+08:00", None, "行情时间不符"),
        ("2026-11-30T10:01:12+08:00", "2026-11-27T15:00:00+08:00", "行情时间不符"),
        ("2026-11-30T10:01:12+08:00", "PRIVATE_VALUE", "行情时间缺失或无效"),
    ],
)
def test_stale_or_inconsistent_source_time_never_advances_delta_baseline(
    tmp_path, source_stamp, normalized, expected
):
    primary(tmp_path, "1000", 10)
    path = primary(tmp_path, "1001", 96)
    primary(tmp_path, "1002", 12)
    obj = json.loads(path.read_text())
    evidence = obj["rows"][0]["evidence"][0]
    evidence["native_fields"]["timestamp"] = (
        int(datetime.fromisoformat(source_stamp).timestamp()) * 1000
    )
    evidence["market_time"] = normalized
    path.write_text(json.dumps(obj))
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert f"已采，{expected} 10:01:12" in text
    assert "12 (+2)" in text and "96 (+" not in text and "PRIVATE_VALUE" not in text


@pytest.mark.parametrize("sample_id", ["1", "00000000001"])
def test_manual_id_preserves_numeric_identifier_and_checks_receipt_time(tmp_path, sample_id):
    old = primary(tmp_path, "1001", 29)
    obj = json.loads(old.read_text())
    old.unlink()
    obj["sample_id"] = sample_id
    obj["rows"][0]["started_at"] = "2026-11-30T10:01:13+08:00"
    obj["rows"][0]["finished_at"] = "2026-11-30T10:01:14+08:00"
    (tmp_path / f"{DAY}.normal.{sample_id}.json").write_text(json.dumps(obj))
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert f"自主采样 / {sample_id}" in text and "证据时间不在采集期间" in text


def test_primary_flags_do_not_override_source_or_exchange_identity(tmp_path):
    path = primary(tmp_path, "1000", 123456)
    record = json.loads(path.read_text())
    record["rows"][0]["attempts"][0]["xueqiu"] = False
    path.write_text(json.dumps(record))
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert "未确认来源或标的" in text and "123456" not in text


def test_same_day_closing_timestamp_allows_delta_of_returned_post_close_snapshots(tmp_path):
    closing = "2026-11-30T15:00:00+08:00"
    for clock, window, volume in (
        ("1502", "intermission", 40000),
        ("1512", "fixed-price", 40500),
        ("1535", "closed", 40800),
    ):
        path = primary(tmp_path, clock, 10, window=window)
        record = json.loads(path.read_text())
        evidence = record["rows"][0]["evidence"][0]
        evidence["native_fields"].update(
            timestamp=int(datetime.fromisoformat(closing).timestamp()) * 1000,
            volume=volume,
            amount=10 * volume,
        )
        path.write_text(json.dumps(record))
    report = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert "两次返回快照之差" in report and "行情与采集跨交易窗 15:35:12" in report
    assert "40500 (+500) | 405000 (+5000)" in report
    assert "40800 (+300) | 408000 (+3000)" in report


def test_previous_second_in_adjacent_minute_keeps_comparable_returned_snapshot(tmp_path):
    primary(tmp_path, "1000", 10)
    path = primary(tmp_path, "1002", 12)
    obj = json.loads(path.read_text())
    at_minute = "2026-11-30T10:02:00+08:00"
    source = "2026-11-30T10:01:59+08:00"
    row = obj["rows"][0]
    row.update(started_at=at_minute, finished_at=at_minute)
    evidence = row["evidence"][0]
    evidence.update(retrieved_at=at_minute, market_time=source)
    evidence["native_fields"]["timestamp"] = int(datetime.fromisoformat(source).timestamp()) * 1000
    path.write_text(json.dumps(obj))
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert "已采，行情与采集跨分钟 10:02:00" in text and "12 (+2)" in text


def test_weekend_observations_cannot_advance_baseline_even_with_matching_timestamps(tmp_path):
    weekend = date(2026, 11, 29)
    primary(tmp_path, "1000", 10, day=weekend)
    primary(tmp_path, "1002", 12, day=weekend)
    text = write_report(tmp_path, weekend).read_text(encoding="utf-8")
    assert "采集不在计划交易窗" in text and "12 (+2)" not in text


def test_missed_xueqiu_probe_is_distinct_from_missed_public_captures(tmp_path):
    log(tmp_path, "1000", "xueqiu_missed")
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert "雪球错过时点" in text


def exchange_capture(tmp_path):
    def display(value, unit, places):
        return {"display_value": value, "display_unit": unit, "display_decimals": places}

    row = {
        "symbol": SYMBOL,
        "source": "sse_public_display",
        "status": "observed",
        "started_at": "2026-11-30T02:00:12Z",
        "finished_at": "2026-11-30T10:00:15+08:00",
        "market_time": "2026-11-30T10:00:09+08:00",
        "fields": {
            "volume": display("123.40", "万手", 2),
            "amount": display("3.5", "亿元", 2),
            "post_close_volume": display("0", "手", 0),
            "post_close_amount": display(None, "元", 0),
        },
    }
    unavailable = {
        **row,
        "source": "szse_public_display",
        "symbol": "SZ000001",
        "fields": {},
        "market_time": None,
        "status": "unavailable",
    }
    obj = {"format_version": 1, "sample_id": "202611301000", "rows": [row, unavailable]}
    return tmp_path / "202611301000.exchange.json", obj


def test_report_projects_exchange_display_precision_only_on_matching_exchange(tmp_path):
    old_report = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert "交易所公开页面量额参照" not in old_report
    path, capture = exchange_capture(tmp_path)
    path.write_text(json.dumps(capture))
    report = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    shanghai, remainder = report.split("## SZSE")
    shenzhen, beijing = remainder.split("## BSE")
    assert "已采 | 10:00:09 | 123.40 万手 | 3.50 亿元 | 0 手 | 缺项" in shanghai
    assert "202611301002 | 未采 |" in shanghai
    assert "202611301000 | 不可用 |" in shenzhen and "123.40" not in shenzhen
    assert "交易所公开页面量额参照" not in beijing


@pytest.mark.parametrize(
    ("field", "value", "expected"),
    [
        ("source", "szse_public_display", "来源不符"),
        ("symbol", "SH600001", "标的缺失或重复"),
        ("market_time", "2026-11-29T15:30:00+08:00", "行情时间不符"),
        ("market_time", "2026-11-30T10:00:16+08:00", "行情时间不符"),
        ("market_time", "2026-11-30T10:00:09", "行情时间缺失或无效"),
        ("finished_at", "2026-12-01T10:00:15+08:00", "采集时间不符"),
        ("fields", None, "量额字段缺失"),
    ],
)
def test_exchange_report_rejects_mismatches(tmp_path, field, value, expected):
    path, obj = exchange_capture(tmp_path)
    obj["rows"][0][field] = value
    path.write_text(json.dumps(obj))
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert expected in text and "123.40 万手" not in text


def test_exchange_report_does_not_echo_bad_display_fields_or_round_unverified_value(tmp_path):
    path, obj = exchange_capture(tmp_path)
    row = obj["rows"][0]
    row["market_time"] = "2026-11-30T09:59:55+08:00"
    row["fields"]["volume"]["display_unit"] = {"secret": "SENTINEL"}
    row["fields"]["amount"]["display_value"] = "1|SENTINEL"
    row["fields"]["post_close_volume"]["display_value"] = "0.001"
    row["fields"]["post_close_amount"].update(display_value="42", display_decimals=True)
    path.write_text(json.dumps(obj))
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert (
        "已采，行情与采集跨分钟 | 09:59:55 | 单位不符 | 数值无效 | 数值与精度不符 | 精度缺失或无效"
        in text
    )
    assert "SENTINEL" not in text


def test_exchange_file_missing_after_failed_schedule_is_marked_uncollected(tmp_path):
    journal = log(tmp_path, "1000", "finished")
    journal.write_text(
        json.dumps({**json.loads(journal.read_text()), "exchange_exit": "timeout"}) + "\n"
    )
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert "交易所超时" in text and "202611301000 | 未采 |" in text


def test_source_collection_must_match_scheduled_window_and_minute(tmp_path):
    _, obj = exchange_capture(tmp_path)
    sid = "202611301502"
    wrong = "2026-11-30T15:12:01+08:00"
    obj["sample_id"] = sid
    obj["rows"][0].update(started_at=wrong, finished_at=wrong, market_time=wrong)
    (tmp_path / f"{sid}.exchange.json").write_text(json.dumps(obj))
    obj = {
        "format_version": 1,
        "source": "tencent",
        "sample_id": sid,
        "rows": [
            {
                "symbol": SYMBOL,
                "status": "observed",
                "started_at": wrong,
                "finished_at": wrong,
                "fields": {"price": 54321, "time": wrong},
            }
        ],
    }
    (tmp_path / f"{sid}.reference.json").write_text(json.dumps(obj))
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert (
        text.count("采集不在计划交易窗") >= 2 and "123.40 万手" not in text and "54321" not in text
    )


def test_closed_market_result_can_display_earlier_exchange_snapshot_with_phase_label(tmp_path):
    _, obj = exchange_capture(tmp_path)
    sid = "202611301535"
    obj["sample_id"] = sid
    now = "2026-11-30T15:35:00+08:00"
    obj["rows"][0].update(started_at=now, finished_at=now, market_time="2026-11-30T15:25:12+08:00")
    (tmp_path / f"{sid}.exchange.json").write_text(json.dumps(obj))
    text = write_report(tmp_path, DAY).read_text(encoding="utf-8")
    assert "已采，行情与采集跨交易窗 | 15:25:12 | 123.40 万手" in text
