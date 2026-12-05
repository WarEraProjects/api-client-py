from __future__ import annotations

from typing import Any

from ..models.employee_event import EmployeeEvent
from ._base import BaseResource


def _events(raw: Any) -> list[EmployeeEvent]:
    if isinstance(raw, list):
        return [EmployeeEvent.model_validate(x) for x in raw if isinstance(x, dict)]
    return []


class EmployeeEventResource(BaseResource):
    """
    Random events involving the API key owner's employees. All procedures need an API key.

    Endpoints:
      • employeeEvent.getHistory
      • employeeEvent.getMine
      • employeeEvent.getPendingCount
    """

    async def get_history(self, employee_id: str) -> list[EmployeeEvent]:
        """Get the events of one of the API key owner's employees, newest first."""
        raw = await self._get("employeeEvent.getHistory", employeeId=employee_id)
        return _events(raw)

    async def get_mine(self) -> list[EmployeeEvent]:
        """Get the API key owner's pending events and unseen auto-picked outcomes."""
        raw = await self._get("employeeEvent.getMine")
        return _events(raw)

    async def get_pending_count(self) -> int:
        """Get how many events wait for the API key owner."""
        raw = await self._get("employeeEvent.getPendingCount")
        if raw is None:
            return 0
        return int(raw)
