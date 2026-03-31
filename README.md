# Coinbase Alert Bot

This bot does not place orders. It watches Coinbase prices and tells you when a simple default buy condition is met.

## What it does

- watches `BTC-USDC` by default
- checks the market every 30 seconds
- computes a recent average price
- prints a `BUY ALERT` when the current price drops enough below that recent average
- skips alerts when the spread is too wide

## Default rule

The default setup alerts when:

- price is about `1%` below the recent average
- the recent average uses the last `6` observations
- spread is no wider than `$5`

## Example commands

```powershell
cd "C:\Users\yaolu\OneDrive\桌面\polymarketTrade"
copy .env.example .env
.\.venv\bin\python.exe -m pip install -e .
.\.venv\bin\python.exe -m bot.main
```

## Env file

```env
COINBASE_API_KEY=
COINBASE_API_SECRET=
DISCORD_WEBHOOK_URL=
DRY_RUN=true
POLL_INTERVAL_SECONDS=30
DEFAULT_QUOTE_SIZE=10
DEFAULT_DROP_PERCENT=1.0
DEFAULT_LOOKBACK_POINTS=6
DEFAULT_MAX_SPREAD=5.0
MARKETS_CONFIG=./markets.example.json
```

You can leave the Coinbase API values blank. The bot will still use public market data and print alerts.

If you add `DISCORD_WEBHOOK_URL`, the bot will also send each `BUY ALERT` to your Discord channel.
