from __future__ import annotations

import argparse

from bot.bot import TradingBot
from bot.config import load_config
from bot.logging_utils import configure_logging


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Coinbase alert bot.")
    parser.add_argument("--once", action="store_true", help="Run one polling cycle and exit.")
    args = parser.parse_args()

    configure_logging()
    config = load_config()
    bot = TradingBot(config)

    if args.once:
        bot.run_once()
        return

    bot.serve_forever()


if __name__ == "__main__":
    main()
