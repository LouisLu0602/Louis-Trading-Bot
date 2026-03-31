from __future__ import annotations

import logging

import requests

from bot.config import BotConfig
from bot.models import AlertDecision

logger = logging.getLogger(__name__)


def emit_alert(config: BotConfig, decision: AlertDecision) -> None:
    logger.warning(
        "BUY ALERT | %s | now=%.2f ref=%.2f size=$%.2f | %s",
        decision.product_id,
        decision.current_price,
        decision.reference_price,
        decision.quote_size,
        decision.reason,
    )
    _send_discord_alert(config, decision)


def emit_startup_message(config: BotConfig) -> None:
    logger.info("Alert bot startup notification enabled.")
    if not config.discord_webhook_url:
        return

    try:
        response = requests.post(
            config.discord_webhook_url,
            json={"content": "Coinbase alert bot started and is now watching markets."},
            timeout=10,
        )
        response.raise_for_status()
    except Exception as exc:
        logger.error("Failed to send Discord startup message: %s", exc)


def _send_discord_alert(config: BotConfig, decision: AlertDecision) -> None:
    if not config.discord_webhook_url:
        return

    content = (
        f"BUY ALERT `{decision.product_id}`\n"
        f"Now: `{decision.current_price:.2f}`\n"
        f"Reference: `{decision.reference_price:.2f}`\n"
        f"Suggested size: `${decision.quote_size:.2f}`\n"
        f"Reason: {decision.reason}"
    )

    try:
        response = requests.post(
            config.discord_webhook_url,
            json={"content": content},
            timeout=10,
        )
        response.raise_for_status()
    except Exception as exc:
        logger.error("Failed to send Discord alert: %s", exc)
