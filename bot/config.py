from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


@dataclass(slots=True)
class MarketConfig:
    name: str
    product_id: str
    quote_size: float = 10.0
    drop_percent: float = 1.0
    lookback_points: int = 6
    max_spread: float = 5.0
    enabled: bool = True


@dataclass(slots=True)
class BotConfig:
    api_key: str | None
    api_secret: str | None
    discord_webhook_url: str | None
    dry_run: bool
    poll_interval_seconds: int
    default_quote_size: float
    default_drop_percent: float
    default_lookback_points: int
    default_max_spread: float
    markets_config: Path


def _get_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_float(name: str, default: float) -> float:
    value = os.getenv(name)
    return float(value) if value else default


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    return int(value) if value else default


def load_config() -> BotConfig:
    load_dotenv()

    markets_path = Path(os.getenv("MARKETS_CONFIG", "./markets.example.json")).expanduser()
    return BotConfig(
        api_key=os.getenv("COINBASE_API_KEY") or None,
        api_secret=os.getenv("COINBASE_API_SECRET") or None,
        discord_webhook_url=os.getenv("DISCORD_WEBHOOK_URL") or None,
        dry_run=_get_bool("DRY_RUN", True),
        poll_interval_seconds=_get_int("POLL_INTERVAL_SECONDS", 30),
        default_quote_size=_get_float("DEFAULT_QUOTE_SIZE", 10.0),
        default_drop_percent=_get_float("DEFAULT_DROP_PERCENT", 1.0),
        default_lookback_points=_get_int("DEFAULT_LOOKBACK_POINTS", 6),
        default_max_spread=_get_float("DEFAULT_MAX_SPREAD", 5.0),
        markets_config=markets_path,
    )


def load_markets(path: Path) -> list[MarketConfig]:
    raw: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    markets: list[MarketConfig] = []
    for item in raw:
        markets.append(
            MarketConfig(
                name=item["name"],
                product_id=str(item["product_id"]),
                quote_size=float(item.get("quote_size", 10.0)),
                drop_percent=float(item.get("drop_percent", 1.0)),
                lookback_points=int(item.get("lookback_points", 6)),
                max_spread=float(item.get("max_spread", 5.0)),
                enabled=bool(item.get("enabled", True)),
            )
        )
    return markets
