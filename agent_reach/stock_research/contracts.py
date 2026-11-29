"""Canonical output construction and structural validation."""

import json
from functools import lru_cache
from importlib.resources import files
from typing import Any, Callable, Mapping

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import best_match


class OutputValidationError(Exception):
    """Raised when a stock-card command result violates its output schema."""


def build_issue_record(
    *,
    issue_id: str,
    issue_code: str,
    severity: str,
    message: str,
    path: str | None,
) -> dict[str, Any]:
    """Build the IssueRecord subset used by ticket #2."""
    return {
        "issue_id": issue_id,
        "issue_code": issue_code,
        "severity": severity,
        "message": message,
        "path": path,
        "source_id": None,
        "attempt_id": None,
        "evidence_refs": [],
    }


def build_error_envelope(
    *,
    error_type: str,
    title: str,
    detail: str,
    error_code: str,
    exit_code: int,
    id_factory: Callable[[str], str],
) -> dict[str, Any]:
    """Build the canonical CLI ErrorEnvelope."""
    return {
        "error_schema_version": "1.0.0",
        "type": error_type,
        "title": title,
        "detail": detail,
        "error_code": error_code,
        "exit_code": exit_code,
        "issues": [
            build_issue_record(
                issue_id=id_factory("issue-error-envelope"),
                issue_code=error_code,
                severity="error",
                message=detail,
                path=None,
            )
        ],
        "trace_id": id_factory("trace"),
    }


@lru_cache(maxsize=1)
def _output_validator() -> Draft202012Validator:
    schema_path = files(__package__).joinpath("schema").joinpath("stock-card-output.schema.json")
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate_output(payload: Mapping[str, Any]) -> None:
    """Validate one canonical command result before it reaches stdout."""
    error = best_match(_output_validator().iter_errors(payload))
    if error is None:
        if "schema_version" in payload:
            from .validation import validate_semantics

            validate_semantics(dict(payload))
        return

    def json_pointer(parts: Any) -> str:
        escaped = [str(part).replace("~", "~0").replace("/", "~1") for part in parts]
        return "/" + "/".join(escaped)

    raise OutputValidationError(
        "Canonical output failed Draft 2020-12 validation; "
        f"validator={error.validator}; "
        f"schema_path={json_pointer(error.absolute_schema_path)}; "
        f"instance_path={json_pointer(error.absolute_path)}"
    )
