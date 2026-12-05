from __future__ import annotations

from typing import Any

from pydantic import AliasChoices, Field

from .common import WareraModel


class BattleOrder(WareraModel):
    """A battle order: where a country or MU asks its fighters to hit, and for which side."""

    battle_id: str | None = Field(
        default=None, validation_alias=AliasChoices("battle", "battleId", "battle_id")
    )
    side: str | None = None
    side_country: str | None = None
    country_id: str | None = Field(
        default=None, validation_alias=AliasChoices("country", "countryId", "country_id")
    )
    user: str | None = None
    mu_id: str | None = Field(default=None, validation_alias=AliasChoices("mu", "muId", "mu_id"))
    mu_name: str | None = None
    text: str | None = None
    priority: str | None = None
    rank: int | None = None
    is_active: bool | None = None
    details: dict[str, Any] | None = None
    created_at: str | None = None
    updated_at: str | None = None
