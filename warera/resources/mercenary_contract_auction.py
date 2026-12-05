from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from .._enums import MercenaryAuctionStatus
from ..models.common import CursorPage
from ..models.mercenary_contract_auction import (
    MercenaryContractAuction,
    MercenaryContractAuctionBidEligibility,
)
from ._base import PaginatedResource


class MercenaryContractAuctionResource(PaginatedResource):
    """
    Endpoints:
      • mercenaryContractAuction.getPaginatedAuctions
      • mercenaryContractAuction.getActiveAuctions  (cursor-paginated)
      • mercenaryContractAuction.getBidEligibility
    """

    @typing.overload
    async def get_paginated_auctions(
        self,
        *,
        country_id: str | None = None,
        battle_id: str | None = None,
        status: MercenaryAuctionStatus | str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[MercenaryContractAuction]: ...

    @typing.overload
    async def get_paginated_auctions(
        self,
        *,
        country_id: str | None = None,
        battle_id: str | None = None,
        status: MercenaryAuctionStatus | str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[MercenaryContractAuction]: ...

    async def get_paginated_auctions(
        self,
        *,
        country_id: str | None = None,
        battle_id: str | None = None,
        status: MercenaryAuctionStatus | str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[MercenaryContractAuction] | AsyncIterator[MercenaryContractAuction]:
        """
        Get mercenary contract auctions (cursor-paginated).
        """
        if auto_items:
            return self._auto_items(
                self.get_paginated_auctions,
                max_pages=max_pages,
                cursor_end=cursor_end,
                max_page_size=50,
                country_id=country_id,
                battle_id=battle_id,
                status=status,
                limit=limit,
                cursor=cursor,
            )

        raw = await self._get(
            "mercenaryContractAuction.getPaginatedAuctions",
            countryId=country_id,
            battleId=battle_id,
            status=status,
            limit=limit,
            cursor=cursor,
        )
        return CursorPage.from_raw(raw, MercenaryContractAuction)

    @typing.overload
    async def get_active_auctions(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        battle_id: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[MercenaryContractAuction]: ...

    @typing.overload
    async def get_active_auctions(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        battle_id: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[MercenaryContractAuction]: ...

    async def get_active_auctions(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        battle_id: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[MercenaryContractAuction] | AsyncIterator[MercenaryContractAuction]:
        """
        Get open mercenary contract auctions, newest first (cursor-paginated).

        Args:
            limit:      Page size (the server uses 20 when omitted).
            country_id: Filter by the auction's country.
            battle_id:  Filter by battle.
        """
        if auto_items:
            return self._auto_items(
                self.get_active_auctions,
                max_pages=max_pages,
                cursor_end=cursor_end,
                max_page_size=50,
                limit=limit,
                cursor=cursor,
                country_id=country_id,
                battle_id=battle_id,
            )

        raw = await self._get(
            "mercenaryContractAuction.getActiveAuctions",
            limit=limit,
            cursor=cursor,
            countryId=country_id,
            battleId=battle_id,
        )
        return CursorPage.from_raw(raw, MercenaryContractAuction)

    async def get_bid_eligibility(
        self, mu_id: str, auction_ids: list[str]
    ) -> dict[str, MercenaryContractAuctionBidEligibility]:
        """
        Check whether an MU may bid on each auction (up to 50 auction IDs).

        Returns a dict keyed by auction ID; unknown auction IDs are left out.
        """
        raw = await self._get(
            "mercenaryContractAuction.getBidEligibility",
            muId=mu_id,
            auctionIds=auction_ids,
        )
        if isinstance(raw, dict):
            return {
                k: MercenaryContractAuctionBidEligibility.model_validate(v) for k, v in raw.items()
            }
        return {}
