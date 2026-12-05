from __future__ import annotations

import typing
from collections.abc import AsyncIterator
from typing import Any

from ..models.common import CursorPage
from ..models.manager_offer import ManagerOffer, ManagerOfferWageStats
from ._base import BaseResource


class ManagerOfferResource(BaseResource):
    """
    Open job offers for company managers.

    Endpoints:
      • managerOffer.getByCompanyId
      • managerOffer.getManyPaginated  (cursor-paginated)
      • managerOffer.getWageStats
    """

    async def get_by_company(self, company_id: str) -> ManagerOffer | None:
        """Get a company's open manager offer; ``None`` when it has none."""
        raw = await self._get("managerOffer.getByCompanyId", companyId=company_id)
        if raw is None:
            return None
        return ManagerOffer.model_validate(raw)

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[ManagerOffer]: ...

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[ManagerOffer]: ...

    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[ManagerOffer] | AsyncIterator[ManagerOffer]:
        """
        Get open manager offers, highest ``max_hourly_wage`` first (cursor-paginated).

        Args:
            limit:      Page size, 1 to 50 (the server uses 20 without it).
            cursor:     Cursor from a previous page.
            country_id: Only offers in this country's regions.
        """
        if auto_items:
            return self._auto_items(
                self.get_paginated,
                max_pages=max_pages,
                cursor_end=cursor_end,
                max_page_size=50,
                limit=limit,
                cursor=cursor,
                country_id=country_id,
            )

        raw = await self._get(
            "managerOffer.getManyPaginated",
            limit=limit,
            cursor=cursor,
            countryId=country_id,
        )
        return CursorPage.from_raw(raw, ManagerOffer)

    async def get_wage_stats(
        self,
        *,
        management: float | None = None,
        citizenship: str | None = None,
    ) -> ManagerOfferWageStats:
        """
        Get the allowed manager wage range and the top open offer.

        With ``management`` and/or ``citizenship`` (a country id) the server also
        returns ``top_eligible_offer``: the best offer that profile qualifies for.
        """
        profile: dict[str, Any] | None = None
        if management is not None or citizenship is not None:
            profile = {
                k: v
                for k, v in (("management", management), ("citizenship", citizenship))
                if v is not None
            }
        raw = await self._get("managerOffer.getWageStats", profile=profile)
        return ManagerOfferWageStats.model_validate(raw)
