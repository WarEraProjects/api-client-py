from __future__ import annotations

from .common import WareraModel


class Manager(WareraModel):
    """A player hired as a company's manager."""

    user: str | None = None
    company: str | None = None
    employer: str | None = None
    management_level: int | None = None
    production_bonus_percent: float | None = None
    rate_management: float | None = None
    hourly_wage: float | None = None
    max_hourly_wage: float | None = None
    accrued: float | None = None
    unpaid_hours: float | None = None
    total_earned: float | None = None
    is_inactive: bool | None = None
    has_pending_rate_reduction: bool | None = None
    hired_at: str | None = None
    locked_until: str | None = None
    can_end_at: str | None = None
    moved_at: str | None = None
    last_accrued_at: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
