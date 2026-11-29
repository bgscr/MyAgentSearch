"""Validate references and coherence that JSON Schema cannot express."""

import math
from datetime import datetime
from itertools import chain
from typing import Any

from .contracts import OutputValidationError
from .errors import StockResearchInputError
from .symbols import SymbolResolver


def _require(condition, code):
    if not condition:
        # Diagnostics use fixed rule identifiers. Payload values may be private.
        raise OutputValidationError(f"Canonical stock-card semantic validation failed ({code}).")


def _timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _pointer(card, pointer):
    node = card
    _require(pointer.startswith("/") and pointer != "/", "invalid_pointer")
    for part in pointer[1:].split("/"):
        # RFC 6901 only permits escapes ~0 and ~1.
        _require("~" not in part.replace("~0", "").replace("~1", ""), "invalid_pointer_escape")
        key = part.replace("~1", "/").replace("~0", "~")
        if isinstance(node, list):
            _require(
                key.isascii() and key.isdecimal() and str(int(key)) == key and int(key) < len(node),
                "invalid_array_reference",
            )
            node = node[int(key)]
        else:
            _require(isinstance(node, dict) and key in node, "unresolved_pointer")
            node = node[key]
    return node


def validate_semantics(card: dict[str, Any]) -> None:
    data = card["data_quality"]["data"]
    ids: set[str] = set()

    def register(key, id_key):
        records = {}
        for item in data[key]:
            identity = item[id_key]
            _require(identity not in ids, "duplicate_id")
            ids.add(identity)
            records[identity] = item
        return records

    sources = register("sources", "source_id")
    evidence = register("evidence", "evidence_id")
    issues = register("issues", "issue_id")
    derivations = register("derivations", "derivation_id")
    attempts = register("provider_attempts", "attempt_id")
    locations = {
        "tencent": ("https://qt.gtimg.cn", "/"),
        "xueqiu": ("https://stock.xueqiu.com", "/v5/stock/quote.json"),
    }
    for src in sources.values():
        canonical = (src["endpoint_origin"], src["endpoint_path"])
        _require(canonical == locations.get(src["provider"]), "source_location")
        _require(
            src["provider"] == src["source_family"] == src["independence_group"], "source_identity"
        )
    for ev in evidence.values():
        _require(ev["source_id"] in sources, "unknown_evidence_source")
        src = sources[ev["source_id"]]
        attempt = attempts.get(ev["attempt_id"])
        _require(
            attempt
            and attempt["provider_id"] == src["provider"]
            and attempt["outcome"] in ("complete", "partial")
            and ev["retrieved_at"] == attempt["finished_at"],
            "invalid_evidence_attempt",
        )
        _require(
            ev["canonical_url"] == src["endpoint_origin"] + src["endpoint_path"],
            "evidence_location",
        )
        _require(
            _timestamp(ev["retrieved_at"]) <= _timestamp(card["generated_at"]), "retrieval_time"
        )
        if "market_time" in ev["market_fields"]:
            _require(
                ev["market_fields"]["market_time"] == ev["market_time"], "market_time_disagrees"
            )
        for value in chain(
            ev["market_fields"].values(),
            ev["native_fields"].values(),
            ev["valuation_candidates"].values(),
            ev["valuation_fields"].values(),
        ):
            if isinstance(value, float):
                _require(math.isfinite(value), "invalid_numeric_observation")

    for issue in issues.values():
        if issue["path"] is not None:
            _pointer(card, issue["path"])
        _require(
            issue["source_id"] is None or issue["source_id"] in sources, "unknown_issue_source"
        )
        _require(
            issue["attempt_id"] is None or issue["attempt_id"] in attempts, "unknown_issue_attempt"
        )
        _require(all(ref in evidence for ref in issue["evidence_refs"]), "unknown_issue_evidence")
    for attempt in attempts.values():
        _require(all(ref in issues for ref in attempt["issue_refs"]), "unknown_attempt_issue")
        _require(
            _timestamp(attempt["started_at"])
            <= _timestamp(attempt["finished_at"])
            <= _timestamp(card["generated_at"]),
            "attempt_time",
        )
    for derivation in derivations.values():
        # The only approved derivation is the resolver. Root, cyclic and self
        # references are impossible when all its inputs must be the user's symbol.
        for ref in derivation["input_refs"]:
            _require(
                ref["path"] == "/input_symbol"
                and ref["expected_type"] == "string"
                and ref["role"] == "input"
                and isinstance(_pointer(card, ref["path"]), str),
                "invalid_symbol_derivation",
            )
    for section in ("identity", "quote", "fundamentals", "discussions", "signal", "data_quality"):
        _require(all(ref in issues for ref in card[section]["issues"]), "unknown_section_issue")
    selected = [ev for ev in evidence.values() if ev["selection_status"] == "selected"]
    last_assessment = (selected or data["evidence"] or [{}])[-1]
    _require(data.get("rule_set_id") == last_assessment.get("rule_set_id"), "rule_set_mismatch")
    usable = card["quote"]["status"] in ("complete", "partial")
    _require(len(selected) == int(usable), "selected_evidence_count")
    _require(card["overall_status"] == ("degraded" if usable else "unavailable"), "overall_status")
    _require(
        card["identity"]["status"] == "partial" and card["data_quality"]["status"] == "complete",
        "section_status",
    )
    quote = card["quote"]["data"]
    market = quote["market_snapshot"]
    from .service import CORE, _complete_quote

    _require(
        all(market[k]["observation_status"] == "observed" for k in CORE) == usable,
        "usable_market_core",
    )
    if selected:
        ev = selected[0]
        _require(
            ev["price_freshness"] != "hard_stale"
            and ev["market_time"] is not None
            and _timestamp(ev["market_time"]) <= _timestamp(ev["retrieved_at"]),
            "ineligible_evidence",
        )
        observed_market = {
            k: obs["value"] for k, obs in market.items() if obs["observation_status"] == "observed"
        }
        _require(observed_market == ev["market_fields"], "incoherent_market_group")
        for field, obs in market.items():
            if field in observed_market:
                group = field if field in ("volume", "amount") else "price"
                _require(
                    obs["freshness"] == ev[group + "_freshness"]
                    and obs["as_of"] == ev["market_time"],
                    "incoherent_market_freshness",
                )
        _require(
            (card["quote"]["status"] == "complete") == _complete_quote(ev), "quote_completeness"
        )
        verified = ev["valuation_fields"]
        if not {"valuation_as_of", "valuation_basis"}.issubset(verified):
            verified = {}
        observed_valuation = {
            k: obs["value"]
            for k, obs in quote["valuation_snapshot"].items()
            if obs["observation_status"] == "observed"
        }
        _require(observed_valuation == verified, "incoherent_valuation_group")
        if verified:
            _require(
                _timestamp(verified["valuation_as_of"]) <= _timestamp(ev["retrieved_at"]),
                "valuation_time",
            )
            for field in observed_valuation:
                _require(
                    quote["valuation_snapshot"][field]["as_of"] == verified["valuation_as_of"],
                    "valuation_as_of",
                )
        _require(card["identity"]["data"]["name"]["value"] == ev["name"], "incoherent_name")
    identity = card["identity"]["data"]
    try:
        symbol = SymbolResolver().resolve(card["input_symbol"])
    except StockResearchInputError:
        raise OutputValidationError("Invalid canonical symbol.") from None
    _require(
        symbol.code == identity["code"]["value"]
        and symbol.exchange == identity["exchange"]["value"]
        and symbol.normalized_symbol == card["normalized_symbol"],
        "identity_mismatch",
    )
    for obs in chain(identity.values(), market.values(), quote["valuation_snapshot"].values()):
        _require(all(ref in issues for ref in obs["issue_refs"]), "unknown_observation_issue")
        _require(all(ref in derivations for ref in obs["derivation_refs"]), "unknown_derivation")
        if obs["observation_status"] == "observed":
            _require(
                selected and obs["evidence_refs"] == [selected[0]["evidence_id"]],
                "invalid_observation_evidence",
            )
