from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.common import CursorPage
from ..models.donation import Donation, DonationTotals
from ._base import PaginatedResource


class DonationResource(PaginatedResource):
    """
    Endpoints:
      • donation.getManyPaginated  (cursor-paginated)
      • donation.getTotalDonations
    """

    @typing.overload
    async def get_paginated(
        self,
        *,
        mu_id: str | None = None,
        country_id: str | None = None,
        party_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        direction: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[Donation]: ...

    @typing.overload
    async def get_paginated(
        self,
        *,
        mu_id: str | None = None,
        country_id: str | None = None,
        party_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        direction: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Donation]: ...

    async def get_paginated(
        self,
        *,
        mu_id: str | None = None,
        country_id: str | None = None,
        party_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        direction: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Donation] | AsyncIterator[Donation]:
        """
        Get donations (cursor-paginated), filtered by target entity.

        At least one of ``mu_id``, ``country_id``, or ``party_id`` is recommended.

        Args:
            direction: ``"forward"`` (default) or ``"backward"`` pagination.
        """
        if auto_items:
            return self._auto_items(
                self.get_paginated,
                max_pages=max_pages,
                cursor_end=cursor_end,
                mu_id=mu_id,
                country_id=country_id,
                party_id=party_id,
                limit=limit,
                cursor=cursor,
                direction=direction,
            )

        raw = await self._get(
            "donation.getManyPaginated",
            muId=mu_id,
            countryId=country_id,
            partyId=party_id,
            limit=limit,
            cursor=cursor,
            direction=direction,
        )
        return CursorPage.from_raw(raw, Donation)

    async def get_totals(
        self,
        *,
        mu_id: str | None = None,
        country_id: str | None = None,
        party_id: str | None = None,
    ) -> DonationTotals:
        """
        Get aggregate donation totals (total amount and donor count) for a target.

        Args:
            mu_id:      Military unit to aggregate for.
            country_id: Country to aggregate for.
            party_id:   Party to aggregate for.
        """
        raw = await self._get(
            "donation.getTotalDonations",
            muId=mu_id,
            countryId=country_id,
            partyId=party_id,
        )
        return DonationTotals.model_validate(raw)
