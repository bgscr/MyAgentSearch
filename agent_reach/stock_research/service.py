"""Generate a canonical stock card from coherent, auditable quote snapshots."""

from datetime import datetime
from decimal import Decimal
from typing import Any

from .contracts import build_issue_record
from .dependencies import QuoteProvider, StockResearchDependencies, default_dependencies
from .quotes import collect_quotes
from .symbols import SymbolResolver

MARKET_UNITS = {
    "current": "CNY/share",
    "change": "CNY/share",
    "percent": "percentage_point",
    "previous_close": "CNY/share",
    "open": "CNY/share",
    "high": "CNY/share",
    "low": "CNY/share",
    "volume": "share",
    "amount": "CNY",
    "market_time": None,
}
VALUATION_UNITS = {
    "market_capital": "CNY",
    "pe_ttm": "ratio",
    "pb": "ratio",
    "eps": "CNY/share",
    "valuation_as_of": None,
    "valuation_basis": None,
}
CORE = {"current", "previous_close", "market_time"}
# Values from the same response family, currency and scope are comparable only
# at the same timestamp. Half a displayed cent/percentage point unit accounts
# for rounding. Normalized share counts are integral and compare exactly.
_HALF_DISPLAY_UNIT = {
    field: Decimal("0") if field == "volume" else Decimal("0.005")
    for field in MARKET_UNITS
    if field != "market_time"
}


def _observation(
    value=None,
    unit=None,
    *,
    status,
    freshness,
    as_of=None,
    evidence=None,
    derivation=None,
    issues=(),
):
    return {
        "value": value,
        "unit": unit,
        "as_of": as_of,
        "evidence_refs": [evidence] if evidence else [],
        "derivation_refs": [derivation] if derivation else [],
        "corroboration_status": "single_source" if evidence else "unverifiable",
        "freshness": freshness,
        "issue_refs": list(issues),
        "observation_status": status,
    }


def _assess_candidate(symbol, candidate, deps):
    from .sessions import analyze_time

    ev = candidate["evidence"]
    fields = candidate["market_fields"]
    market_time = datetime.fromisoformat(ev["market_time"]) if ev["market_time"] else None
    retrieved_at = datetime.fromisoformat(ev["retrieved_at"])
    timing = analyze_time(
        symbol.exchange,
        market_time,
        retrieved_at,
        ev["price_scope"],
        ev["volume_scope"],
        ev["amount_scope"],
        calendar=deps.trading_calendar,
        rules=deps.trading_rule_set,
        security_active=ev.get("security_active"),
    )
    ev.update(
        evidence_type="quote_snapshot",
        rule_set_id=timing.rule_set_id,
        session_phase=timing.session_phase,
        price_freshness=timing.price_freshness,
        volume_freshness=timing.volume_freshness,
        amount_freshness=timing.amount_freshness,
        market_fields=fields,
        native_fields=candidate["native_fields"],
        valuation_candidates=candidate["valuation_candidates"],
        valuation_fields=candidate["valuation_fields"],
        name=candidate["name"],
        selection_status="rejected",
        selection_reason="missing_usable_core",
    )
    if not CORE.issubset(fields) or market_time is None:
        return False
    if market_time > retrieved_at:
        ev["selection_reason"] = "future_market_time"
        return False
    if ev["price_freshness"] == "hard_stale":
        ev["selection_reason"] = "hard_stale"
        return False
    return True


def _comparable_conflict(first, second):
    """Compare equal-time, same-source normalized fields at their reported precision."""
    if first["source_id"] != second["source_id"] or (
        datetime.fromisoformat(first["market_time"])
        != datetime.fromisoformat(second["market_time"])
    ):
        return False
    for field in (
        _HALF_DISPLAY_UNIT.keys() & first["market_fields"].keys() & second["market_fields"].keys()
    ):
        scope = f"{field}_scope" if field in ("volume", "amount") else "price_scope"
        if first[scope] != "unknown" and first[scope] == second[scope]:
            a = Decimal(str(first["market_fields"][field]))
            b = Decimal(str(second["market_fields"][field]))
            if abs(a - b) > _HALF_DISPLAY_UNIT[field]:
                return True
    return False


def _complete_quote(ev):
    return (
        set(ev["market_fields"]) == MARKET_UNITS.keys()
        and set(ev["valuation_fields"]) == VALUATION_UNITS.keys()
        and all(ev[f"{group}_freshness"] == "fresh" for group in ("price", "volume", "amount"))
    )


