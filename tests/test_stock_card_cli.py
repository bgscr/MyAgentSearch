# -*- coding: utf-8 -*-
"""Behavior tests for the stock-card CLI contract slice."""

import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from agent_reach.cli import main

_ROOT = Path(__file__).parents[1]
_SCHEMA_PATH = _ROOT / "agent_reach" / "stock_research" / "schema" / "stock-card-output.schema.json"
_FIXTURE_PATH = _ROOT / "tests" / "fixtures" / "stock_card_unavailable.json"


class _UnsupportedQuoteProvider:
    def get_quote(self, _symbol):
        return {"outcome": "unsupported"}


def _fixed_dependencies():
    return SimpleNamespace(
        quote_provider=_UnsupportedQuoteProvider(),
        wall_clock=lambda: datetime(2026, 7, 29, 12, 0, tzinfo=timezone.utc),
        monotonic_clock=lambda: 123.0,
        trading_calendar=object(),
        trading_rule_set=object(),
        sleep=lambda _seconds: pytest.fail("sleep is inert in ticket #2"),
        backoff=lambda _attempt: pytest.fail("backoff is inert in ticket #2"),
        id_factory=lambda kind: f"{kind}-fixed",
        hash_factory=lambda _payload: "hash-fixed",
    )


def _ticket_validator():
    schema = json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def _fixed_stock_card():
    return json.loads(_FIXTURE_PATH.read_text(encoding="utf-8"))


def test_hatchling_build_has_no_setuptools_package_data_configuration():
    pyproject = (_ROOT / "pyproject.toml").read_text(encoding="utf-8")

    assert "[tool.setuptools.package-data]" not in pyproject


def test_invalid_symbol_returns_error_envelope(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "not-a-symbol"]):
        with pytest.raises(SystemExit) as exc_info:
            main()

    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert exc_info.value.code == 2
    assert payload["error_code"] == "invalid_symbol_format"
    assert payload["exit_code"] == 2
    assert set(payload) == {
        "error_schema_version",
        "type",
        "title",
        "detail",
        "error_code",
        "exit_code",
        "issues",
        "trace_id",
    }
    assert captured.err == ""


def test_unprefixed_symbol_normalizes_to_sse_alias(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "600519"]):
        with pytest.raises(SystemExit):
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert payload["input_symbol"] == "600519"
    assert payload["normalized_symbol"] == "SH600519"


def test_unsupported_quote_provider_returns_unavailable_stock_card(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "600519"]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert exc_info.value.code == 3
    assert payload["schema_version"] == "1.0.0"
    assert payload["generated_at"] == "2026-07-29T12:00:00+00:00"
    assert payload["quote"]["status"] == "unavailable"
    assert payload["overall_status"] == "unavailable"


@pytest.mark.parametrize(
    ("input_symbol", "normalized_symbol"),
    [
        ("sh600519", "SH600519"),
        ("SZ000001", "SZ000001"),
        ("bj920000", "BJ920000"),
    ],
)
def test_exchange_prefixes_are_case_insensitive(capsys, input_symbol, normalized_symbol):
    with patch("sys.argv", ["agent-reach", "stock-card", input_symbol]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert exc_info.value.code == 3
    assert payload["input_symbol"] == input_symbol
    assert payload["normalized_symbol"] == normalized_symbol


def test_prefix_conflict_returns_input_error(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "SZ600519"]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert exc_info.value.code == 2
    assert payload["error_code"] == "symbol_exchange_mismatch"


@pytest.mark.parametrize("legacy_symbol", ["832000", "430017", "872931"])
def test_legacy_bse_symbol_returns_specific_error(capsys, legacy_symbol):
    with patch("sys.argv", ["agent-reach", "stock-card", legacy_symbol]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert exc_info.value.code == 2
    assert payload["error_code"] == "legacy_bse_symbol"
    assert "920" in payload["detail"]


def test_prefixed_legacy_bse_symbol_keeps_specific_error(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "SH832000"]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert exc_info.value.code == 2
    assert payload["error_code"] == "legacy_bse_symbol"


def test_stock_card_always_contains_fixed_sections(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "600519"]):
        with pytest.raises(SystemExit):
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)
    section_names = {
        "identity",
        "quote",
        "fundamentals",
        "discussions",
        "signal",
        "data_quality",
    }

    assert section_names <= payload.keys()
    for section_name in section_names:
        assert set(payload[section_name]) == {"status", "data", "issues"}
    for section_name in {"fundamentals", "discussions", "signal"}:
        assert payload[section_name]["status"] == "skipped"
        assert payload[section_name]["data"] is None
        assert payload[section_name]["issues"]


