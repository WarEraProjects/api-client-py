from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from .._enums import StateArmyExpenseKind
from ..models.common import CursorPage
from ..models.state_army_expense import StateArmyExpenseEntry, StateArmyExpenseOverview
from ._base import BaseResource


class StateArmyExpenseResource(BaseResource):
    """
    Endpoints:
      • stateArmyExpense.getLedger  (cursor-paginated)
      • stateArmyExpense.getOverview
    """

    @typing.overload
    async def get_ledger(
        self,
        country_id: str,
        *,
        kind: StateArmyExpenseKind | str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[StateArmyExpenseEntry]: ...

    @typing.overload
    async def get_ledger(
        self,
        country_id: str,
        *,
        kind: StateArmyExpenseKind | str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[StateArmyExpenseEntry]: ...

    async def get_ledger(
        self,
        country_id: str,
        *,
        kind: StateArmyExpenseKind | str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[StateArmyExpenseEntry] | AsyncIterator[StateArmyExpenseEntry]:
        """
        Get a country's single military-unit expenses, newest first (cursor-paginated).

        Args:
            kind:  Filter by ``"hqOil"``, ``"contract"``, ``"sponsorLaw"`` or ``"revokeLaw"``.
            limit: Page size, 1 to 100.
        """
        if auto_items:
            return self._auto_items(
                self.get_ledger,
                max_pages=max_pages,
                cursor_end=cursor_end,
                country_id=country_id,
                kind=kind,
                limit=limit,
                cursor=cursor,
            )

        raw = await self._get(
            "stateArmyExpense.getLedger",
            countryId=country_id,
            kind=kind,
            limit=limit,
            cursor=cursor,
        )
        return CursorPage.from_raw(raw, StateArmyExpenseEntry)

    async def get_overview(
        self,
        country_id: str,
        *,
        days: int | None = None,
    ) -> StateArmyExpenseOverview:
        """
        Get a country's spending on its military units, by kind, unit and day.

        Args:
            days: The last 1 to 365 days. Without it totals cover all time and ``by_day`` is empty.
        """
        raw = await self._get("stateArmyExpense.getOverview", countryId=country_id, days=days)
        return StateArmyExpenseOverview.model_validate(raw)
