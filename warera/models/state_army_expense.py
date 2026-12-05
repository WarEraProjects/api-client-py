from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class StateArmyExpenseEntry(WareraModel):
    """One state expense on a military unit (``hqOil``, ``contract``, ``sponsorLaw``, ...)."""

    country: str | None = None
    mu: str | None = None
    kind: str | None = None
    item_code: str | None = None
    quantity: float | None = None
    money: float | None = None
    ref_id: str | None = None
    day: str | None = None
    at: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class StateArmyExpenseTotal(WareraModel):
    """Totals for one expense kind (items spent and money spent)."""

    kind: str | None = None
    quantity: float | None = None
    money: float | None = None


class StateArmyExpenseUnitTotal(StateArmyExpenseTotal):
    """Totals for one expense kind on one MU."""

    mu: str | None = None


class StateArmyExpenseDayTotal(StateArmyExpenseTotal):
    """Totals for one expense kind on one day (``YYYY-MM-DD``)."""

    day: str | None = None


class StateArmyExpenseOverview(WareraModel):
    """A country's spending on its military units, by kind, unit and day."""

    by_kind: list[StateArmyExpenseTotal] = Field(default_factory=list)
    by_unit: list[StateArmyExpenseUnitTotal] = Field(default_factory=list)
    by_day: list[StateArmyExpenseDayTotal] = Field(default_factory=list)
    """Empty unless ``days`` was given."""
