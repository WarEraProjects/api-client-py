from __future__ import annotations

from ..models.work_stats import EmployeeWork, WorkStats
from ._base import BaseResource


class WorkResource(BaseResource):
    """
    Endpoints:
      • work.getStatsByUserId
      • work.getStatsByCompany
      • work.getLastByEmployee
      • work.getStatsByEmployee
    """

    async def get_stats_by_user(
        self,
        user_id: str,
        *,
        days: int = 30,
        timezone: str = "UTC",
    ) -> list[WorkStats]:
        """
        Get daily work statistics for all companies owned by a user.

        Args:
            user_id:  The user whose work stats to retrieve.
            days:     Number of past days to include (default 30).
            timezone: IANA timezone string for grouping daily buckets (e.g. ``"Europe/Paris"``).

        Returns:
            A list of :class:`~warera.models.WorkStats` items, one per day.
        """
        raw = await self._get(
            "work.getStatsByUserId",
            userId=user_id,
            days=days,
            timezone=timezone,
        )
        return self._parse_stats_list(raw)

    async def get_stats_by_company(
        self,
        company_id: str,
        *,
        days: int = 30,
        timezone: str = "UTC",
    ) -> list[WorkStats]:
        """
        Get daily work statistics for a specific company.

        Args:
            company_id: The company to query.
            days:       Number of past days to include (default 30).
            timezone:   IANA timezone string for grouping daily buckets.

        Returns:
            A list of :class:`~warera.models.WorkStats` items, one per day.
        """
        raw = await self._get(
            "work.getStatsByCompany",
            companyId=company_id,
            days=days,
            timezone=timezone,
        )
        return self._parse_stats_list(raw)

    async def get_last_by_employee(
        self, employee_id: str, *, limit: int | None = None
    ) -> list[EmployeeWork]:
        """
        Get an employee's latest work shifts, newest first (``[]`` for an unknown id).

        Args:
            employee_id: The employee's id (not a user id).
            limit:       Number of shifts, 1 to 50 (the server uses 20 without it).
        """
        raw = await self._get("work.getLastByEmployee", employeeId=employee_id, limit=limit)
        if isinstance(raw, list):
            return [EmployeeWork.model_validate(x) for x in raw if isinstance(x, dict)]
        return []

    async def get_stats_by_employee(
        self, employee_id: str, *, days: int | None = None
    ) -> list[WorkStats]:
        """
        Get an employee's work per day, oldest first, with zeros on days without work.

        Args:
            employee_id: The employee's id (not a user id).
            days:        Days back to include, 1 to 60 (the server uses 30 without it).
        """
        raw = await self._get("work.getStatsByEmployee", employeeId=employee_id, days=days)
        return self._parse_stats_list(raw)

    @staticmethod
    def _parse_stats_list(raw: object) -> list[WorkStats]:
        if isinstance(raw, list):
            return [WorkStats.model_validate(item) for item in raw]
        if isinstance(raw, dict):
            items = raw.get("items", raw.get("data", []))
            return [
                WorkStats.model_validate(item)
                for item in (items if isinstance(items, list) else [])
            ]
        return []
