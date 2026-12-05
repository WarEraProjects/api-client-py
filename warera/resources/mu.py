from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.common import CursorPage
from ..models.military_unit import MilitaryUnit, MuReputationBuyStatus
from ._base import PaginatedResource


class MUResource(PaginatedResource):
    """
    Endpoints:
      • mu.getById
      • mu.getManyPaginated  (also backs get_by_country)  (cursor-paginated)
      • mu.getReputationBuyStatus
    """

    async def get(self, mu_id: str) -> MilitaryUnit:
        """Get a military unit by ID."""
        raw = await self._get("mu.getById", muId=mu_id)
        return MilitaryUnit.model_validate(raw)

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        member_id: str | None = None,
        user_id: str | None = None,
        search: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[MilitaryUnit]: ...

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        member_id: str | None = None,
        user_id: str | None = None,
        search: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[MilitaryUnit]: ...

    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        member_id: str | None = None,
        user_id: str | None = None,
        search: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[MilitaryUnit] | AsyncIterator[MilitaryUnit]:
        """
        Get military units (cursor-paginated).

        Args:
            member_id:  Filter: MUs that this user is a member of.
            user_id:    Filter: MUs owned/created by this user.
            search:     Text search across MU names.
        """
        if auto_items:
            return self._auto_items(
                self.get_paginated,
                max_pages=max_pages,
                cursor_end=cursor_end,
                limit=limit,
                cursor=cursor,
                member_id=member_id,
                user_id=user_id,
                search=search,
            )

        raw = await self._get(
            "mu.getManyPaginated",
            limit=limit,
            cursor=cursor,
            memberId=member_id,
            userId=user_id,
            search=search,
        )
        return CursorPage.from_raw(raw, MilitaryUnit)

    async def get_many(self, mu_ids: list[str]) -> list[MilitaryUnit | None]:
        """Fetch multiple military units by ID concurrently using the auto-batcher."""
        import asyncio

        futs = [self.get(mid) for mid in mu_ids]
        results = await asyncio.gather(*futs, return_exceptions=True)
        return [r if not isinstance(r, BaseException) else None for r in results]

    async def get_by_country(self, country_id: str) -> list[MilitaryUnit]:
        """
        Every military unit based in ``country_id``.

        The API has no country filter for MUs (``mu.getManyPaginated`` ignores
        ``countryId``), so this pages through all MUs, 100 per request (the server max),
        and filters on :attr:`MilitaryUnit.country_id`. About 20 requests for 2,000 MUs.
        """
        return [
            mu
            async for mu in await self.get_paginated(auto_items=True)
            if mu.country_id == country_id
        ]

    async def get_reputation_buy_status(self, mu_id: str) -> MuReputationBuyStatus:
        """Get whether an MU can buy mercenary reputation now, and at what cost."""
        raw = await self._get("mu.getReputationBuyStatus", muId=mu_id)
        return MuReputationBuyStatus.model_validate(raw)
