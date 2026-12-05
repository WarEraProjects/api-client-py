from __future__ import annotations

from ..models.round_ import Hit, Round
from ._base import BaseResource


class RoundResource(BaseResource):
    """
    Endpoints:
      • round.getById
      • round.getLastHits
    """

    async def get(self, round_id: str) -> Round:
        """Get a battle round by ID."""
        raw = await self._get("round.getById", roundId=round_id)
        return Round.model_validate(raw)

    async def get_last_hits(self, round_id: str) -> list[Hit]:
        """
        Get the most recent hits in a battle round, newest first.

        The API groups hits by side (``{attacker: [...], defender: [...]}``); they are
        merged here and each :class:`Hit` carries its ``side``.
        """
        raw = await self._get("round.getLastHits", roundId=round_id)
        if isinstance(raw, list):  # legacy flat shape
            return [Hit.model_validate(h) for h in raw]
        hits: list[Hit] = []
        if isinstance(raw, dict):
            for side in ("attacker", "defender"):
                for h in raw.get(side) or []:
                    if isinstance(h, dict):
                        hits.append(Hit.model_validate({**h, "side": side}))
        hits.sort(key=lambda h: h.hit_at or "", reverse=True)
        return hits

    async def get_many(self, round_ids: list[str]) -> list[Round | None]:
        """Fetch multiple rounds by ID concurrently using the auto-batcher."""
        import asyncio

        futs = [self.get(rid) for rid in round_ids]
        results = await asyncio.gather(*futs, return_exceptions=True)
        return [r if not isinstance(r, BaseException) else None for r in results]
