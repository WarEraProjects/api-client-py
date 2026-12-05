from __future__ import annotations

from .._enums import BattleRankingDataType, BattleRankingEntityType, BattleRankingSide
from ..models.battle_ranking import BattleRankingEntry, PrivateMercenaryDamage
from ._base import BaseResource


class BattleRankingResource(BaseResource):
    """
    Endpoints:
      • battleRanking.getRanking
      • battleRanking.getPrivateMercenaryDamage
    """

    async def get(
        self,
        data_type: BattleRankingDataType | str,
        type: BattleRankingEntityType | str,
        side: BattleRankingSide | str,
        *,
        battle_id: str | None = None,
        round_id: str | None = None,
        war_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> list[BattleRankingEntry]:
        """
        Get battle rankings.

        Args:
            data_type:  What to rank by — damage, points, or money.
            type:       Entity type — user, country, or mu.
            side:       Which side — attacker or defender.
            battle_id:  Optional filter by battle.
            round_id:   Optional filter by round.
            war_id:     Optional filter by war.
            limit:      Max rows to return (server default when omitted).
            cursor:     ``next_cursor`` of a previous page.
        """
        raw = await self._get(
            "battleRanking.getRanking",
            dataType=data_type,
            type=type,
            side=side,
            battleId=battle_id,
            roundId=round_id,
            warId=war_id,
            limit=limit,
            cursor=cursor,
        )
        if isinstance(raw, list):
            return [BattleRankingEntry.model_validate(r) for r in raw]
        if isinstance(raw, dict):
            raw_items = raw.get("items", raw.get("data", []))
            items = raw_items if isinstance(raw_items, list) else []
        else:
            items = []
        return [BattleRankingEntry.model_validate(r) for r in items]

    async def get_private_mercenary_damage(
        self,
        battle_id: str,
        *,
        round_id: str | None = None,
    ) -> PrivateMercenaryDamage:
        """
        Get the private mercenary damage per side of a battle.

        Args:
            battle_id: The battle.
            round_id:  Sum one round only.
        """
        raw = await self._get(
            "battleRanking.getPrivateMercenaryDamage",
            battleId=battle_id,
            roundId=round_id,
        )
        return PrivateMercenaryDamage.model_validate(raw)