def test_explicit_json_format_emits_exactly_one_document(capsys):
    with patch(
        "sys.argv",
        ["agent-reach", "stock-card", "600519", "--format", "json"],
    ):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    captured = capsys.readouterr()
    _, document_end = json.JSONDecoder().raw_decode(captured.out)

    assert exc_info.value.code == 3
    assert captured.out[document_end:].strip() == ""
    assert captured.err == ""


def test_unavailable_card_has_traceable_resolver_identity(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "600519"]):
        with pytest.raises(SystemExit):
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)
    identity = payload["identity"]
    observations = identity["data"]

    assert identity["status"] == "partial"
    assert set(observations) == {
        "code",
        "name",
        "exchange",
        "security_type",
        "currency",
        "industry",
    }
    assert observations["code"]["value"] == "600519"
    assert observations["exchange"]["value"] == "SSE"
    assert observations["security_type"]["value"] == "a_share"
    assert observations["currency"]["value"] == "CNY"
    for field in ("code", "exchange", "security_type", "currency"):
        assert observations[field]["observation_status"] == "derived"
        assert observations[field]["derivation_refs"]
    assert observations["name"]["observation_status"] == "unavailable"
    assert observations["name"]["issue_refs"]
    assert observations["industry"]["observation_status"] == "skipped"
    assert observations["industry"]["issue_refs"]
    assert payload["data_quality"]["data"]["derivations"]


def test_unavailable_quote_keeps_stable_observation_shape(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "600519"]):
        with pytest.raises(SystemExit):
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)
    quote = payload["quote"]
    market_snapshot = quote["data"]["market_snapshot"]
    valuation_snapshot = quote["data"]["valuation_snapshot"]

    assert set(market_snapshot) == {
        "current",
        "change",
        "percent",
        "previous_close",
        "open",
        "high",
        "low",
        "volume",
        "amount",
        "market_time",
    }
    assert set(valuation_snapshot) == {
        "market_capital",
        "pe_ttm",
        "pb",
        "eps",
        "valuation_as_of",
        "valuation_basis",
    }
    for observation in [*market_snapshot.values(), *valuation_snapshot.values()]:
        assert observation["value"] is None
        assert observation["observation_status"] == "unavailable"
        assert observation["issue_refs"]
    assert quote["issues"]


