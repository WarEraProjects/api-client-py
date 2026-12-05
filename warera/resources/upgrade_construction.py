from __future__ import annotations

import builtins
import typing
from collections.abc import AsyncIterator
from typing import Any

from ..models.common import CursorPage
from ..models.upgrade_construction import UpgradeConstruction
from ._base import BaseResource


def _constructions(raw: Any) -> builtins.list[UpgradeConstruction]:
    if isinstance(raw, builtins.list):
        return [UpgradeConstruction.model_validate(x) for x in raw if isinstance(x, dict)]
    return []


class UpgradeConstructionResource(BaseResource):
    """
    Buildings under construction.

    Endpoints:
      • upgradeConstruction.getMapConstructions
      • upgradeConstruction.getRegionConstructions
      • upgradeConstruction.listConstructions  (cursor-paginated)
    """

    async def get_map_constructions(self) -> builtins.list[UpgradeConstruction]:
        """Get every construction on the world map."""
        raw = await self._get("upgradeConstruction.getMapConstructions")
        return _constructions(raw)

    async def get_region_constructions(self, region_id: str) -> builtins.list[UpgradeConstruction]:
        """Get the constructions in one region."""
        raw = await self._get("upgradeConstruction.getRegionConstructions", regionId=region_id)
        return _constructions(raw)

    @typing.overload
    async def list(
        self,
        *,
        region_id: str | None = None,
        country_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[UpgradeConstruction]: ...

    @typing.overload
    async def list(
        self,
        *,
        region_id: str | None = None,
        country_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[UpgradeConstruction]: ...

    async def list(
        self,
        *,
        region_id: str | None = None,
        country_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[UpgradeConstruction] | AsyncIterator[UpgradeConstruction]:
        """
        List constructions in a region and/or country (cursor-paginated).

        At least one of ``region_id`` or ``country_id`` is required.

        Raises:
            ValueError: if both ``region_id`` and ``country_id`` are ``None``.
        """
        if region_id is None and country_id is None:
            raise ValueError("upgrade_construction.list requires region_id or country_id")

        if auto_items:
            return self._auto_items(
                self.list,
                max_pages=max_pages,
                cursor_end=cursor_end,
                max_page_size=50,
                region_id=region_id,
                country_id=country_id,
                limit=limit,
                cursor=cursor,
            )

        raw = await self._get(
            "upgradeConstruction.listConstructions",
            regionId=region_id,
            countryId=country_id,
            limit=limit,
            cursor=cursor,
        )
        return CursorPage.from_raw(raw, UpgradeConstruction)
