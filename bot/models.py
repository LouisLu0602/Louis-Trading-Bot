from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class BookSnapshot:
    product_id: str
    best_bid: float | None
    best_ask: float | None

    @property
    def mid(self) -> float | None:
        if self.best_bid is None or self.best_ask is None:
            return None
        return round((self.best_bid + self.best_ask) / 2, 2)

    @property
    def spread(self) -> float | None:
        if self.best_bid is None or self.best_ask is None:
            return None
        return round(self.best_ask - self.best_bid, 2)


@dataclass(slots=True)
class AlertDecision:
    action: str
    product_id: str
    reason: str
    current_price: float
    reference_price: float
    quote_size: float
