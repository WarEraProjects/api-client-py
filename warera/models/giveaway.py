from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class Giveaway(WareraModel):
    """A periodic giveaway; ``prize`` maps item codes to quantities."""

    prize: dict[str, float] = Field(default_factory=dict)
    winners_quantity: int | None = None
    participants: list[str] = Field(default_factory=list)
    winners: list[str] = Field(default_factory=list)
    start_at: str | None = None
    end_at: str | None = None
    is_active: bool | None = None
    created_at: str | None = None
    updated_at: str | None = None
