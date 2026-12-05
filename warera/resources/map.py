from __future__ import annotations

from ..models.map import MapData
from ._base import BaseResource


class MapResource(BaseResource):
    """
    The world map.

    Endpoints:
      • map.getMapData
    """

    async def get_map_data(self) -> MapData:
        """Get the world map as TopoJSON plus overlays (about 2.7 MB)."""
        raw = await self._get("map.getMapData")
        return MapData.model_validate(raw)
