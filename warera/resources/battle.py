from __future__ import annotations

import typing
from collections.abc import AsyncIterator
from typing import Any

from .._enums import BattleDirection, BattleFilter
from ..models.battle import Battle, BattleLive
from ..models.common import CursorPage
from ._base import PaginatedResource


class BattleResource(PaginatedResource):
    """
    Endpoints:
      • battle.getById
      • battle.getLiveBattleData
      • battle.getBattles  (cursor-paginated)
      • battle.getActiveBattlesByCountry
      • battle.getViewersCount
    """

    async def get(self, battle_id: str) -> Battle:
        """Get full battle info by ID."""
        raw = await self._get("battle.getById", battleId=battle_id)
        return Battle.model_validate(raw)

    async def get_live(
        self,
        battle_id: str,
        *,
        round_number: int | None = None,
    ) -> BattleLive:
        """Get live battle data (scores, damage, time remaining)."""
        raw = await self._get(
            "battle.getLiveBattleData",
            battleId=battle_id,
            roundNumber=round_number,
        )
        return BattleLive.model_validate(raw)

    @typing.overload
    async def get_many(
        self,
        *,
        is_active: bool | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        direction: BattleDirection | str | None = None,
        filter: BattleFilter | str | None = None,
        defender_region_id: str | None = None,
        war_id: str | None = None,
        country_id: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[Battle]: ...

    @typing.overload
    async def get_many(
        self,
        *,
        is_active: bool | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        direction: BattleDirection | str | None = None,
        filter: BattleFilter | str | None = None,
        defender_region_id: str | None = None,
        war_id: str | None = None,
        country_id: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Battle]: ...

    async def get_many(
        self,
        *,
        is_active: bool | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        direction: BattleDirection | str | None = None,
        filter: BattleFilter | str | None = None,
        defender_region_id: str | None = None,
        war_id: str | None = None,
        country_id: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Battle] | AsyncIterator[Battle]:
        """Get battles with optional filters (cursor-paginated)."""
        if auto_items:
            return self._auto_items(
                self.get_many,
                max_pages=max_pages,
                cursor_end=cursor_end,
                is_active=is_active,
                limit=limit,
                cursor=cursor,
                direction=direction,
                filter=filter,
                defender_region_id=defender_region_id,
                war_id=war_id,
                country_id=country_id,
            )

        raw = await self._get(
            "battle.getBattles",
            isActive=is_active,
            limit=limit,
            cursor=cursor,
            direction=direction,
            filter=filter,
            defenderRegionId=defender_region_id,
            warId=war_id,
            countryId=country_id,
        )
        return CursorPage.from_raw(raw, Battle)

    async def get_active(self, **kwargs: Any) -> list[Battle]:
        """Convenience: fetch all active battles across the globe."""
        items = []
        async for item in await self.get_many(is_active=True, auto_items=True, **kwargs):
            items.append(item)
        return items

    async def get_ranking(
        self,
        battle_id: str,
        *,
        data_type: str = "damage",
        type: str = "user",
        side: str = "merged",
    ) -> dict[str, typing.Any]:
        """Deprecated: raw battle ranking. Use ``client.battle_ranking.get(...)``."""
        import warnings

        warnings.warn(
            "`battle.get_ranking()` is deprecated; use `client.battle_ranking.get()`.",
            DeprecationWarning,
            stacklevel=2,
        )
        res = await self._get(
            "battleRanking.getRanking", battleId=battle_id, dataType=data_type, type=type, side=side
        )
        return typing.cast(dict[str, typing.Any], res)

    async def get_active_by_country(self, country_id: str) -> list[str]:
        """Get the IDs of the active battles a country fights as attacker or defender."""
        raw = await self._get("battle.getActiveBattlesByCountry", countryId=country_id)
        if isinstance(raw, list):
            return [str(x) for x in raw]
        return []

    async def get_viewers_count(self, battle_id: str) -> int:
        """Get a battle's current viewer count."""
        raw = await self._get("battle.getViewersCount", battleId=battle_id)
        if raw is None:
            return 0
        return int(raw)
