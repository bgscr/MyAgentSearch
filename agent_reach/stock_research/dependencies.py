"""Injectable system boundaries for stock-card generation."""

import hashlib
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Literal, Protocol, TypedDict, runtime_checkable

from .quotes import Provider, TencentQuoteProvider, XueqiuQuoteProvider
from .sessions import BUILTIN_CALENDAR, BUILTIN_RULES, Calendar, TradingRuleSet
from .symbols import ResolvedSymbol


class QuoteProviderResult(TypedDict):
    """Original no-I/O provider contract, retained for existing callers."""

    outcome: Literal["unsupported"]


@runtime_checkable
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

    quote_provider: QuoteProvider | Provider | tuple[Provider, ...]
    wall_clock: Callable[[], datetime]
    monotonic_clock: Callable[[], float]
    trading_calendar: Calendar | None
    trading_rule_set: tuple[TradingRuleSet, ...] | None
    sleep: Callable[[float], None]
    backoff: Callable[[int], float]
    id_factory: Callable[[str], str]
    hash_factory: Callable[[bytes], str]
    budget_seconds: float = 8.0


def default_dependencies(provider: str = "tencent") -> StockResearchDependencies:
    """Choose one read-only quote provider for a single card."""
    providers: dict[str, Callable[[], Provider]] = {
        "tencent": TencentQuoteProvider,
        "xueqiu": XueqiuQuoteProvider,
    }
    return StockResearchDependencies(
        quote_provider=providers[provider](),
        wall_clock=lambda: datetime.now(timezone.utc),
        monotonic_clock=time.monotonic,
        trading_calendar=BUILTIN_CALENDAR,
        trading_rule_set=BUILTIN_RULES,
        sleep=time.sleep,
        backoff=lambda _attempt: 0.25,
        id_factory=_default_id_factory,
        hash_factory=_default_hash_factory,
    )
