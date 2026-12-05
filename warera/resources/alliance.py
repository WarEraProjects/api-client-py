from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.alliance import Alliance
from ..models.common import CursorPage
from ..models.country import StrategicResourceBonuses
from ._base import PaginatedResource


class AllianceResource(PaginatedResource):
    """
    Endpoints:
      • alliance.getById
      • alliance.getByIds
      • alliance.getManyPaginated  (cursor-paginated)
      • alliance.getStrategicResourceBonuses
    """

    async def get(self, alliance_id: str) -> Alliance:
        """Get a single alliance by ID."""
        raw = await self._get("alliance.getById", allianceId=alliance_id)
        return Alliance.model_validate(raw)

    async def get_many(self, ids: list[str]) -> list[Alliance]:
        """Get multiple alliances by their IDs."""
        raw = await self._get("alliance.getByIds", ids=ids)
        if isinstance(raw, list):
            return [Alliance.model_validate(x) for x in raw]
        return []

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[Alliance]: ...

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Alliance]: ...

    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Alliance] | AsyncIterator[Alliance]:
        """
        Get alliances (cursor-paginated).
        """
        if auto_items:
            return self._auto_items(
                self.get_paginated,
                max_pages=max_pages,
                cursor_end=cursor_end,
                limit=limit,
                cursor=cursor,
            )

        raw = await self._get(
            "alliance.getManyPaginated",
            limit=limit,
            cursor=cursor,
        )
        return CursorPage.from_raw(raw, Alliance)

    async def get_strategic_resource_bonuses(
        self, alliance_id: str
    ) -> StrategicResourceBonuses | None:
        """Get the strategic resources an alliance holds and the bonuses they give.

        Returns ``None`` for an unknown alliance id.
        """
        raw = await self._get("alliance.getStrategicResourceBonuses", allianceId=alliance_id)
        if raw is None:
            return None
        return StrategicResourceBonuses.model_validate(raw)
