from __future__ import annotations

from ..models.game_config import GameConfig, GameDates
from ._base import BaseResource


class GameConfigResource(BaseResource):
    """
    Endpoints:
      • gameConfig.getDates
      • gameConfig.getGameConfig
      • gameConfig.getMaxBountyRate
    """

    async def get_dates(self) -> GameDates:
        """Get current in-game date information."""
        raw = await self._get("gameConfig.getDates")
        return GameDates.model_validate(raw)

    async def get(self) -> GameConfig:
        """Get the full static game configuration (items, resources, industries, etc.)."""
        raw = await self._get_swr("gameConfig.getGameConfig", ttl_seconds=3600)
        return GameConfig.model_validate(raw)

    async def get_max_bounty_rate(self) -> float:
        """Get the maximum bounty rate."""
        raw = await self._get("gameConfig.getMaxBountyRate")
        if raw is None:
            return 0.0
        return float(raw)
