from __future__ import annotations

from typing import Any

from ..models.game_stat import GameStatHolderCount
from ._base import BaseResource


def _scalar(raw: Any) -> float:
    if raw is None:
        return 0.0
    return float(raw)


class GameStatResource(BaseResource):
    """
    Endpoints:
      • gameStat.getEquipmentAvgByCode
      • gameStat.getBadgeStats
      • gameStat.getMilestoneStats
      • gameStat.getPpMoneyValue
      • gameStat.getPpMoneyValueByItem
      • gameStat.getWorldDevelopment
    """

    async def get_equipment_avg(self, item_code: str) -> float:
        """
        Get the average quality/stat value for a given equipment item code.

        Args:
            item_code: The item code to look up (e.g. ``"helmet"``, ``"sword"``).

        Returns:
            A float representing the average equipment value.
        """
        raw = await self._get("gameStat.getEquipmentAvgByCode", itemCode=item_code)
        if isinstance(raw, (int, float)):
            return float(raw)
        if isinstance(raw, dict):
            # Handle potential wrapped response
            for key in ("value", "avg", "average", "result"):
                val = raw.get(key)
                if val is not None:
                    return float(val)
        return float(raw)

    async def get_badge_stats(self) -> dict[str, GameStatHolderCount]:
        """Get how many users hold each badge, keyed by badge code."""
        raw = await self._get("gameStat.getBadgeStats")
        if not isinstance(raw, dict):
            return {}
        return {k: GameStatHolderCount.model_validate(v) for k, v in raw.items()}

    async def get_milestone_stats(self) -> dict[str, dict[str, GameStatHolderCount]]:
        """Get how many users reached each milestone tier, keyed by milestone code then tier."""
        raw = await self._get("gameStat.getMilestoneStats")
        if not isinstance(raw, dict):
            return {}
        return {
            code: {tier: GameStatHolderCount.model_validate(v) for tier, v in tiers.items()}
            for code, tiers in raw.items()
            if isinstance(tiers, dict)
        }

    async def get_pp_money_value(self) -> float:
        """Get the money value of one production point."""
        return _scalar(await self._get("gameStat.getPpMoneyValue"))

    async def get_pp_money_value_by_item(self) -> dict[str, float]:
        """Get the money value of one production point, keyed by item code."""
        raw = await self._get("gameStat.getPpMoneyValueByItem")
        if not isinstance(raw, dict):
            return {}
        return {k: float(v) for k, v in raw.items() if v is not None}

    async def get_world_development(self) -> float:
        """Get the world's total development."""
        return _scalar(await self._get("gameStat.getWorldDevelopment"))
