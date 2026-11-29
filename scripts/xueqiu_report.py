"""Build the local, offline Xueqiu sampling report for one Shanghai date."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from agent_reach.stock_research.sessions import SHANGHAI, analyze_time

if __package__:
    from .xueqiu_acceptance import SYMBOLS, WINDOWS
else:
    from xueqiu_acceptance import SYMBOLS, WINDOWS

BAD = object()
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


def _reference(record, symbol, sample_id, day):
    if record is None:
        return "未采"
    row = _by_symbol(record, symbol)
    if not row or record.get("sample_id") != sample_id or record.get("source") != "tencent":
        return "记录无效"
    when = _timestamp(row.get("started_at"))
    if when is None or when.date() != day:
        return "采集日期不符"
    state = row.get("status")
    if state not in ("observed", "partial"):
        return REF_STATUS.get(state, "记录无效") if isinstance(state, str) else "记录无效"
    fields = row.get("fields")
    if not isinstance(fields, dict):
        return "记录无效"
    price = _numeric_cell(_number(fields.get("price")))
    percent = _numeric_cell(_number(fields.get("percent")))
    stamp = _timestamp(fields.get("time"))
    return f"{price} 元/股，{percent}% @ {stamp.strftime('%m-%d %H:%M:%S') if stamp else EMPTY}"


def _row(record, symbol, day):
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
    if row.get("provider_identity_matches") is not True:
        return "/".join(errors) or "未确认来源或标的", http, EMPTY, {}, False
    evs = row.get("evidence")
    if not isinstance(evs, list) or len(evs) != 1 or not isinstance(evs[0], dict):
        return "证据不唯一", http, EMPTY, {}, False
    ev = evs[0]
    retrieved = _timestamp(ev.get("retrieved_at"))
    raw = ev.get("native_fields")
    if not retrieved or retrieved.date() != day or not isinstance(raw, dict):
        return "记录无效", http, EMPTY, {}, False
    timestamp = _numeric_cell(_number(raw.get("timestamp")))
    normalized_time = _timestamp(ev.get("market_time"))
    if normalized_time:
        timestamp += " / " + normalized_time.strftime("%m-%d %H:%M:%S")
    values = {key: _number(raw.get(key)) for key in ("current", "volume", "amount")}
    trusted = (
        row.get("observation_collected") is True
        and row.get("identity_matches") is True
        and row.get("within_window") is True
        and row.get("exit_matches") is True
        and row.get("stderr_status") == "empty"
        and ev.get("phase_matches") is True
        and record.get("status") != "window_crossed"
    )
    status = "已采" if trusted else "已采，待核验"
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
    pattern = re.compile(rf"{day.isoformat()}\.({'|'.join(WINDOWS)})\.([0-9]{{12}})\.json")
    for path in directory.glob(f"{day.isoformat()}.*.json"):
        match = pattern.fullmatch(path.name)
        if match:
            window, sid = match.groups()
            entries.setdefault((sid, window), "自主采样")
    result = []
    for (sid, window), clock in entries.items():
        primary = _load(directory / f"{day.isoformat()}.{window}.{sid}.json")
        if isinstance(primary, dict) and not (
            primary.get("format_version") == 1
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
                for key, label in (("xueqiu_exit", "雪球"), ("reference_exit", "参照")):
                    code = log[-1].get(key)
                    if type(code) is int and code in (0, 1, 2, 3, 4):
                        status += f" · {label} {code}"
                    elif code in ("timeout", "launch_failed"):
                        status += f" · {label}" + ("超时" if code == "timeout" else "启动失败")
        stamp = _timestamp(primary.get("started_at")) if isinstance(primary, dict) else None
        ordering = stamp.strftime("%H:%M:%S") if stamp and stamp.date() == day else clock
        slot_time = stamp if clock == "自主采样" else _timestamp(f"{day}T{clock}:00+08:00")
        result.append(
            (
                ordering,
                clock,
                sid,
                slot_time,
                status,
                primary,
                _load(directory / f"{sid}.reference.json"),
            )
        )
    return sorted(result, key=lambda item: (item[0], item[2]))


def write_report(directory: Path, day: date) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    entries = _entries(directory, day)
    lines = [
        f"# {day.isoformat()} 雪球三市场采样报告",
        "",
        "以下时间均为北京时间。括号内的变化以该市场上一条通过校验的当日样本为基准。"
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
        for _, clock, sid, slot_time, run_status, primary, reference in entries:
            phase = "unknown"
            if slot_time and slot_time.date() == day:
                phase = analyze_time(
                    exchange, None, slot_time, "unknown", "unknown", "unknown"
                ).session_phase
            status, http, stamp, values, eligible = _row(primary, symbol, day)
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
            columns.append(_reference(reference, symbol, sid, day))
            lines.append("| " + " | ".join(columns) + " |")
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
