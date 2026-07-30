"""Errors surfaced by the stock research domain boundary."""


class StockResearchInputError(ValueError):
    """A user-supplied stock symbol cannot enter the research workflow."""

    def __init__(self, error_code: str, detail: str) -> None:
        super().__init__(detail)
        self.error_code = error_code
        self.detail = detail
