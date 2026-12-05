from __future__ import annotations

from ..models.contribution import ContributionPage
from ._base import BaseResource


class ContributionResource(BaseResource):
    """
    Endpoints:
      • contribution.getCountryUnrestContributions  (page-number paginated)
      • contribution.getRegionContributions  (page-number paginated)
    """

    async def get_country_unrest(
        self,
        country_id: str,
        *,
        page: int | None = None,
        limit: int | None = None,
    ) -> ContributionPage:
        """
        Get contributions to a country's unrest, newest first.

        Args:
            page:  Page number, starting at 1.
            limit: Accepted, but the server currently always returns 10 rows.
        """
        raw = await self._get(
            "contribution.getCountryUnrestContributions",
            countryId=country_id,
            page=page,
            limit=limit,
        )
        return ContributionPage.model_validate(raw)

    async def get_region(
        self,
        region_id: str,
        *,
        page: int | None = None,
        limit: int | None = None,
    ) -> ContributionPage:
        """
        Get contributions to a region's resistance, newest first.

        Args:
            page:  Page number, starting at 1.
            limit: Accepted, but the server currently always returns 10 rows.
        """
        raw = await self._get(
            "contribution.getRegionContributions",
            regionId=region_id,
            page=page,
            limit=limit,
        )
        return ContributionPage.model_validate(raw)
