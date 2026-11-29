import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from threading import Event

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
        for slot in plan:
            capture_day(
                [slot],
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


@pytest.mark.parametrize("hold", ["probe", "report"])
def test_slow_previous_probe_or_report_does_not_delay_next_window(tmp_path, hold):
    plan = day_plan(date(2026, 11, 30))[:2]
    holding, next_minute, second_started = Event(), Event(), Event()

    def wait_for_second():
        holding.set()
        assert second_started.wait(10), "second slot failed to start independently"

    def probe(script, args):
        if script == "xueqiu_acceptance.py":
            if args[args.index("--sample-id") + 1].endswith("1002"):
                second_started.set()
            elif hold == "probe":
                wait_for_second()
        return 0

    def clock():
        return plan[1 if next_minute.is_set() else 0][0]

    with ThreadPoolExecutor(max_workers=1) as runner:
        future = runner.submit(
            capture_day,
            plan,
            tmp_path,
            now=clock,
            sleep=lambda _: next_minute.wait(10),
            has_session=lambda: True,
            probe=probe,
            after_slot=wait_for_second if hold == "report" else None,
        )
        try:
            assert holding.wait(10)
        finally:
            next_minute.set()
        future.result(timeout=15)
    for path in tmp_path.glob("*.slot.jsonl"):
        assert json.loads(path.read_text().splitlines()[-1])["status"] == "finished"


def test_empty_interrupted_journal_can_be_claimed_once(tmp_path):
    slot = day_plan(date(2026, 11, 30))[0]
    journal = tmp_path / "202611301000.slot.jsonl"
    journal.touch()
    called = []

    def run():
        capture_day(
            [slot],
            tmp_path,
            now=lambda: slot[0],
            sleep=lambda _: None,
            has_session=lambda: True,
            probe=lambda script, args: called.append(script) or 0,
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run) for _ in range(2)]
        for f in futures:
            f.result()
    assert sorted(called) == [
        "xueqiu_acceptance.py",
        "xueqiu_exchange_reference.py",
        "xueqiu_reference.py",
    ]
    assert [json.loads(line)["status"] for line in journal.read_text().splitlines()] == [
        "started",
        "finished",
    ]


def test_startup_report_can_wait_for_a_probe_without_delaying_the_first_slot(tmp_path):
    slot = day_plan(date(2026, 11, 30))[0]
    sampled = Event()

    def report():
        assert sampled.wait(5), "startup report blocked the first slot"

    def collect(script, args):
        sampled.set()
        return 0

    capture_day(
        [slot],
        tmp_path,
        now=lambda: slot[0],
        sleep=lambda _: None,
        has_session=lambda: True,
        probe=collect,
        on_ready=report,
    )


def test_credential_delay_preserves_on_time_references_and_skips_late_primary(tmp_path):
    target, window = day_plan(date(2026, 11, 30))[0]
    called = []
    checked = Event()
    reference_started = Event()

    def probe(script, args):
        called.append(script)
        reference_started.set()
        return 0

    def slow_session():
        assert reference_started.wait(5)
        checked.set()
        return True

    capture_day(
        [(target, window)],
        tmp_path,
        now=lambda: target + timedelta(minutes=checked.is_set()),
        sleep=lambda _: None,
        has_session=slow_session,
        probe=probe,
    )
    assert sorted(called) == ["xueqiu_exchange_reference.py", "xueqiu_reference.py"]
    last = json.loads(next(tmp_path.glob("*.slot.jsonl")).read_text().splitlines()[-1])
    assert last["status"] == "xueqiu_missed" and "xueqiu_exit" not in last


def test_journal_error_in_one_slot_does_not_stop_other_slots(tmp_path):
    plan = day_plan(date(2026, 11, 30))[:2]
    (tmp_path / "202611301000.slot.jsonl").mkdir()
    with pytest.raises(OSError, match="scheduled slots"):
        capture_day(
            plan,
            tmp_path,
            now=lambda: plan[1][0],
            sleep=lambda _: None,
            has_session=lambda: True,
            probe=lambda *_: 0,
        )
    last = json.loads((tmp_path / "202611301002.slot.jsonl").read_text().splitlines()[-1])
    assert last["status"] == "finished"