@pytest.mark.parametrize(
    ("input_symbol", "normalized_symbol"),
    [
        ("600000", "SH600000"),
        ("601999", "SH601999"),
        ("603000", "SH603000"),
        ("605999", "SH605999"),
        ("688999", "SH688999"),
        ("000000", "SZ000000"),
        ("001200", "SZ001200"),
        ("001999", "SZ001999"),
        ("002000", "SZ002000"),
        ("004999", "SZ004999"),
        ("300000", "SZ300000"),
        ("309799", "SZ309799"),
        ("920999", "BJ920999"),
    ],
)
def test_frozen_a_share_candidate_ranges_are_accepted(capsys, input_symbol, normalized_symbol):
    with patch("sys.argv", ["agent-reach", "stock-card", input_symbol]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert exc_info.value.code == 3
    assert payload["normalized_symbol"] == normalized_symbol


def test_non_json_format_returns_redacted_argument_error(capsys):
    with patch(
        "sys.argv",
        ["agent-reach", "stock-card", "600519", "--format", "markdown"],
    ):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert exc_info.value.code == 2
    assert payload["error_code"] == "invalid_cli_arguments"
    assert payload["detail"] == "Invalid stock-card arguments"
    assert captured.err == ""


@pytest.mark.parametrize("invalid_args", [[], ["--unknown-option"]])
def test_stock_card_argument_errors_return_error_envelope(capsys, invalid_args):
    with patch("sys.argv", ["agent-reach", "stock-card", *invalid_args]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert exc_info.value.code == 2
    assert payload["error_code"] == "invalid_cli_arguments"
    assert captured.err == ""


def test_unknown_stock_card_arguments_do_not_echo_sensitive_values(capsys, caplog):
    secrets = ("SENTINEL_COOKIE_TOKEN", "SENTINEL_SECRET")
    argv = [
        "agent-reach",
        "stock-card",
        "600519",
        "--cookie",
        secrets[0],
        "--unknown",
        secrets[1],
    ]

    with patch("sys.argv", argv):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    exposed_text = (
        captured.out,
        captured.err,
        payload["detail"],
        json.dumps(payload["issues"]),
        caplog.text,
    )

    assert exc_info.value.code == 2
    assert payload["error_code"] == "invalid_cli_arguments"
    assert payload["detail"] == "Invalid stock-card arguments"
    for secret in secrets:
        assert all(secret not in text for text in exposed_text)


@pytest.mark.parametrize(
    "invalid_args",
    [
        [],
        ["--format"],
        ["--format", "yaml", "600519"],
        ["600519", "--unknown"],
        ["600519", "extra"],
    ],
)
def test_all_stock_card_parse_errors_share_one_json_contract(capsys, invalid_args):
    with patch("sys.argv", ["agent-reach", "stock-card", *invalid_args]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    captured = capsys.readouterr()
    payload, document_end = json.JSONDecoder().raw_decode(captured.out)

    assert exc_info.value.code == 2
    assert payload["error_code"] == "invalid_cli_arguments"
    assert payload["detail"] == "Invalid stock-card arguments"
    assert captured.out[document_end:].strip() == ""
    assert captured.err == ""


def test_stock_card_help_keeps_normal_argparse_behavior(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "--help"]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    captured = capsys.readouterr()

    assert exc_info.value.code == 0
    assert "usage: agent-reach stock-card" in captured.out
    assert captured.err == ""


def test_ticket_outputs_pass_draft_2020_12_schema(capsys):
    validator = _ticket_validator()

    with patch("sys.argv", ["agent-reach", "stock-card", "600519"]):
        with pytest.raises(SystemExit):
            main(stock_research_dependencies=_fixed_dependencies())
    stock_card = json.loads(capsys.readouterr().out)

    with patch("sys.argv", ["agent-reach", "stock-card", "invalid"]):
        with pytest.raises(SystemExit):
            main(stock_research_dependencies=_fixed_dependencies())
    error_envelope = json.loads(capsys.readouterr().out)

    validator.validate(stock_card)
    validator.validate(error_envelope)


def test_schema_rejects_invalid_input_symbol_from_fixed_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["input_symbol"] = "AAPL"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_numeric_identity_code_from_fixed_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["identity"]["data"]["code"]["value"] = 600519

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_non_a_share_exchange_from_fixed_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["identity"]["data"]["exchange"]["value"] = "NYSE"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_non_a_share_security_type_from_fixed_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["identity"]["data"]["security_type"]["value"] = "fund"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_non_cny_currency_from_fixed_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["identity"]["data"]["currency"]["value"] = "USD"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_derived_identity_without_derivation_refs():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["identity"]["data"]["code"]["derivation_refs"] = []

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_available_name_in_phase1_unavailable_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["identity"]["data"]["name"]["value"] = "Sentinel Corp"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_non_skipped_industry_in_phase1_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["identity"]["data"]["industry"]["observation_status"] = "unavailable"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_wrong_quote_unit_from_fixed_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["quote"]["data"]["market_snapshot"]["current"]["unit"] = "USD"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_complete_overall_status_for_unavailable_quote():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["overall_status"] = "complete"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_quote_section_disguised_as_complete():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["quote"]["status"] = "complete"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_undeclared_property_from_fixed_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["unexpected"] = True

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


def test_schema_rejects_non_rfc3339_generated_at_from_fixed_fixture():
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    validator.validate(valid_card)

    invalid_card = deepcopy(valid_card)
    invalid_card["generated_at"] = "not-rfc3339"

    with pytest.raises(ValidationError):
        validator.validate(invalid_card)


@pytest.mark.parametrize(
    "generated_at",
    [
        "2026-07-29T12:00:00+00:00",
        "2026-07-29T20:00:00+08:00",
    ],
)
def test_schema_accepts_supported_rfc3339_offsets(generated_at):
    validator = _ticket_validator()
    valid_card = _fixed_stock_card()
    valid_card["generated_at"] = generated_at

    validator.validate(valid_card)


def test_error_envelope_uses_injected_id_source(capsys):
    with patch("sys.argv", ["agent-reach", "stock-card", "invalid"]):
        with pytest.raises(SystemExit):
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert payload["trace_id"] == "trace-fixed"
    assert payload["issues"][0]["issue_id"] == "issue-error-envelope-fixed"
    assert payload["issues"][0]["path"] is None


@pytest.mark.parametrize(
    "cdr_symbol",
    ["689000", "689999", "001001", "001199", "309800", "309999"],
)
def test_known_cdr_ranges_are_rejected_explicitly(capsys, cdr_symbol):
    with patch("sys.argv", ["agent-reach", "stock-card", cdr_symbol]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert exc_info.value.code == 2
    assert payload["error_code"] == "non_a_share_symbol"
    assert "depositary receipt" in payload["detail"]


@pytest.mark.parametrize("non_a_symbol", ["200000", "510300", "900000"])
def test_other_non_a_share_ranges_are_rejected(capsys, non_a_symbol):
    with patch("sys.argv", ["agent-reach", "stock-card", non_a_symbol]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=_fixed_dependencies())

    payload = json.loads(capsys.readouterr().out)

    assert exc_info.value.code == 2
    assert payload["error_code"] == "non_a_share_symbol"
    assert "not a supported A-share stock candidate" in payload["detail"]


def test_invalid_canonical_output_returns_validation_error(capsys):
    dependencies = _fixed_dependencies()
    dependencies.wall_clock = lambda: SimpleNamespace(isoformat=lambda: None)

    with patch("sys.argv", ["agent-reach", "stock-card", "600519"]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=dependencies)

    payload = json.loads(capsys.readouterr().out)

    assert exc_info.value.code == 4
    assert payload["type"] == "stock_card_validation_error"
    assert payload["error_code"] == "canonical_output_validation_failed"


def test_validation_error_does_not_echo_invalid_instance(capsys, caplog):
    secret = "SENTINEL_VALIDATION_SECRET"
    dependencies = _fixed_dependencies()
    dependencies.wall_clock = lambda: SimpleNamespace(isoformat=lambda: {"secret": secret})

    with patch("sys.argv", ["agent-reach", "stock-card", "600519"]):
        with pytest.raises(SystemExit) as exc_info:
            main(stock_research_dependencies=dependencies)

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    exposed_text = (
        captured.out,
        captured.err,
        payload["detail"],
        json.dumps(payload["issues"]),
        caplog.text,
    )

    assert exc_info.value.code == 4
    assert payload["error_code"] == "canonical_output_validation_failed"
    assert all(secret not in text for text in exposed_text)
    assert "validator=" in payload["detail"]
    assert "schema_path=" in payload["detail"]
    assert "instance_path=" in payload["detail"]
