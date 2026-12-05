from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import WareraModel


class ItemPrice(WareraModel):
    item_code: str | None = None
    price: float | None = None
    quantity: int | None = None
    country_id: str | None = None
    updated_at: str | None = None


class TradingOrder(WareraModel):
    item_code: str | None = None
    price: float | None = None
    quantity: int | None = None
    order_type: str | None = None  # "buy" | "sell"
    country: str | None = None
    country_id: str | None = None
    user_id: str | None = None
    created_at: str | None = None
    expires_at: str | None = None
    offer_at: str | None = None
    type: str | None = None
    user: str | None = None


class ItemOffer(WareraModel):
    item_code: str | None = None
    price: float | None = None
    quantity: int | None = None
    seller_id: str | None = None
    country_id: str | None = None
    region_id: str | None = None
    created_at: str | None = None
    offer_at: str | None = None
    type: str | None = None
    user: str | None = None


class ItemTradingValue(WareraModel):
    """One day of an item's market trades."""

    value_at: str | None = None
    avg_value: float | None = None
    total_value: float | None = None
    total_quantity: float | None = None
    transactions_count: int | None = None


class ItemTradingHistory(WareraModel):
    """An item's price history over the last 30 days (oldest first)."""

    item_code: str | None = None
    min_price: float | None = None
    max_price: float | None = None
    values: list[ItemTradingValue] = Field(default_factory=list)
    current_value: float | None = None
    sell_orders: list[Any] = Field(default_factory=list)
    buy_orders: list[Any] = Field(default_factory=list)
