"""Exchange session and freshness policy for timestamped A-share observations."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

# Mainland exchanges use UTC+08 throughout the supported period.
SHANGHAI = timezone(timedelta(hours=8))
Calendar = Callable[[str, date], bool | None]


@dataclass(frozen=True)
class TradingRuleSet:
    exchange: str
    rule_set_id: str
    effective_from: date
    effective_until: date | None
    post_close: bool
    source_url: str


BUILTIN_RULES = (
    TradingRuleSet(
        "SSE",
        "sse_stock_sessions_2026_07_06",
        date(2026, 7, 6),
        None,
        True,
        "https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/exchange/c/c_20260424_10816482.shtml",
    ),
    TradingRuleSet(
        "SZSE",
        "szse_stock_sessions_2026_07_06",
        date(2026, 7, 6),
        None,
        True,
        "https://investor.szse.cn/lawrules/rule/trade/t20260424_620190.html",
    ),
    TradingRuleSet(
        "BSE",
        "bse_stock_sessions_2026_07_06",
        date(2026, 7, 6),
        None,
        False,
        "https://www.bse.cn/jygl_list/200028217.html",
    ),
)

# Official 2026 annual closure notices are linked in the Phase 1 research record.
_HOLIDAYS_2026 = (
    (101, 103),
    (215, 223),
    (404, 406),
    (501, 505),
    (619, 621),
    (925, 927),
    (1001, 1007),
)


def exchange_calendar(exchange: str, day: date) -> bool | None:
    if day.year != 2026 or exchange not in {"SSE", "SZSE", "BSE"}:
        return None
    month_day = day.month * 100 + day.day
    return day.weekday() < 5 and not any(lo <= month_day <= hi for lo, hi in _HOLIDAYS_2026)


BUILTIN_CALENDAR = exchange_calendar

_PHASES = (
    (time(9, 15), "pre_open"),
    (time(9, 25), "opening_auction"),
    (time(9, 30), "opening_intermission"),
    (time(11, 30), "continuous_trading"),
    (time(13), "midday_break"),
    (time(14, 57), "continuous_trading"),
    (time(15), "closing_auction"),
)


def _phase(local: datetime, trading_day: bool, rule: TradingRuleSet) -> str:
    if trading_day:
        for end, phase in _PHASES:
            if local.time() < end:
                return phase
        if rule.post_close:
            if local.time() < time(15, 5):
                return "post_close_intermission"
            if local.time() < time(15, 30):
                return "post_close_fixed_price"
    return "closed"


@dataclass(frozen=True)
class SessionAssessment:
    rule_set_id: str | None
    session_phase: str = "unknown"
    price_freshness: str = "unknown"
    volume_freshness: str = "unknown"
    amount_freshness: str = "unknown"


def analyze_time(
    exchange: str,
    market_time: datetime | None,
    retrieved_at: datetime,
    price_scope: str,
    volume_scope: str,
    amount_scope: str,
    *,
    calendar: Calendar | None = BUILTIN_CALENDAR,
    rules: Sequence[TradingRuleSet] | None = BUILTIN_RULES,
    security_active: bool | None = None,
) -> SessionAssessment:
    if retrieved_at.utcoffset() is None:
        return SessionAssessment(None)
    now = retrieved_at.astimezone(SHANGHAI)
    day = now.date()
    rule = next(
        (
            r
            for r in rules or ()
            if r.exchange == exchange
            and r.effective_from <= day
            and (r.effective_until is None or day < r.effective_until)
        ),
        None,
    )
    if rule is None:
        return SessionAssessment(None)
    if calendar is None or (trading_day := calendar(exchange, day)) is None:
        return SessionAssessment(rule.rule_set_id)
    phase = _phase(now, trading_day, rule)
    unknown = SessionAssessment(rule.rule_set_id, phase)
    if market_time is None or market_time.utcoffset() is None or market_time > now:
        return unknown
    quote = market_time.astimezone(SHANGHAI)
    quote_day = quote.date()
    if quote_day < rule.effective_from or calendar(exchange, quote_day) is not True:
        return unknown
    age = (now - quote).total_seconds()
    active_age = (
        "fresh"
        if age <= 60
        else "soft_stale"
        if age <= 300
        else "hard_stale"
        if security_active is True
        else "unknown"
    )
    active_phases = {"opening_auction", "closing_auction", "continuous_trading"}
    if phase in active_phases:
        values = [
            active_age if scope == "auction_and_continuous" else "unknown"
            for scope in (price_scope, volume_scope, amount_scope)
        ]
        return SessionAssessment(rule.rule_set_id, phase, *values)
    if phase in {"opening_intermission", "midday_break"}:
        end = time(9, 25) if phase == "opening_intermission" else time(11, 30)
        lag = (datetime.combine(day, end, SHANGHAI) - quote).total_seconds()
        values = [
            "fresh" if scope == "auction_and_continuous" and 0 <= lag <= 60 else "unknown"
            for scope in (price_scope, volume_scope, amount_scope)
        ]
        return SessionAssessment(rule.rule_set_id, phase, *values)

    # Find the most recent applicable trading day. An unknown calendar boundary
    # stops the search. A close from an older trading day cannot certify freshness.
    expected = day - timedelta(days=1) if phase == "pre_open" else day
    while expected >= quote_day and calendar(exchange, expected) is False:
        expected -= timedelta(days=1)
    if expected != quote_day or quote.time() < time(15):
        return unknown
    price = "fresh" if price_scope == "official_close" else "unknown"
    if phase == "post_close_fixed_price" and price_scope == "post_close_fixed_price":
        price = active_age if quote.time() >= time(15, 5) else "unknown"

    def quantity(scope: str) -> str:
        if phase == "post_close_fixed_price":
            if quote.time() >= time(15, 5) and scope in {
                "post_close_fixed_price",
                "consolidated_day",
            }:
                return active_age
        elif phase in {"closed", "pre_open"}:
            if rule.post_close:
                if quote.time() >= time(15, 30) and scope in {
                    "post_close_fixed_price",
                    "consolidated_day",
                }:
                    return "fresh"
            elif scope in {"auction_and_continuous", "consolidated_day"}:
                return "fresh"
        return "unknown"

    return SessionAssessment(
        rule.rule_set_id, phase, price, quantity(volume_scope), quantity(amount_scope)
    )
