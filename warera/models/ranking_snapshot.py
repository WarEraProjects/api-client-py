from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class RecentRanks(WareraModel):
    """An entity's rank in every ranking over the last days (rankingSnapshot.getEntityRecentRanks)."""

    days: list[str] = Field(default_factory=list)
    """Days as ``YYYY-MM-DD``, oldest first."""
    ranks: dict[str, list[int | None]] = Field(default_factory=dict)
    """Ranking type -> one rank per day of ``days`` (``None`` for a day without one)."""


class RankingSnapshotDay(WareraModel):
    """An entity's place in one daily ranking snapshot."""

    day: str | None = None
    rank: int | None = None
    value: float | None = None
    count: int | None = None
    """Entries in the ranking that day."""
