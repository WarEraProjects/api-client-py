"""Asset sale resource — wraps assetSale.getLastSkinGifts."""

from __future__ import annotations

from ..models.asset_sale import SkinGift
from ._base import BaseResource


class AssetSaleResource(BaseResource):
    """
    Endpoints:
      • assetSale.getLastSkinGifts
    """

    async def get_last_skin_gifts(self) -> list[SkinGift]:
        """Get the latest skin gifts, newest first."""
        raw = await self._get("assetSale.getLastSkinGifts")
        if isinstance(raw, list):
            return [SkinGift.model_validate(x) for x in raw]
        return []
