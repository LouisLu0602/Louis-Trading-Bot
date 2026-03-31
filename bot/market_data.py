from __future__ import annotations

from typing import Any

from bot.models import BookSnapshot


def _first_price(levels: Any) -> float | None:
    if not levels:
        return None

    first = levels[0]
    if isinstance(first, dict):
        value = first.get("price")
    else:
        value = getattr(first, "price", None)

    return float(value) if value is not None else None


def get_book_snapshot(client: Any, public_http: Any, product_id: str) -> BookSnapshot:
    if client is not None:
        response = client.get_best_bid_ask(product_ids=product_id)
        payload = response.to_dict() if hasattr(response, "to_dict") else response
        pricebooks = payload.get("pricebooks", [])
        pricebook = pricebooks[0] if pricebooks else {}
        return BookSnapshot(
            product_id=product_id,
            best_bid=_first_price(pricebook.get("bids")),
            best_ask=_first_price(pricebook.get("asks")),
        )

    response = public_http.get(
        f"https://api.coinbase.com/api/v3/brokerage/market/products/{product_id}/ticker",
        params={"limit": 1},
        timeout=10,
    )
    response.raise_for_status()
    payload = response.json()
    return BookSnapshot(
        product_id=product_id,
        best_bid=float(payload["best_bid"]) if payload.get("best_bid") else None,
        best_ask=float(payload["best_ask"]) if payload.get("best_ask") else None,
    )
