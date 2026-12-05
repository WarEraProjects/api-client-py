from __future__ import annotations

from ..models.mu_league import MuLeague, MuLeagueDivisionCounts
from ._base import BaseResource


class MuLeagueResource(BaseResource):
    """
    Endpoints:
      • muLeague.getDivisionCounts
      • muLeague.getMuLeague
    """

    async def get_division_counts(self) -> MuLeagueDivisionCounts:
        """Get the number of MUs in each league division this week."""
        raw = await self._get("muLeague.getDivisionCounts")
        return MuLeagueDivisionCounts.model_validate(raw)

    async def get(self, mu_id: str) -> MuLeague:
        """Get an MU's weekly league group, standings, member shares and place pots."""
        raw = await self._get("muLeague.getMuLeague", muId=mu_id)
        return MuLeague.model_validate(raw)
