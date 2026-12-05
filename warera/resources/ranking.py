from __future__ import annotations

import warnings
from typing import Any

from .._enums import RankingType
from ..models.ranking import RankingEntry, RankingInfo, RankingPage
from ._base import BaseResource


def _items(raw: Any) -> list[Any]:
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict) and isinstance(raw.get("items"), list):
        return list(raw["items"])
    return []


class RankingResource(BaseResource):
    """
    Endpoints:
      • ranking.getRanking
      • ranking.getRankingPage
      • ranking.getRankingAround
    """

    async def get(self, ranking_type: RankingType | str) -> list[RankingEntry]:
        """
        Get the top 100 of a leaderboard.

        Example:
            entries = await client.ranking.get(RankingType.USER_WEALTH)
            for e in entries:
                print(e.rank, e.entity_id, e.value)
        """
        raw = await self._get("ranking.getRanking", rankingType=ranking_type)
        return [RankingEntry.model_validate(r) for r in _items(raw)]

    async def get_info(self, ranking_type: RankingType | str) -> RankingInfo:
        """Get leaderboard metadata (tier thresholds, entry count, last update)."""
        raw = await self._get("ranking.getRanking", rankingType=ranking_type)
        return RankingInfo.model_validate(raw if isinstance(raw, dict) else {})

    async def get_page(
        self,
        ranking_type: RankingType | str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        mu_id: str | None = None,
    ) -> RankingPage:
        """Get one page of a leaderboard, optionally filtered to a country or MU."""
        raw = await self._get(
            "ranking.getRankingPage",
            rankingType=ranking_type,
            limit=limit,
            cursor=cursor,
            countryId=country_id,
            muId=mu_id,
        )
        page = RankingPage.from_raw(raw, RankingEntry)
        if isinstance(raw, dict) and isinstance(raw.get("ranking"), dict):
            page.ranking = RankingInfo.model_validate(raw["ranking"])
        return page

    async def get_around(
        self,
        ranking_type: RankingType | str,
        entity_id: str,
        *,
        country_id: str | None = None,
        mu_id: str | None = None,
    ) -> list[RankingEntry]:
        """Get the leaderboard entries just above and below an entity."""
        raw = await self._get(
            "ranking.getRankingAround",
            rankingType=ranking_type,
            entityId=entity_id,
            countryId=country_id,
            muId=mu_id,
        )
        return [RankingEntry.model_validate(r) for r in _items(raw)]

    async def get_ranking(
        self, ranking_type: RankingType | str, country_id: str | None = None
    ) -> list[RankingEntry]:
        """Deprecated: use :meth:`get`, or :meth:`get_page` to filter by country."""
        warnings.warn(
            "`ranking.get_ranking()` is deprecated; use `get()` or `get_page(country_id=...)`.",
            DeprecationWarning,
            stacklevel=2,
        )
        if country_id:
            return list((await self.get_page(ranking_type, country_id=country_id)).items)
        return await self.get(ranking_type)
