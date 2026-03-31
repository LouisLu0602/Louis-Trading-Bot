from __future__ import annotations

from bot.config import BotConfig, MarketConfig
from bot.models import AlertDecision, BookSnapshot


def decide_alert(
    config: BotConfig,
    market: MarketConfig,
    snapshot: BookSnapshot,
    recent_mids: list[float],
) -> AlertDecision | None:
    if not market.enabled:
        return None

    current_mid = snapshot.mid
    current_spread = snapshot.spread
    if current_mid is None or current_spread is None:
        return None

    lookback_points = max(2, market.lookback_points or config.default_lookback_points)
    if len(recent_mids) < lookback_points:
        return None

    recent_window = recent_mids[-lookback_points:]
    reference_price = sum(recent_window) / len(recent_window)
    trigger_price = reference_price * (1 - market.drop_percent / 100)

    if current_spread > market.max_spread:
        return None

    if current_mid <= trigger_price:
        return AlertDecision(
            action="buy_alert",
            product_id=market.product_id,
            current_price=current_mid,
            reference_price=round(reference_price, 2),
            quote_size=market.quote_size or config.default_quote_size,
            reason=(
                f"price dropped {market.drop_percent:.2f}% or more below the recent average "
                f"and spread is only {current_spread:.2f}"
            ),
        )

    return None
