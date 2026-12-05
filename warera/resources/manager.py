from __future__ import annotations

from ..models.manager import Manager
from ._base import BaseResource


class ManagerResource(BaseResource):
    """
    Players hired as company managers.

    Endpoints:
      • manager.getByCompanyId
    """

    async def get_by_company(self, company_id: str) -> Manager | None:
        """Get a company's hired manager; ``None`` when it has none."""
        raw = await self._get("manager.getByCompanyId", companyId=company_id)
        if raw is None:
            return None
        return Manager.model_validate(raw)
