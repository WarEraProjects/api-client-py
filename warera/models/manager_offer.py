from __future__ import annotations

from .common import WareraModel


class ManagerOffer(WareraModel):
    """An open job offer for a company manager."""

    company: str | None = None
    user: str | None = None
    region: str | None = None
    rate_management: float | None = None
    max_hourly_wage: float | None = None
    min_management: int | None = None
    citizenship: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class ManagerOfferAllowedRange(WareraModel):
    """The ``maxHourlyWage`` range the game allows for a manager offer."""

    min: float | None = None
    max: float | None = None
    average: float | None = None
    source: str | None = None


class ManagerOfferWageStats(WareraModel):
    """Manager wage statistics; ``top_eligible_offer`` is set only when a profile was sent."""

    allowed_range: ManagerOfferAllowedRange | None = None
    top_offer: float | None = None
    top_eligible_offer: float | None = None
