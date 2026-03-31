from __future__ import annotations

import logging
import time
from collections import defaultdict, deque

from bot.client import create_client
from bot.config import BotConfig, MarketConfig, load_markets
from bot.execution import emit_alert, emit_startup_message
from bot.market_data import get_book_snapshot
from bot.strategy import decide_alert

logger = logging.getLogger(__name__)


class TradingBot:
    def __init__(self, config: BotConfig) -> None:
        self.config = config
        self.session = create_client(config)
        self.markets = load_markets(config.markets_config)
        self.price_history: dict[str, deque[float]] = defaultdict(lambda: deque(maxlen=100))
        self.last_alert_price: dict[str, float] = {}

    def run_once(self) -> None:
        for market in self.markets:
            self._process_market(market)

    def serve_forever(self) -> None:
        logger.info("Starting Coinbase alert bot loop with %s second poll interval", self.config.poll_interval_seconds)
        emit_startup_message(self.config)
        while True:
            self.run_once()
            time.sleep(self.config.poll_interval_seconds)

    def _process_market(self, market: MarketConfig) -> None:
        snapshot = get_book_snapshot(self.session.client, self.session.public_http, market.product_id)
        current_mid = snapshot.mid
        if current_mid is not None:
            self.price_history[market.product_id].append(current_mid)

        logger.info(
            "Market=%s product=%s bid=%s ask=%s mid=%s spread=%s",
            market.name,
            market.product_id,
            snapshot.best_bid,
            snapshot.best_ask,
            snapshot.mid,
            snapshot.spread,
        )

        decision = decide_alert(
            self.config,
            market,
            snapshot,
            list(self.price_history[market.product_id]),
        )
        if not decision:
            return

        last_price = self.last_alert_price.get(decision.product_id)
        if last_price is not None and abs(last_price - decision.current_price) < 5:
            return

        emit_alert(self.config, decision)
        self.last_alert_price[decision.product_id] = decision.current_price
