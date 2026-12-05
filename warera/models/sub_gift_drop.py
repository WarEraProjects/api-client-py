from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class SubGiftDropView(WareraModel):
    """A giveaway of gems or supporter plans that players join from an article."""

    drop_id: str | None = None
    dropper_user_id: str | None = None
    article_id: str | None = None
    prize: str | None = None
    count: int | None = None
    gems: float | None = None
    gems_per_winner: float | None = None
    message: str | None = None
    duration_hours: float | None = None
    is_draft: bool | None = None
    ends_at: str | None = None
    entrants_count: int | None = None
    recent_entrant_ids: list[str] = Field(default_factory=list)
    is_drawn: bool | None = None
    winner_user_ids: list[str] = Field(default_factory=list)
    refunded_gems: float | None = None
    has_joined: bool | None = None


class SubGiftDropEntrant(WareraModel):
    """One entrant of a sub gift drop."""

    user: str | None = None
    created_at: str | None = None
