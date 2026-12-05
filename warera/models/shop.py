from __future__ import annotations

from .common import WareraModel


class ShopGift(WareraModel):
    """A gifted subscription: who gave it and who received it."""

    gifted_by: str | None = None
    recipient: str | None = None
    created_at: str | None = None


class ShopSubscribedUser(WareraModel):
    """A recently subscribed user (``id`` is the user id)."""

    subscription_date: str | None = None


class ShopGiftGiver(WareraModel):
    """A top gift giver (``id`` is the user id) with their gift count."""

    gift_count: int | None = None
    username: str | None = None
