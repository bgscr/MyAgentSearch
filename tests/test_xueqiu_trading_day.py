import json
from datetime import date, timedelta

import pytest

from scripts.xueqiu_trading_day import capture_day, day_plan


def test_day_plan_is_finite_and_uses_exchange_calendar():
    plan = day_plan(date(2026, 11, 30))
    assert [slot for _, slot in plan] == [
        "normal",
        "normal",
        "normal",
        "intermission",
        "fixed-price",
        "fixed-price",
        "closed",
    ]
    assert all(target.utcoffset() == timedelta(hours=8) for target, _ in plan)
    for invalid in (date(2026, 11, 29), date(2026, 10, 5), date(2027, 1, 4)):
        with pytest.raises(ValueError):
            day_plan(invalid)


def test_resume_skips_missed_and_recorded_slots_and_checks_session_each_time(tmp_path):
    plan = day_plan(date(2026, 11, 30))[:3]
    current = plan[1][0]
    availability = iter([False, True])
    calls = []

    def advance(seconds):
        nonlocal current
        current += timedelta(seconds=seconds)

    def collect(script, args):
        calls.append((script, args))
        return 3 if script == "xueqiu_acceptance.py" else 0

    def run():
        capture_day(
            plan,
            tmp_path,
            now=lambda: current,
            sleep=advance,
            has_session=lambda: next(availability),
            probe=collect,
        )

    run()
    run()
    paths = sorted(tmp_path.glob("*.slot.jsonl"))
    rows = [[json.loads(line) for line in path.read_text().splitlines()] for path in paths]
    assert [[r["status"] for r in slot] for slot in rows] == [
        ["missed"],
        ["started", "session_required"],
        ["started", "finished"],
    ]
    assert rows[-1][-1]["xueqiu_exit"] == 3 and rows[-1][-1]["reference_exit"] == 0
    assert rows[1][-1]["reference_exit"] == 0 and "xueqiu_exit" not in rows[1][-1]
    assert rows[1][-1]["exchange_exit"] == rows[-1][-1]["exchange_exit"] == 0
    assert sorted(script for script, _ in calls) == [
        "xueqiu_acceptance.py",
        "xueqiu_exchange_reference.py",
        "xueqiu_exchange_reference.py",
        "xueqiu_reference.py",
        "xueqiu_reference.py",
    ]
    for _, args in calls:
        sample = args[args.index("--sample-id") + 1]
        assert len(sample) == 12 and sample.isdecimal()


def test_failed_session_check_still_captures_public_reference(tmp_path):
    target, window = day_plan(date(2026, 11, 30))[0]
    calls = []

    def unavailable():
        raise OSError("credential store unavailable")

    def probe(script, args):
        calls.append(script)
        return 3

    capture_day(
        [(target, window)],
        tmp_path,
        now=lambda: target,
        sleep=lambda _: None,
        has_session=unavailable,
        probe=probe,
    )
    rows = [
        json.loads(line) for line in next(tmp_path.glob("*.slot.jsonl")).read_text().splitlines()
    ]
    assert sorted(calls) == ["xueqiu_exchange_reference.py", "xueqiu_reference.py"]
    assert rows[-1]["status"] == "session_check_failed" and rows[-1]["reference_exit"] == 3
    assert rows[-1]["exchange_exit"] == 3
