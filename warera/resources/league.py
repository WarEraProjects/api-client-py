from __future__ import annotations

from ..models.league import UserLeague
from ._base import BaseResource


class LeagueResource(BaseResource):
    """
    Endpoints:
      • league.getUserLeague
    """

    async def get_user_league(self, user_id: str) -> UserLeague:
        """Get a user's weekly league group, standings and place rewards."""
        raw = await self._get("league.getUserLeague", userId=user_id)
        return UserLeague.model_validate(raw)
