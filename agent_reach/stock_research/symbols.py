"""A-share symbol syntax parsing."""

import re
from dataclasses import dataclass

from .errors import StockResearchInputError

_SYMBOL_PATTERN = re.compile(r"(?:(SH|SZ|BJ))?([0-9]{6})", re.IGNORECASE | re.ASCII)
_LEGACY_BSE_SYMBOLS = frozenset({"430017", "832000", "872931"})
_EXCHANGE_PREFIX = {"SSE": "SH", "SZSE": "SZ", "BSE": "BJ"}


def _candidate_exchange(code: str) -> str | None:
    numeric_code = int(code)
    if code[:3] in {"600", "601", "603", "605", "688"}:
        return "SSE"
    if (
        code.startswith("000")
        or 1200 <= numeric_code <= 1999
        or 2000 <= numeric_code <= 4999
        or 300000 <= numeric_code <= 309799
    ):
        return "SZSE"
    if 920000 <= numeric_code <= 920999:
        return "BSE"
    return None


def _is_depositary_receipt_range(code: str) -> bool:
    numeric_code = int(code)
    return (
        code.startswith("689") or 1001 <= numeric_code <= 1199 or 309800 <= numeric_code <= 309999
    )


@dataclass(frozen=True)
class ResolvedSymbol:
    input_symbol: str
    code: str
    exchange: str
    normalized_symbol: str


class SymbolResolver:
    """Resolve only the frozen public symbol syntax."""

    def resolve(self, input_symbol: str) -> ResolvedSymbol:
        match = _SYMBOL_PATTERN.fullmatch(input_symbol)
        if match is None:
            raise StockResearchInputError(
                "invalid_symbol_format",
                "Symbol must be exactly six ASCII digits, optionally prefixed by SH, SZ, or BJ.",
            )
        prefix, code = match.groups()
        normalized_prefix = prefix.upper() if prefix else None
        if code in _LEGACY_BSE_SYMBOLS:
            raise StockResearchInputError(
                "legacy_bse_symbol",
                "This is a legacy BSE symbol. Supply its current 920*** code; "
                "automatic lookup and mapping are not performed.",
            )
        if _is_depositary_receipt_range(code):
            raise StockResearchInputError(
                "non_a_share_symbol",
                "The supplied code is in a known depositary receipt range, not an "
                "A-share stock candidate range.",
            )
        exchange = _candidate_exchange(code)
        if exchange is None:
            raise StockResearchInputError(
                "non_a_share_symbol",
                "The supplied code is not a supported A-share stock candidate.",
            )
        expected_prefix = _EXCHANGE_PREFIX[exchange]
        if normalized_prefix not in {None, expected_prefix}:
            raise StockResearchInputError(
                "symbol_exchange_mismatch",
                f"Prefix {normalized_prefix} conflicts with the {exchange} candidate range.",
            )
        return ResolvedSymbol(
            input_symbol=input_symbol,
            code=code,
            exchange=exchange,
            normalized_symbol=f"{expected_prefix}{code}",
        )
