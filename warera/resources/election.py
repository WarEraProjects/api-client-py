from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.common import CursorPage
from ..models.election import Election
from ._base import PaginatedResource


class ElectionResource(PaginatedResource):
    """
    Endpoints:
      • election.getElections  (cursor-paginated)
      • election.getElection
    """

    @typing.overload
    async def get_paginated(
        self,
        *,
        country_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        direction: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[Election]: ...

    @typing.overload
    async def get_paginated(
        self,
        *,
        country_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        direction: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Election]: ...

    async def get_paginated(
        self,
        *,
        country_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        direction: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Election] | AsyncIterator[Election]:
        """
        Get elections (cursor-paginated), optionally filtered by country.

        Args:
            country_id: Filter to elections in this country.
            direction:  ``"forward"`` (default) or ``"backward"`` pagination.
        """
        if auto_items:
            return self._auto_items(
                self.get_paginated,
                max_pages=max_pages,
                cursor_end=cursor_end,
                country_id=country_id,
                limit=limit,
                cursor=cursor,
                direction=direction,
            )

        raw = await self._get(
            "election.getElections",
            countryId=country_id,
            limit=limit,
            cursor=cursor,
            direction=direction,
        )
        return CursorPage.from_raw(raw, Election)

    async def get_by_country(self, country_id: str) -> list[Election]:
        """Convenience: fetch all elections in a given country."""
        items = []
        async for item in await self.get_paginated(country_id=country_id, auto_items=True):
            items.append(item)
        return items

    async def get(self, election_id: str) -> Election:
        """Get a single election by ID."""
        raw = await self._get("election.getElection", electionId=election_id)
        return Election.model_validate(raw)
