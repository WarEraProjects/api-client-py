from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.mu_sponsorship import (
    MuSponsorship,
    MuSponsorshipPage,
    MuSponsorshipsByCountry,
    SponsorableMu,
)
from ._base import BaseResource


class MuSponsorshipResource(BaseResource):
    """
    Endpoints:
      • muSponsorship.getActiveByCountryPaginated  (cursor-paginated)
      • muSponsorship.getByCountry
      • muSponsorship.getForMu
      • muSponsorship.getSponsorable
    """

    @typing.overload
    async def get_active_by_country(
        self,
        country_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[MuSponsorship]: ...

    @typing.overload
    async def get_active_by_country(
        self,
        country_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> MuSponsorshipPage: ...

    async def get_active_by_country(
        self,
        country_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> MuSponsorshipPage | AsyncIterator[MuSponsorship]:
        """
        Get a country's active MU sponsorships (cursor-paginated), oldest acceptance first.

        The returned page also carries ``mus``: the page's MUs keyed by MU ID. Because the
        list is oldest-first, ``cursor_end`` does not fit it.

        Args:
            limit: Page size, 1 to 100.
        """
        if auto_items:
            return self._auto_items(
                self.get_active_by_country,
                max_pages=max_pages,
                cursor_end=cursor_end,
                country_id=country_id,
                limit=limit,
                cursor=cursor,
            )

        raw = await self._get(
            "muSponsorship.getActiveByCountryPaginated",
            countryId=country_id,
            limit=limit,
            cursor=cursor,
        )
        return MuSponsorshipPage.from_response(raw)

    async def get_by_country(self, country_id: str) -> MuSponsorshipsByCountry:
        """Get a country's active, offered and past MU sponsorships."""
        raw = await self._get("muSponsorship.getByCountry", countryId=country_id)
        return MuSponsorshipsByCountry.model_validate(raw)

    async def get_for_mu(self, mu_id: str) -> MuSponsorship | None:
        """Get an MU's offered or active sponsorship, or ``None`` if it has none."""
        raw = await self._get("muSponsorship.getForMu", muId=mu_id)
        if raw is None:
            return None
        return MuSponsorship.model_validate(raw)

    async def get_sponsorable(
        self,
        country_id: str,
        *,
        search_text: str | None = None,
    ) -> list[SponsorableMu]:
        """
        Get MUs a country could sponsor.

        Args:
            search_text: Filter by MU name (up to 50 characters).
        """
        raw = await self._get(
            "muSponsorship.getSponsorable",
            countryId=country_id,
            searchText=search_text,
        )
        if isinstance(raw, list):
            return [SponsorableMu.model_validate(x) for x in raw]
        return []