def _select(symbol, candidates, deps):
    eligible = [c["evidence"] for c in candidates if _assess_candidate(symbol, c, deps)]
    for index, first in enumerate(eligible):
        for second in eligible[index + 1 :]:
            if _comparable_conflict(first, second):
                for ev in (first, second):
                    ev.update(selection_status="conflicting", selection_reason="snapshot_conflict")
    choices = [ev for ev in eligible if ev["selection_status"] != "conflicting"]
    if not choices:
        return None
    # Prefer a complete set of fields, then the latest comparable timestamp.
    chosen = max(
        choices,
        key=lambda ev: (
            _complete_quote(ev),
            len(ev["market_fields"]),
            datetime.fromisoformat(ev["market_time"]),
        ),
    )
    for ev in choices:
        if ev is chosen:
            ev.update(
                selection_status="selected", selection_reason="usable_coherent_market_snapshot"
            )
        else:
            ev.update(
                selection_status="superseded", selection_reason="more_complete_or_later_snapshot"
            )
    return chosen


class StockResearchService:
    """Coordinate the resolver, read-only attempts and output construction."""

    def __init__(
        self,
        dependencies: StockResearchDependencies | None = None,
        symbol_resolver: SymbolResolver | None = None,
    ) -> None:
        self._dependencies = dependencies or default_dependencies()
        self._symbol_resolver = symbol_resolver or SymbolResolver()

    def research(self, input_symbol: str) -> dict[str, Any]:
        deps = self._dependencies
        symbol = self._symbol_resolver.resolve(input_symbol)
        attempts: list[dict] = []
        candidates: list[dict] = []
        provider = deps.quote_provider
        if isinstance(provider, QuoteProvider):
            if provider.get_quote(symbol)["outcome"] != "unsupported":
                raise ValueError("Unrecognized legacy quote provider outcome")
        else:
            attempts, candidates = collect_quotes(
                symbol,
                provider if isinstance(provider, tuple) else (provider,),
                wall_clock=deps.wall_clock,
                monotonic_clock=deps.monotonic_clock,
                sleep=deps.sleep,
                backoff=deps.backoff,
                id_factory=deps.id_factory,
                hash_factory=deps.hash_factory,
                budget_seconds=deps.budget_seconds,
            )

        selected = _select(symbol, candidates, deps)
        issues: list[dict[str, Any]] = []

        def issue(
            code, message, path, *, source=None, attempt=None, evidence=None, severity="warning"
        ):
            issue_id = deps.id_factory(f"issue-{len(issues) + 1}-{code}")
            record = build_issue_record(
                issue_id=issue_id, issue_code=code, severity=severity, message=message, path=path
            )
            record.update(
                source_id=source, attempt_id=attempt, evidence_refs=[evidence] if evidence else []
            )
            issues.append(record)
            return issue_id

        quote_issues: list[str] = []
        for attempt in attempts:
            if attempt["outcome"] not in ("complete", "partial"):
                ref = issue(
                    attempt["outcome"],
                    "The quote provider returned no usable snapshot.",
                    "/quote",
                    attempt=attempt["attempt_id"],
                )
                attempt["issue_refs"] = [ref]
                quote_issues.append(ref)
        sources = {}
        for candidate in candidates:
            ev = candidate["evidence"]
            src = candidate["source"]
            sources[src["source_id"]] = src
            codes = list(candidate["issue_codes"])
            if ev["rule_set_id"] is None:
                codes.append("unknown_trading_rules")
            if ev["selection_status"] in ("rejected", "conflicting"):
                codes.append(ev["selection_reason"])
            for code in dict.fromkeys(codes):
                quote_issues.append(
                    issue(
                        code,
                        code.replace("_", " ").capitalize() + ".",
                        "/quote",
                        source=src["source_id"],
                        evidence=ev["evidence_id"],
                    )
                )

        derivation_id = deps.id_factory("derivation-symbol-resolution")
        derivation = {
            "derivation_id": derivation_id,
            "derivation_type": "symbol_resolution",
            "rule_id": "a_share_symbol_ranges_2026-07-29",
            "input_refs": [{"path": "/input_symbol", "expected_type": "string", "role": "input"}],
        }
        identity = {
            field: _observation(
                value, status="derived", freshness="not_applicable", derivation=derivation_id
            )
            for field, value in (
                ("code", symbol.code),
                ("exchange", symbol.exchange),
                ("security_type", "a_share"),
                ("currency", "CNY"),
            )
        }
        identity_issues = []
        if selected and selected["name"]:
            identity["name"] = _observation(
                selected["name"],
                status="observed",
                freshness="not_applicable",
                evidence=selected["evidence_id"],
                as_of=selected["market_time"],
            )
        else:
            ref = issue(
                "quote_unavailable",
                "No security name is available from a selected snapshot.",
                "/identity/data/name",
            )
            identity_issues.append(ref)
            identity["name"] = _observation(status="unavailable", freshness="unknown", issues=[ref])
        ref = issue(
            "phase1_not_implemented",
            "Industry classification is outside the quote slice.",
            "/identity/data/industry",
            severity="info",
        )
        identity_issues.append(ref)
        identity["industry"] = _observation(
            status="skipped", freshness="not_applicable", issues=[ref]
        )

        market = {}
        if not selected:
            ref = issue(
                "quote_provider_unavailable",
                "No coherent quote contains the required core fields.",
                "/quote",
            )
            quote_issues.append(ref)
            market = {
                field: _observation(
                    unit=unit, status="unavailable", freshness="unknown", issues=[ref]
                )
                for field, unit in MARKET_UNITS.items()
            }
        else:
            for field, unit in MARKET_UNITS.items():
                value = selected["market_fields"].get(field)
                path = f"/quote/data/market_snapshot/{field}"
                if value is None:
                    ref = issue(
                        "missing_quote_field",
                        "The selected snapshot omits this field.",
                        path,
                        evidence=selected["evidence_id"],
                    )
                    quote_issues.append(ref)
                    market[field] = _observation(
                        unit=unit, status="unavailable", freshness="unknown", issues=[ref]
                    )
                    continue
                freshness = selected[
                    f"{field if field in ('volume', 'amount') else 'price'}_freshness"
                ]
                refs = []
                if freshness != "fresh":
                    ref = issue(
                        "freshness_" + freshness,
                        "Freshness of this observation is " + freshness.replace("_", " ") + ".",
                        path,
                        evidence=selected["evidence_id"],
                    )
                    quote_issues.append(ref)
                    refs.append(ref)
                market[field] = _observation(
                    value,
                    unit,
                    status="observed",
                    freshness=freshness,
                    evidence=selected["evidence_id"],
                    as_of=selected["market_time"],
                    issues=refs,
                )
        verified = selected["valuation_fields"] if selected else {}
        if not {"valuation_as_of", "valuation_basis"}.issubset(verified):
            verified = {}
        valuation = {}
        valuation_ref = None
        for field, unit in VALUATION_UNITS.items():
            if field in verified:
                valuation[field] = _observation(
                    verified[field],
                    unit,
                    status="observed",
                    freshness="not_applicable",
                    evidence=selected["evidence_id"],
                    as_of=verified["valuation_as_of"],
                )
            else:
                if valuation_ref is None:
                    valuation_ref = issue(
                        "valuation_unavailable",
                        "The snapshot lacks a verified valuation field, basis or as-of.",
                        "/quote/data/valuation_snapshot",
                    )
                    quote_issues.append(valuation_ref)
                valuation[field] = _observation(
                    unit=unit, status="unavailable", freshness="unknown", issues=[valuation_ref]
                )
        quote_status = "unavailable"
        if selected:
            quote_status = "complete" if _complete_quote(selected) else "partial"
        latest_assessment = selected or (candidates[-1]["evidence"] if candidates else {})
        skipped = {}
        for section in ("fundamentals", "discussions", "signal"):
            ref = issue(
                "phase1_not_implemented",
                f"{section} is outside the quote slice.",
                f"/{section}",
                severity="info",
            )
            skipped[section] = {"status": "skipped", "data": None, "issues": [ref]}
        return {
            "schema_version": "1.0.0",
            "generated_at": deps.wall_clock().isoformat(),
            "input_symbol": symbol.input_symbol,
            "normalized_symbol": symbol.normalized_symbol,
            "overall_status": "degraded" if selected else "unavailable",
            "identity": {"status": "partial", "data": identity, "issues": identity_issues},
            "quote": {
                "status": quote_status,
                "data": {"market_snapshot": market, "valuation_snapshot": valuation},
                "issues": quote_issues,
            },
            **skipped,
            "data_quality": {
                "status": "complete",
                "issues": [],
                "data": {
                    "rule_set_id": latest_assessment.get("rule_set_id"),
                    "sources": list(sources.values()),
                    "evidence": [c["evidence"] for c in candidates],
                    "derivations": [derivation],
                    "issues": issues,
                    "provider_attempts": attempts,
                },
            },
        }
