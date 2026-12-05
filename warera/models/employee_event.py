from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import WareraModel


class EmployeeEventCastMember(WareraModel):
    """An employee taking part in an event."""

    employee: str | None = None
    name: str | None = None
    gender: str | None = None
    nationality: str | None = None
    company: str | None = None


class EmployeeEventCost(WareraModel):
    """The cost of picking an option (``type`` is e.g. ``money`` or ``energy``)."""

    type: str | None = None
    amount: float | None = None


class EmployeeEventChanceLine(WareraModel):
    """One term of an option's success chance."""

    source: str | None = None
    value: float | None = None
    input: float | None = None
    stat: str | None = None
    trait: str | None = None


class EmployeeEventOption(WareraModel):
    """One choice of an event, with its costs and success chance (percent)."""

    costs: list[EmployeeEventCost] = Field(default_factory=list)
    chance: float | None = None
    lines: list[EmployeeEventChanceLine] = Field(default_factory=list)
    crit_below: float | None = None
    crit_fail_from: float | None = None


class EmployeeEventAppliedEffect(WareraModel):
    """An effect applied to an employee when the event resolved."""

    type: str | None = None
    employee: str | None = None
    delta: float | None = None
    stat: str | None = None
    until: str | None = None
    value: float | None = None


class EmployeeEventOutcome(WareraModel):
    """How a resolved event ended (``option`` indexes ``options``)."""

    option: int | None = None
    band: str | None = None
    auto: bool | None = None
    roll: float | None = None
    applied: list[EmployeeEventAppliedEffect] = Field(default_factory=list)


class EmployeeEvent(WareraModel):
    """A random event involving one or more of a player's employees."""

    owner: str | None = None
    code: str | None = None
    status: str | None = None
    participants: list[str] = Field(default_factory=list)
    cast: list[EmployeeEventCastMember] = Field(default_factory=list)
    params: dict[str, Any] = Field(default_factory=dict)
    options: list[EmployeeEventOption] = Field(default_factory=list)
    default_option: int | None = None
    expires_at: str | None = None
    resolved_at: str | None = None
    outcome: EmployeeEventOutcome | None = None
    created_at: str | None = None
    updated_at: str | None = None
