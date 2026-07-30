"""Domain boundary for the approved stock-card first-party workflow."""

from .contracts import (
    OutputValidationError,
    build_error_envelope,
    validate_output,
)
from .dependencies import (
    StockResearchDependencies,
    UnsupportedQuoteProvider,
    default_dependencies,
)
from .errors import StockResearchInputError
from .service import StockResearchService

__all__ = [
    "OutputValidationError",
    "StockResearchDependencies",
    "StockResearchInputError",
    "StockResearchService",
    "UnsupportedQuoteProvider",
    "build_error_envelope",
    "default_dependencies",
    "validate_output",
]
