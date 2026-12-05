from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class CountrySwornEnemy(WareraModel):
    """A country's sworn enemy and the bonus it gives."""

    enemy: str | None = None
    bonus_percent: float | None = None
    damages_dealt: float | None = None


class CountryDefensivePact(WareraModel):
    """A defensive pact partner and the bonus it gives."""

    partner: str | None = None
    bonus_percent: float | None = None
    damages_dealt: float | None = None


class CountryDiplomacy(WareraModel):
    """A country's sworn enemy and defensive pacts."""

    sworn_enemy: CountrySwornEnemy | None = None
    defensive_pacts: list[CountryDefensivePact] = Field(default_factory=list)
