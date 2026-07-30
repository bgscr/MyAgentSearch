"""Injectable system boundaries for the ticket #2 contract slice."""

import hashlib
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Literal, Protocol, TypedDict

from .symbols import ResolvedSymbol


class QuoteProviderResult(TypedDict):
    """The only provider outcome implemented by ticket #2."""

    outcome: Literal["unsupported"]


class QuoteProvider(Protocol):
    """The smallest quote boundary needed by the walking skeleton."""

    def get_quote(self, symbol: ResolvedSymbol) -> QuoteProviderResult:
        """Return one classified quote outcome."""
        ...


class UnsupportedQuoteProvider:
    """Default ticket #2 provider: deliberately performs no I/O."""

    def get_quote(self, _symbol: ResolvedSymbol) -> QuoteProviderResult:
        return {"outcome": "unsupported"}


def _default_id_factory(kind: str) -> str:
    return f"{kind}-{uuid.uuid4()}"


def _default_hash_factory(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


@dataclass(frozen=True)
class StockResearchDependencies:
    """System boundaries frozen at the public CLI test seam."""

    quote_provider: QuoteProvider
    wall_clock: Callable[[], datetime]
    monotonic_clock: Callable[[], float]
    trading_calendar: object | None
    trading_rule_set: object | None
    sleep: Callable[[float], None]
    backoff: Callable[[int], float]
    id_factory: Callable[[str], str]
    hash_factory: Callable[[bytes], str]


def default_dependencies() -> StockResearchDependencies:
    """Build production dependencies without enabling future-ticket behavior."""
    return StockResearchDependencies(
        quote_provider=UnsupportedQuoteProvider(),
        wall_clock=lambda: datetime.now(timezone.utc),
        monotonic_clock=time.monotonic,
        trading_calendar=None,
        trading_rule_set=None,
        sleep=time.sleep,
        backoff=lambda _attempt: 0.0,
        id_factory=_default_id_factory,
        hash_factory=_default_hash_factory,
    )
