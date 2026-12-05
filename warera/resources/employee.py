from __future__ import annotations

from typing import Any

from ..models.employee import (
    Employee,
    EmployeeCompanyHourly,
    EmployeeCompanyRoster,
    EmployeeWorkforceSummary,
)
from ._base import BaseResource


def _employees(raw: Any) -> list[Employee]:
    if isinstance(raw, list):
        return [Employee.model_validate(x) for x in raw if isinstance(x, dict)]
    return []


class EmployeeResource(BaseResource):
    """
    NPC employees working in player companies. All procedures need an API key.

    Endpoints:
      • employee.getById
      • employee.getCompanyEmployees
      • employee.getCompanyEstimate
      • employee.getCompanyRoster
      • employee.getCompanyRosters
      • employee.getManagerPointValue
      • employee.getMyEmployees
      • employee.getMyWorkforceSummary
    """

    async def get(self, employee_id: str) -> Employee | None:
        """Get one employee by its employee id (not a user id); ``None`` for an unknown id."""
        raw = await self._get("employee.getById", employeeId=employee_id)
        if raw is None:
            return None
        return Employee.model_validate(raw)

    async def get_company_employees(self, company_id: str) -> list[Employee]:
        """Get every employee of a company."""
        raw = await self._get("employee.getCompanyEmployees", companyId=company_id)
        return _employees(raw)

    async def get_company_estimate(self, company_id: str) -> EmployeeCompanyHourly:
        """Get a company's hourly employee totals (the roster's ``hourly`` block)."""
        raw = await self._get("employee.getCompanyEstimate", companyId=company_id)
        return EmployeeCompanyHourly.model_validate(raw)

    async def get_company_roster(self, company_id: str) -> EmployeeCompanyRoster:
        """Get a company's employees together with its hourly totals."""
        raw = await self._get("employee.getCompanyRoster", companyId=company_id)
        return EmployeeCompanyRoster.model_validate(raw)

    async def get_company_rosters(self, company_ids: list[str]) -> list[EmployeeCompanyRoster]:
        """Get the rosters of several companies in one call (each carries ``company_id``)."""
        raw = await self._get("employee.getCompanyRosters", companyIds=company_ids)
        if isinstance(raw, list):
            return [EmployeeCompanyRoster.model_validate(x) for x in raw if isinstance(x, dict)]
        return []

    async def get_manager_point_value(self, company_id: str) -> float:
        """Get the production points per hour one more manager Management point would add."""
        raw = await self._get("employee.getManagerPointValue", companyId=company_id)
        if isinstance(raw, dict):
            raw = raw.get("productionPerPoint")
        if raw is None:
            return 0.0
        return float(raw)

    async def get_mine(self) -> list[Employee]:
        """Get every employee the API key's owner has, across all of their companies."""
        raw = await self._get("employee.getMyEmployees")
        return _employees(raw)

    async def get_my_workforce_summary(self) -> EmployeeWorkforceSummary:
        """Get the API key owner's headcount and hourly totals."""
        raw = await self._get("employee.getMyWorkforceSummary")
        return EmployeeWorkforceSummary.model_validate(raw)
