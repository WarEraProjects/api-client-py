from __future__ import annotations

from pydantic import AliasChoices, Field

from .common import CursorPage, WareraModel


class RankingEntry(WareraModel):
    rank: int | None = None
    entity_id: str | None = Field(
        default=None,
        validation_alias=AliasChoices("user", "country", "mu", "entityId", "entity_id"),
    )
    name: str | None = None
    country_id: str | None = Field(
        default=None, validation_alias=AliasChoices("country", "countryId", "country_id")
    )
    value: float | None = None
    tier: str | None = None
    type: str | None = None
    user: str | None = None
    mu: str | None = None
    image: str | None = None


class RankingInfo(WareraModel):
    """Leaderboard metadata: tier thresholds, entry count and last refresh."""

    type: str | None = None
    tier_values: dict[str, float] | None = None
    count: int | None = None
    updated_at: str | None = None


class RankingPage(CursorPage[RankingEntry]):
    """One page of ``ranking.getRankingPage``, with the leaderboard metadata."""

    ranking: RankingInfo | None = None
