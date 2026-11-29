from datetime import datetime, timedelta

import pytest

from agent_reach.stock_research.sessions import SHANGHAI, analyze_time


def local(value):
    return datetime.fromisoformat(value).replace(tzinfo=SHANGHAI)


@pytest.mark.parametrize(
    ("clock", "expected"),
    [
        ("09:14", "pre_open"),
        ("09:15", "opening_auction"),
        ("09:25", "opening_intermission"),
        ("09:30", "continuous_trading"),
        ("11:30", "midday_break"),
        ("13:00", "continuous_trading"),
        ("14:57", "closing_auction"),
        ("15:00", "post_close_intermission"),
        ("15:05", "post_close_fixed_price"),
        ("15:30", "closed"),
    ],
)
@pytest.mark.parametrize("exchange", ["SSE", "SZSE"])
def test_session_boundaries(exchange, clock, expected):
    now = local("2026-07-06T" + clock)
    result = analyze_time(exchange, now, now, "unknown", "unknown", "unknown")
    assert result.session_phase == expected
    assert result.rule_set_id == f"{exchange.lower()}_stock_sessions_2026_07_06"


@pytest.mark.parametrize(
    ("seconds", "active", "expected"),
    [
        (60, None, "fresh"),
        (61, True, "soft_stale"),
        (300, True, "soft_stale"),
        (301, True, "hard_stale"),
        (301, None, "unknown"),
        (301, False, "unknown"),
    ],
)
def test_age_while_trading(seconds, active, expected):
    now = local("2026-07-06T10:00")
    quote = now - timedelta(seconds=seconds)
    result = analyze_time(
        "SZSE",
        quote,
        now,
        "auction_and_continuous",
        "unknown",
        "auction_and_continuous",
        security_active=active,
    )
    assert (result.price_freshness, result.volume_freshness, result.amount_freshness) == (
        expected,
        "unknown",
        expected,
    )


def test_holidays_pause_and_resumption():
    quote = local("2026-09-30T15:30")
    for when in ("2026-10-01T10:00", "2026-10-04T15:06", "2026-10-08T09:14"):
        result = analyze_time(
            "SSE",
            quote,
            local(when),
            "official_close",
            "auction_and_continuous",
            "consolidated_day",
        )
        assert (result.price_freshness, result.volume_freshness, result.amount_freshness) == (
            "fresh",
            "unknown",
            "fresh",
        )
    result = analyze_time(
        "SSE", quote, local("2026-10-09T17:00"), "official_close", "unknown", "consolidated_day"
    )
    assert result.price_freshness == result.amount_freshness == "unknown"


def test_post_close_fixed_price_and_quantity_have_separate_scopes():
    now = local("2026-08-03T15:06")
    result = analyze_time(
        "SSE", now, now, "official_close", "auction_and_continuous", "post_close_fixed_price"
    )
    assert (result.price_freshness, result.volume_freshness, result.amount_freshness) == (
        "fresh",
        "unknown",
        "fresh",
    )
    bse = analyze_time("BSE", now, now, "official_close", "auction_and_continuous", "unknown")
    assert bse.session_phase == "closed"
    assert bse.volume_freshness == "fresh"


def test_midday_pause_and_unknown_inputs():
    quote = local("2026-08-03T11:30")
    now = local("2026-08-03T12:45")
    result = analyze_time("SSE", quote, now, "auction_and_continuous", "unknown", "unknown")
    assert result.price_freshness == "fresh"
    for unavailable in ({"rules": None}, {"calendar": None}):
        assert (
            analyze_time(
                "SSE", quote, now, "official_close", "unknown", "unknown", **unavailable
            ).session_phase
            == "unknown"
        )
    for outside in ("2026-07-05T12:00", "2027-01-04T12:00"):
        assert (
            analyze_time(
                "SSE", quote, local(outside), "official_close", "unknown", "unknown"
            ).session_phase
            == "unknown"
        )
