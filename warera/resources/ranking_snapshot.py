from __future__ import annotations

from .._enums import RankingHistoryRange, RankingType
from ..models.ranking_snapshot import RankingSnapshotDay, RecentRanks
from ._base import BaseResource


class RankingSnapshotResource(BaseResource):
    """
    Endpoints:
      • rankingSnapshot.getEntityRecentRanks
      • rankingSnapshot.getHistory
      • rankingSnapshot.getPreviousRanks
    """

    async def get_entity_recent_ranks(self, entity_id: str) -> RecentRanks:
        """Get a user's, country's, MU's or alliance's rank in every ranking over recent days."""
        raw = await self._get("rankingSnapshot.getEntityRecentRanks", entityId=entity_id)
        return RecentRanks.model_validate(raw)

    async def get_history(
        self,
        entity_id: str,
        ranking_type: RankingType | str,
        range: RankingHistoryRange | str,
    ) -> list[RankingSnapshotDay]:
        """
        Get an entity's daily snapshots in one ranking, oldest first.

        Args:
            entity_id:    A user, country, MU or alliance ID.
            ranking_type: The ranking, e.g. ``RankingType.USER_DAMAGES``.
            range:        ``"7d"``, ``"30d"``, ``"90d"`` or ``"1y"``.
        """
        raw = await self._get(
            "rankingSnapshot.getHistory",
            entityId=entity_id,
            rankingType=ranking_type,
            range=range,
        )
        if isinstance(raw, list):
            return [RankingSnapshotDay.model_validate(x) for x in raw]
        return []

    async def get_previous_ranks(
        self,
        ranking_type: RankingType | str,
        entity_ids: list[str],
    ) -> dict[str, int]:
        """
        Get each entity's rank in the latest daily snapshot, keyed by entity ID.

        Args:
            ranking_type: The ranking.
            entity_ids:   1 to 100 entity IDs; IDs without a rank are left out.
        """
        raw = await self._get(
            "rankingSnapshot.getPreviousRanks",
            rankingType=ranking_type,
            entityIds=entity_ids,
        )
        if isinstance(raw, dict):
            return {k: int(v) for k, v in raw.items() if v is not None}
        return {}
