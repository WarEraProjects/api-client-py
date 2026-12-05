"""Shop resource — recent subscription gifts, subscribers and top gift givers."""

from __future__ import annotations

from ..models.shop import ShopGift, ShopGiftGiver, ShopSubscribedUser
from ._base import BaseResource


class ShopResource(BaseResource):
    """
    Endpoints:
      • shop.getLastGifts
      • shop.getSubscribedUsers
      • shop.getTopGiftGivers
    """

    async def get_last_gifts(self) -> list[ShopGift]:
        """Get the latest gifted subscriptions, newest first."""
        raw = await self._get("shop.getLastGifts")
        if isinstance(raw, list):
            return [ShopGift.model_validate(x) for x in raw]
        return []

    async def get_subscribed_users(self) -> list[ShopSubscribedUser]:
        """Get the most recently subscribed users."""
        raw = await self._get("shop.getSubscribedUsers")
        if isinstance(raw, list):
            return [ShopSubscribedUser.model_validate(x) for x in raw]
        return []

    async def get_top_gift_givers(self) -> list[ShopGiftGiver]:
        """Get the users who gifted the most subscriptions."""
        raw = await self._get("shop.getTopGiftGivers")
        if isinstance(raw, list):
            return [ShopGiftGiver.model_validate(x) for x in raw]
        return []
