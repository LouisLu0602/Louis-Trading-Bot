from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

import requests

from bot.config import BotConfig

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class CoinbaseSession:
    client: Any | None
    public_http: requests.Session


def create_client(config: BotConfig) -> CoinbaseSession:
    public_http = requests.Session()
    public_http.headers.update({"User-Agent": "coinbase-alert-bot/0.1"})
    public_http.trust_env = False

    if not config.api_key or not config.api_secret:
        logger.info("Coinbase API keys not set. Running in public market-data alert mode.")
        return CoinbaseSession(client=None, public_http=public_http)

    try:
        from coinbase.rest import RESTClient
    except ImportError:
        logger.warning(
            "Coinbase SDK is not installed in this Python environment. "
            "Falling back to public market-data alert mode."
        )
        return CoinbaseSession(client=None, public_http=public_http)

    client = RESTClient(api_key=config.api_key, api_secret=config.api_secret, verbose=False)
    return CoinbaseSession(client=client, public_http=public_http)
