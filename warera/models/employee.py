from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class EmployeeStats(WareraModel):
    """An employee's three stats (production, luck, responsibility)."""

    production: float | None = None
    luck: float | None = None
    responsibility: float | None = None


class EmployeeTrait(WareraModel):
    """A trait an employee has; ``arg`` is its target (an item code or a stat name)."""

    code: str | None = None
    arg: str | None = None


class EmployeeGainedTrait(EmployeeTrait):
    """A trait gained from a training card."""

    revealed: bool | None = None


class EmployeeTrainingOutcome(WareraModel):
    """What one training card changed."""

    stat: str | None = None
    stat_gain: float | None = None
    wage_expectation: float | None = None
    potential_max: int | None = None
    gained: list[EmployeeGainedTrait] = Field(default_factory=list)
    lost: list[str] = Field(default_factory=list)


class EmployeeTrainingHistoryEntry(WareraModel):
    """One picked training card; which fields appear depends on the card."""

    card: str | None = None
    rarity: str | None = None
    delta: float | None = None
    stat: str | None = None
    trait: str | None = None
    trait_to: str | None = None
    trait_to2: str | None = None
    outcome: EmployeeTrainingOutcome | None = None
    picked_at: str | None = None


class EmployeeEstimate(WareraModel):
    """Hourly production points and wage of one employee."""

    production: float | None = None
    wage: float | None = None
    item_code: str | None = None


class EmployeeStatContribution(WareraModel):
    """One term of a stat breakdown; ``percent`` is true when ``delta`` is a percentage."""

    code: str | None = None
    delta: float | None = None
    percent: bool | None = None


class EmployeeStatBreakdown(WareraModel):
    """How one stat's total is built."""

    base: float | None = None
    trained: float | None = None
    contributions: list[EmployeeStatContribution] = Field(default_factory=list)
    total: float | None = None


class EmployeeHappinessContribution(WareraModel):
    """One term of an employee's happiness."""

    reason: str | None = None
    delta: float | None = None
    code: str | None = None
    event_code: str | None = None
    until: str | None = None


class EmployeeHappinessBreakdown(WareraModel):
    """How an employee's happiness and quit chance are built."""

    base: float | None = None
    contributions: list[EmployeeHappinessContribution] = Field(default_factory=list)
    mitigated: float | None = None
    value: float | None = None
    quit_chance: float | None = None


class EmployeeProductionBonusContribution(WareraModel):
    """One source of an employee's production bonus (percent)."""

    source: str | None = None
    percent: float | None = None
    event_code: str | None = None
    until: str | None = None


class EmployeeProductionBonus(WareraModel):
    """An employee's total production bonus (percent) and its sources."""

    total: float | None = None
    contributions: list[EmployeeProductionBonusContribution] = Field(default_factory=list)


class EmployeeEventModifier(WareraModel):
    """A temporary effect from an employee event (happiness, production or away)."""

    code: str | None = None
    kind: str | None = None
    delta: float | None = None
    until: str | None = None


class EmployeeCharmLuck(WareraModel):
    """A temporary luck bonus."""

    amount: float | None = None
    until: str | None = None


class EmployeeToolStatus(WareraModel):
    """State of the tool an employee has equipped."""

    rolled_percent: float | None = None
    bonus_percent: float | None = None
    is_usable: bool | None = None
    is_broken: bool | None = None


class EmployeeToolItem(WareraModel):
    """The item document of an employee's equipped tool."""

    owner: str | None = None
    code: str | None = None
    skills: dict[str, float] = Field(default_factory=dict)
    state: float | None = None
    max_state: float | None = None
    employee: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class Employee(WareraModel):
    """An NPC employee working in a player's company."""

    owner: str | None = None
    company: str | None = None
    name: str | None = None
    gender: str | None = None
    age: int | None = None
    retire_in_days: int | None = None
    last_aged_day: str | None = None
    nationality: str | None = None
    base: EmployeeStats | None = None
    trained: EmployeeStats | None = None
    traits: list[EmployeeTrait] = Field(default_factory=list)
    potential: int | None = None
    potential_max: int | None = None
    wage: float | None = None
    wage_expectation: float | None = None
    wage_negotiated: float | None = None
    estimate: EmployeeEstimate | None = None
    breakdown: dict[str, EmployeeStatBreakdown] = Field(default_factory=dict)
    happiness_breakdown: EmployeeHappinessBreakdown | None = None
    production_bonus: EmployeeProductionBonus | None = None
    trainings_per_day: int | None = None
    trainings_today: int | None = None
    last_trained_at: str | None = None
    training_history: list[EmployeeTrainingHistoryEntry] = Field(default_factory=list)
    trainer_sessions_used: int | None = None
    trainer_sessions_used_at: str | None = None
    specializations: dict[str, float] = Field(default_factory=dict)
    last_specialized_day: str | None = None
    company_disabled: bool | None = None
    last_moved_at: str | None = None
    last_event_at: str | None = None
    event_modifiers: list[EmployeeEventModifier] = Field(default_factory=list)
    charm_luck: EmployeeCharmLuck | None = None
    care_boosts: list[str] = Field(default_factory=list)
    coworker_fired_ats: list[str] = Field(default_factory=list)
    tool: str | None = None
    tool_status: EmployeeToolStatus | None = None
    tool_item: EmployeeToolItem | None = None
    created_at: str | None = None
    updated_at: str | None = None


class EmployeeCompanyHourly(WareraModel):
    """A company's hourly employee totals (production points, wages, manager cost)."""

    item_code: str | None = None
    production: float | None = None
    toolboxes: float | None = None
    wage_cost: float | None = None
    manager_cost: float | None = None
    cap: int | None = None
    engine_multiplier: float | None = None


class EmployeeCompanyRoster(WareraModel):
    """A company's employees plus hourly totals (``company_id`` is set by getCompanyRosters)."""

    company_id: str | None = None
    employees: list[Employee] = Field(default_factory=list)
    hourly: EmployeeCompanyHourly | None = None


class EmployeeWorkforceSummary(WareraModel):
    """The API key owner's headcount and hourly totals."""

    employee_count: int | None = None
    trainable_count: int | None = None
    manager_count: int | None = None
    found_toolboxes: int | None = None
    production: float | None = None
    production_by_item: dict[str, float] = Field(default_factory=dict)
    toolboxes_per_hour: float | None = None
    wage_cost: float | None = None
    manager_cost: float | None = None
