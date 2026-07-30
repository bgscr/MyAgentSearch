"""Application service for the stock-card workflow."""

from typing import Any

from .contracts import build_issue_record
from .dependencies import StockResearchDependencies, default_dependencies
from .symbols import SymbolResolver


def _observation(
    *,
    value: Any,
    observation_status: str,
    freshness: str,
    unit: str | None = None,
    derivation_refs: list[str] | None = None,
    issue_refs: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "value": value,
        "unit": unit,
        "as_of": None,
        "evidence_refs": [],
        "derivation_refs": derivation_refs or [],
        "corroboration_status": "unverifiable",
        "freshness": freshness,
        "issue_refs": issue_refs or [],
        "observation_status": observation_status,
    }


def _derived_observation(value: str, derivation_id: str) -> dict[str, Any]:
    return _observation(
        value=value,
        observation_status="derived",
        freshness="not_applicable",
        derivation_refs=[derivation_id],
    )


def _unavailable_quote_observation(unit: str | None, issue_id: str) -> dict[str, Any]:
    return _observation(
        value=None,
        unit=unit,
        observation_status="unavailable",
        freshness="unknown",
        issue_refs=[issue_id],
    )


class StockResearchService:
    """Coordinate stock research without leaking domain logic into the CLI."""

    def __init__(
        self,
        dependencies: StockResearchDependencies | None = None,
        symbol_resolver: SymbolResolver | None = None,
    ) -> None:
        self._dependencies = dependencies or default_dependencies()
        self._symbol_resolver = symbol_resolver or SymbolResolver()

    def research(self, input_symbol: str) -> dict[str, Any]:
        symbol = self._symbol_resolver.resolve(input_symbol)
        quote_result = self._dependencies.quote_provider.get_quote(symbol)
        if quote_result.get("outcome") != "unsupported":
            raise NotImplementedError("ticket #2 only supports an unavailable quote outcome")
        derivation_id = self._dependencies.id_factory("derivation-symbol-resolution")
        derivation = {
            "derivation_id": derivation_id,
            "derivation_type": "symbol_resolution",
            "rule_id": "a_share_symbol_ranges_2026-07-29",
            "input_refs": [
                {
                    "path": "/input_symbol",
                    "expected_type": "string",
                    "role": "input",
                }
            ],
        }
        name_issue = build_issue_record(
            issue_id=self._dependencies.id_factory("issue-name-unavailable"),
            issue_code="quote_unavailable",
            severity="warning",
            message="Security name is unavailable because no quote provider data is usable.",
            path="/identity/data/name",
        )
        industry_issue = build_issue_record(
            issue_id=self._dependencies.id_factory("issue-industry-skipped"),
            issue_code="phase1_not_implemented",
            severity="info",
            message="Industry classification is not implemented in the Phase 1 quote slice.",
            path="/identity/data/industry",
        )
        quote_issue = build_issue_record(
            issue_id=self._dependencies.id_factory("issue-quote-unavailable"),
            issue_code="quote_provider_unavailable",
            severity="warning",
            message="No usable quote data is available from the configured provider.",
            path="/quote",
        )
        identity_issue_refs = [
            name_issue["issue_id"],
            industry_issue["issue_id"],
        ]
        identity_data = {
            "code": _derived_observation(symbol.code, derivation_id),
            "name": _observation(
                value=None,
                observation_status="unavailable",
                freshness="unknown",
                issue_refs=[name_issue["issue_id"]],
            ),
            "exchange": _derived_observation(symbol.exchange, derivation_id),
            "security_type": _derived_observation("a_share", derivation_id),
            "currency": _derived_observation("CNY", derivation_id),
            "industry": _observation(
                value=None,
                observation_status="skipped",
                freshness="not_applicable",
                issue_refs=[industry_issue["issue_id"]],
            ),
        }
        quote_issue_id = quote_issue["issue_id"]
        market_snapshot = {
            "current": _unavailable_quote_observation("CNY/share", quote_issue_id),
            "change": _unavailable_quote_observation("CNY/share", quote_issue_id),
            "percent": _unavailable_quote_observation("percentage_point", quote_issue_id),
            "previous_close": _unavailable_quote_observation("CNY/share", quote_issue_id),
            "open": _unavailable_quote_observation("CNY/share", quote_issue_id),
            "high": _unavailable_quote_observation("CNY/share", quote_issue_id),
            "low": _unavailable_quote_observation("CNY/share", quote_issue_id),
            "volume": _unavailable_quote_observation("share", quote_issue_id),
            "amount": _unavailable_quote_observation("CNY", quote_issue_id),
            "market_time": _unavailable_quote_observation(None, quote_issue_id),
        }
        valuation_snapshot = {
            "market_capital": _unavailable_quote_observation("CNY", quote_issue_id),
            "pe_ttm": _unavailable_quote_observation("ratio", quote_issue_id),
            "pb": _unavailable_quote_observation("ratio", quote_issue_id),
            "eps": _unavailable_quote_observation("CNY/share", quote_issue_id),
            "valuation_as_of": _unavailable_quote_observation(None, quote_issue_id),
            "valuation_basis": _unavailable_quote_observation(None, quote_issue_id),
        }
        skipped_issues: list[dict[str, Any]] = []
        skipped_sections: dict[str, dict[str, Any]] = {}
        for section_name in ("fundamentals", "discussions", "signal"):
            issue_id = self._dependencies.id_factory(f"issue-{section_name}")
            skipped_issues.append(
                build_issue_record(
                    issue_id=issue_id,
                    issue_code="phase1_not_implemented",
                    severity="info",
                    message=f"{section_name} is not implemented in the Phase 1 quote slice.",
                    path=f"/{section_name}",
                )
            )
            skipped_sections[section_name] = {
                "status": "skipped",
                "data": None,
                "issues": [issue_id],
            }
        return {
            "schema_version": "1.0.0",
            "generated_at": self._dependencies.wall_clock().isoformat(),
            "input_symbol": symbol.input_symbol,
            "normalized_symbol": symbol.normalized_symbol,
            "overall_status": "unavailable",
            "identity": {
                "status": "partial",
                "data": identity_data,
                "issues": identity_issue_refs,
            },
            "quote": {
                "status": "unavailable",
                "data": {
                    "market_snapshot": market_snapshot,
                    "valuation_snapshot": valuation_snapshot,
                },
                "issues": [quote_issue["issue_id"]],
            },
            **skipped_sections,
            "data_quality": {
                "status": "complete",
                "data": {
                    "sources": [],
                    "evidence": [],
                    "derivations": [derivation],
                    "issues": [
                        name_issue,
                        industry_issue,
                        quote_issue,
                        *skipped_issues,
                    ],
                    "provider_attempts": [],
                },
                "issues": [],
            },
        }
