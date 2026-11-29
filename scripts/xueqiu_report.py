"""Build the local, offline Xueqiu sampling report for one Shanghai date."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path

from agent_reach.stock_research.sessions import SHANGHAI, analyze_time

if __package__:
    from .xueqiu_acceptance import SYMBOLS, WINDOWS, slot
else:
    from xueqiu_acceptance import SYMBOLS, WINDOWS, slot

BAD = object()
EXCHANGE_FILE_MISSING = object()
PHASE_NAMES = {
    "continuous_trading": "连续竞价",
    "post_close_intermission": "盘后间隔",
    "post_close_fixed_price": "盘后定价",
    "closed": "收市后",
}
LOG_STATUS = {
    "started": "已开始，未见结束",
    "finished": "已结束",
    "missed": "错过时点",
    "xueqiu_missed": "雪球错过时点",
    "session_required": "缺少会话",
    "session_check_failed": "会话检查失败",
}
DOC_STATUS = {
    "invalid": "文档无效",
    "error_envelope": "CLI 错误",
    "timeout": "CLI 超时",
    "launch_failure": "启动失败",
    "not_run": "未执行",
}
OUTCOMES = {
    "authentication_failed": "认证被拒",
    "permission_denied": "权限被拒",
    "rate_limited": "限流",
    "not_found": "无行情",
    "transient_failure": "临时故障",
    "permanent_failure": "请求失败",
    "invalid_payload": "无效响应",
    "deadline_exceeded": "超过时限",
    "unsupported": "不支持",
}
REF_STATUS = {
    "cli_failure": "CLI 失败",
    "invalid_card": "文档无效",
    "timeout": "超时",
    "source_mismatch": "来源不符",
    "identity_mismatch": "标的不符",
    "unavailable": "不可用",
}
EMPTY = "—"
EXCHANGE_SOURCES = {"SSE": "sse_public_display", "SZSE": "szse_public_display"}
VOLUME_UNITS = ("股", "千股", "万股", "亿股", "手", "千手", "万手", "亿手")
AMOUNT_UNITS = ("元", "千元", "万元", "百万元", "亿元")
CAPTURE_MINUTE_NOTES = ("采集与计划跨分钟", "采集结束跨分钟")
SNAPSHOT_NOTES = ("行情与采集跨交易窗", "行情与采集跨分钟", "采集结束跨分钟")


def _load(path, lines=False):
    try:
        if path.is_symlink() or path.stat().st_size > 1024 * 1024:
            return BAD
        data = path.read_text(encoding="utf-8")
        if lines:
            chunks = data.splitlines()
            if chunks and not data.endswith("\n"):
                # A concurrent reader can see the runner's final line mid-write.
                try:
                    json.loads(chunks[-1])
                except ValueError:
                    chunks.pop()
            obj = [json.loads(line) for line in chunks]
            return obj if all(isinstance(item, dict) for item in obj) else BAD
        obj = json.loads(data)
        return obj if isinstance(obj, dict) else BAD
    except FileNotFoundError:
        return None
    except (OSError, ValueError, RecursionError):
        return BAD


def _timestamp(value):
    if not isinstance(value, str) or len(value) > 40:
        return None
    try:
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value.astimezone(SHANGHAI) if value.utcoffset() is not None else None
    except (ValueError, OverflowError):
        return None


def _number(value):
    if type(value) not in (int, float):
        return None
    result = Decimal(str(value))
    return (
        result
        if result.is_finite() and abs(result) <= 10**30 and result.adjusted() >= -30
        else None
    )


def _numeric_cell(value, previous=None):
    if value is None:
        return EMPTY
    text = format(value, "f")
    return text if previous is None else f"{text} ({value - previous:+f})"


def _by_symbol(record, symbol):
    if not isinstance(record, dict) or not isinstance(record.get("rows"), list):
        return None
    matches = [r for r in record["rows"] if isinstance(r, dict) and r.get("symbol") == symbol]
    return matches[0] if len(matches) == 1 else None


def _capture_issue(day, window, target, start, finish):
    if start is None or finish is None:
        return "采集时间缺失或无效"
    if (
        target is None
        or target.date() != day
        or start.date() != day
        or finish.date() != day
        or finish < start
    ):
        return "采集时间不符"
    interval = slot(window, target)
    if interval is None or slot(window, start) != interval or slot(window, finish) != interval:
        return "采集不在计划交易窗"
    target_minute = target.replace(second=0, microsecond=0)
    if start.replace(second=0, microsecond=0) != target_minute:
        return "采集与计划跨分钟"
    if finish.replace(second=0, microsecond=0) != target_minute:
        return "采集结束跨分钟"
    return None


def _market_issue(window, start, cutoff, market_time):
    if market_time is None:
        return "行情时间缺失或无效"
    if market_time.date() != start.date() or market_time > cutoff:
        return "行情时间不符"
    if slot(window, market_time) != slot(window, start):
        return "行情与采集跨交易窗"
    if market_time.replace(second=0, microsecond=0) != start.replace(second=0, microsecond=0):
        return "行情与采集跨分钟"
    return None


def _native_time_candidate(value, day):
    """Find a unique plausible epoch scale for this date, without asserting its semantics."""
    if value is None:
        return None
    midnight = datetime.combine(day, time.min, SHANGHAI)
    epoch = int(midnight.timestamp())
    for scale in (1, 1000, 1000000):
        seconds = value / scale - epoch
        if 0 <= seconds < 86400:
            return midnight + timedelta(microseconds=int(seconds * 1000000))
    return None


def _reference(record, symbol, sample_id, day, window, target):
    if record is None:
        return "未采"
    row = _by_symbol(record, symbol)
    if (
        not row
        or type(record.get("format_version")) is not int
        or record["format_version"] != 1
        or record.get("sample_id") != sample_id
        or record.get("source") != "tencent"
    ):
        return "记录无效"
    start, finish = _timestamp(row.get("started_at")), _timestamp(row.get("finished_at"))
    capture_note = _capture_issue(day, window, target, start, finish)
    if capture_note and capture_note not in CAPTURE_MINUTE_NOTES:
        return capture_note
    state = row.get("status")
    if state not in ("observed", "partial"):
        return REF_STATUS.get(state, "记录无效") if isinstance(state, str) else "记录无效"
    fields = row.get("fields")
    if not isinstance(fields, dict):
        return "记录无效"
    price = _numeric_cell(_number(fields.get("price")))
    percent = _numeric_cell(_number(fields.get("percent")))
    stamp = _timestamp(fields.get("time"))
    issue = _market_issue(window, start, finish, stamp)
    if issue and issue not in SNAPSHOT_NOTES:
        return issue
    snapshot = f"{price} 元/股，{percent}% @ {stamp.strftime('%m-%d %H:%M:%S') if stamp else EMPTY}"
    return "，".join(item for item in (capture_note, issue, snapshot) if item)


def _display_value(field, units):
    if field is None or (isinstance(field, dict) and field.get("display_value") is None):
        return "缺项"
    if not isinstance(field, dict):
        return "字段无效"
    value = field.get("display_value")
    unit = field.get("display_unit")
    decimals = field.get("display_decimals")
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,24}(?:\.[0-9]{1,12})?", value):
        return "数值无效"
    if unit not in units:
        return "单位不符"
    if type(decimals) is not int or not 0 <= decimals <= 12:
        return "精度缺失或无效"
    numeric = Decimal(value)
    shown = f"{numeric:.{decimals}f}"
    if Decimal(shown) != numeric:
        return "数值与精度不符"
    return f"{shown} {unit}"


def _exchange_cells(record, exchange, symbol, sample_id, day, window, target):
    blank = [EMPTY] * 5
    if record is None or record is EXCHANGE_FILE_MISSING:
        return ["未采", *blank]
    if (
        not isinstance(record, dict)
        or type(record.get("format_version")) is not int
        or (record["format_version"] != 1 or record.get("sample_id") != sample_id)
    ):
        return ["样本记录无效", *blank]
    row = _by_symbol(record, symbol)
    if row is None:
        return ["标的缺失或重复", *blank]
    if row.get("source") != EXCHANGE_SOURCES[exchange]:
        return ["来源不符", *blank]
    start, finish = _timestamp(row.get("started_at")), _timestamp(row.get("finished_at"))
    capture_note = _capture_issue(day, window, target, start, finish)
    if capture_note and capture_note not in CAPTURE_MINUTE_NOTES:
        return [capture_note, *blank]
    if row.get("status") == "unavailable":
        return ["不可用", *blank]
    if row.get("status") != "observed":
        return ["记录无效", *blank]
    market_time = _timestamp(row.get("market_time"))
    issue = _market_issue(window, start, finish, market_time)
    if issue in ("行情时间缺失或无效", "行情时间不符"):
        return [issue, *blank]
    fields = row.get("fields")
    if not isinstance(fields, dict):
        return ["量额字段缺失", market_time.strftime("%H:%M:%S"), *([EMPTY] * 4)]
    status = "，".join(item for item in ("已采", capture_note, issue) if item)
    return [
        status,
        market_time.strftime("%H:%M:%S"),
        _display_value(fields.get("volume"), VOLUME_UNITS),
        _display_value(fields.get("amount"), AMOUNT_UNITS),
        _display_value(fields.get("post_close_volume"), VOLUME_UNITS),
        _display_value(fields.get("post_close_amount"), AMOUNT_UNITS),
    ]


def _row(record, exchange, symbol, day, window, target):
    """Return a fixed status, bounded HTTP list, evidence time and audited numeric observations."""
    empty: tuple[str, str, dict, bool] = (EMPTY, EMPTY, {}, False)
    if record is None:
        return ("未采", *empty)
    row = _by_symbol(record, symbol)
    if not row:
        return ("记录无效", *empty)
    attempts = row.get("attempts")
    if not isinstance(attempts, list) or not all(isinstance(a, dict) for a in attempts):
        return ("记录无效", *empty)
    if row.get("exchange") != exchange or any(a.get("xueqiu") is not True for a in attempts):
        return ("未确认来源或标的", *empty)
    http = (
        "/".join(
            str(a["http_status"])
            for a in attempts
            if type(a.get("http_status")) is int and 100 <= a["http_status"] <= 599
        )
        or EMPTY
    )
    state = row.get("document_status")
    if state != "valid_card":
        status = DOC_STATUS.get(state, "记录无效") if isinstance(state, str) else "记录无效"
        return status, http, EMPTY, {}, False
    errors = [
        OUTCOMES[a["outcome"]]
        for a in attempts
        if isinstance(a.get("outcome"), str) and a["outcome"] in OUTCOMES
    ]
    if row.get("provider_identity_matches") is not True or not attempts:
        return "/".join(errors) or "未确认来源或标的", http, EMPTY, {}, False
    evs = row.get("evidence")
    if not isinstance(evs, list) or len(evs) != 1 or not isinstance(evs[0], dict):
        return "证据不唯一", http, EMPTY, {}, False
    ev = evs[0]
    retrieved = _timestamp(ev.get("retrieved_at"))
    raw = ev.get("native_fields")
    if not retrieved or retrieved.date() != day or not isinstance(raw, dict):
        return "记录无效", http, EMPTY, {}, False
    raw_stamp = _number(raw.get("timestamp"))
    timestamp = _numeric_cell(raw_stamp)
    normalized_time = _timestamp(ev.get("market_time"))
    if normalized_time:
        timestamp += " / " + normalized_time.strftime("%m-%d %H:%M:%S")
    values = {key: _number(raw.get(key)) for key in ("current", "volume", "amount")}
    collected = (
        row.get("observation_collected") is True
        and row.get("identity_matches") is True
        and row.get("within_window") is True
        and row.get("exit_matches") is True
        and row.get("stderr_status") == "empty"
        and ev.get("phase_matches") is True
        and record.get("status") != "window_crossed"
    )
    start, finish = _timestamp(row.get("started_at")), _timestamp(row.get("finished_at"))
    capture_note = _capture_issue(day, window, target, start, finish)
    notes = [capture_note] if capture_note else []
    if not capture_note or capture_note in CAPTURE_MINUTE_NOTES:
        if not start <= retrieved <= finish:
            notes.append("证据时间不在采集期间")
        if ev.get("market_time") is not None:
            note = _market_issue(window, start, retrieved, normalized_time)
            if note:
                notes.append(note)
        candidate = _native_time_candidate(raw_stamp, day)
        note = (
            _market_issue(window, start, retrieved, candidate)
            if candidate
            else "原生时间戳日期或单位待核验"
        )
        if note:
            notes.append(note)
    trusted = collected and all(note in SNAPSHOT_NOTES for note in notes)
    if not collected:
        notes.append("待核验")
    status = "，".join(["已采", *dict.fromkeys(notes)])
    if record.get("status") == "window_crossed" or row.get("within_window") is False:
        status = "跨窗"
    return f"{status} {retrieved:%H:%M:%S}", http, timestamp, values, trusted


def _entries(directory, day):
    # Import the actual schedule lazily so its runner can call write_report in turn.
    if __package__:
        from .xueqiu_trading_day import SLOTS
    else:
        from xueqiu_trading_day import SLOTS

    prefix = day.strftime("%Y%m%d")
    entries = {(prefix + clock.replace(":", ""), window): clock for clock, window in SLOTS}
    for path in directory.glob(f"{prefix}????.slot.jsonl"):
        sid = path.name.split(".")[0]
        if not re.fullmatch(r"[0-9]{12}", sid) or any(key[0] == sid for key in entries):
            continue
        log = _load(path, lines=True)
        if isinstance(log, list) and log and log[0].get("window") in WINDOWS:
            entries[(sid, log[0]["window"])] = sid[8:10] + ":" + sid[10:]
    pattern = re.compile(rf"{day.isoformat()}\.({'|'.join(WINDOWS)})\.([0-9]{{1,12}})\.json")
    for path in directory.glob(f"{day.isoformat()}.*.json"):
        match = pattern.fullmatch(path.name)
        if match:
            window, sid = match.groups()
            entries.setdefault((sid, window), "自主采样")
    result = []
    for (sid, window), clock in entries.items():
        primary = _load(directory / f"{day.isoformat()}.{window}.{sid}.json")
        if isinstance(primary, dict) and not (
            type(primary.get("format_version")) is int
            and primary["format_version"] == 1
            and primary.get("sample_id") == sid
            and primary.get("trading_date") == day.isoformat()
            and primary.get("window") == window
            and primary.get("status") in ("observed", "incomplete", "window_crossed")
        ):
            primary = BAD
        log = _load(directory / f"{sid}.slot.jsonl", lines=True) if sid.startswith(prefix) else None
        status = "未见日程记录"
        if log is BAD:
            status = "日程记录无效"
        elif isinstance(log, list):
            valid = all(
                line.get("sample_id") == sid
                and line.get("window") == window
                and isinstance(line.get("status"), str)
                and line["status"] in LOG_STATUS
                for line in log
            )
            status = (
                LOG_STATUS[log[-1]["status"]]
                if valid and log
                else "记录未写完"
                if not log
                else "日程记录无效"
            )
            if valid and log:
                for key, label in (
                    ("xueqiu_exit", "雪球"),
                    ("reference_exit", "参照"),
                    ("exchange_exit", "交易所"),
                ):
                    code = log[-1].get(key)
                    if type(code) is int and code in (0, 1, 2, 3, 4):
                        status += f" · {label} {code}"
                    elif code in ("timeout", "launch_failed"):
                        status += f" · {label}" + ("超时" if code == "timeout" else "启动失败")
        stamp = _timestamp(primary.get("started_at")) if isinstance(primary, dict) else None
        slot_time = stamp if clock == "自主采样" else _timestamp(f"{day}T{clock}:00+08:00")
        ordering = (
            slot_time.strftime("%H:%M:%S") if slot_time and slot_time.date() == day else clock
        )
        exchange_record = _load(directory / f"{sid}.exchange.json")
        if (
            exchange_record is None
            and isinstance(log, list)
            and any("exchange_exit" in line for line in log)
        ):
            exchange_record = EXCHANGE_FILE_MISSING
        result.append(
            (
                ordering,
                clock,
                sid,
                window,
                slot_time,
                status,
                primary,
                _load(directory / f"{sid}.reference.json"),
                exchange_record,
            )
        )
    return sorted(result, key=lambda item: (item[0], item[2]))


def write_report(directory: Path, day: date) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    entries = _entries(directory, day)
    lines = [
        f"# {day.isoformat()} 雪球三市场采样报告",
        "",
        "以下时间均为北京时间。括号内是同一标的按计划采集的两次返回快照之差。"
        "同日来源时间停留在较早分钟或较早交易窗时，仍可比较返回值，行中注明时间差异。"
        "雪球原生时间戳保留原值，价格、量、额保留来源数值。时间语义、数值单位和盘后统计范围仍需独立核验。",
        "",
        "腾讯参照展示快照价格、涨跌幅和来源时间。它未提供本次量额口径的独立证明。"
        "未采、拒绝访问、参考缺席或数值未变，均不能证明停牌、零成交或行情已完成验证。",
        "",
    ]
    for exchange, symbol in SYMBOLS:
        lines.extend(
            [
                f"## {exchange} · {symbol}",
                "",
                "| 计划时间 / 样本编号 | 交易阶段 | 日程 | 雪球实采 | HTTP | 来源行情时间候选 | 现价 (差) | 成交量 (差) | 成交额 (差) | 腾讯参照 |",
                "|---|---|---|---|---|---|---:|---:|---:|---|",
            ]
        )
        previous: dict[str, Decimal] = {}
        for _, clock, sid, window, slot_time, run_status, primary, reference, _ in entries:
            phase = "unknown"
            if slot_time and slot_time.date() == day:
                phase = analyze_time(
                    exchange, None, slot_time, "unknown", "unknown", "unknown"
                ).session_phase
            status, http, stamp, values, eligible = _row(
                primary, exchange, symbol, day, window, slot_time
            )
            columns = [
                f"{clock} / {sid}",
                PHASE_NAMES.get(phase, "未知"),
                run_status,
                status,
                http,
                stamp,
            ]
            for field in ("current", "volume", "amount"):
                value = values.get(field)
                columns.append(_numeric_cell(value, previous.get(field) if eligible else None))
                if eligible and value is not None:
                    previous[field] = value
            columns.append(_reference(reference, symbol, sid, day, window, slot_time))
            lines.append("| " + " | ".join(columns) + " |")
        lines.append("")
        if exchange in EXCHANGE_SOURCES and any(entry[-1] is not None for entry in entries):
            lines.extend(
                [
                    "### 交易所公开页面量额参照",
                    "",
                    "以下数值保留页面单位与显示精度。成交量额和盘后分项各自列示。",
                    "",
                    "| 计划时间 / 样本编号 | 状态 | 来源行情时间 | 页面成交量 | 页面成交额 | 盘后成交量 | 盘后成交额 |",
                    "|---|---|---|---:|---:|---:|---:|",
                ]
            )
            for _, clock, sid, window, slot_time, _, _, _, rec in entries:
                cells = _exchange_cells(rec, exchange, symbol, sid, day, window, slot_time)
                lines.append("| " + " | ".join([f"{clock} / {sid}", *cells]) + " |")
            lines.append("")
    target = directory / f"{day.isoformat()}.report.md"
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=directory, delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write("\n".join(lines))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--date", required=True, type=date.fromisoformat)
    args = parser.parse_args()
    try:
        path = write_report(args.output_dir, args.date)
    except OSError:
        print("无法写入当日报告。", file=sys.stderr)
        return 1
    print(path.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
