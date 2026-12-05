from __future__ import annotations

from pydantic import AliasChoices, BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from .common import WareraModel


class WorkStats(BaseModel):
    """Daily work statistics for a user, company, or worker+company combination."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        extra="allow",
    )

    daily_date: str | None = Field(
        default=None, validation_alias=AliasChoices("dailyDate", "daily_date")
    )
    total: float | None = None
    wage: float | None = None
    employee_prod: float | None = Field(
        default=None, validation_alias=AliasChoices("employeeProd", "employee_prod")
    )
    self_work: float | None = Field(
        default=None, validation_alias=AliasChoices("selfWork", "self_work")
    )
    automated_engine: float | None = Field(
        default=None, validation_alias=AliasChoices("automatedEngine", "automated_engine")
    )


class EmployeeWorkTool(WareraModel):
    """The tool an employee used during a work shift."""

    code: str | None = None
    skills: dict[str, float] = Field(default_factory=dict)
    state: float | None = None
    max_state: float | None = None


class EmployeeWork(WareraModel):
    """One work shift of an employee."""

    wage: float | None = None
    production: float | None = None
    tool: EmployeeWorkTool | None = None
    found_item_code: str | None = None
    created_at: str | None = None
