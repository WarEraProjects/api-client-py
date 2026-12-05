from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.common import CursorPage
from ..models.party import Party
from ._base import PaginatedResource


class PartyResource(PaginatedResource):
    """
    Endpoints:
      • party.getById
      • party.getManyPaginated  (cursor-paginated)
      • party.getInactiveMemberIds
    """

    async def get(self, party_id: str) -> Party:
        """Get a single political party by ID."""
        raw = await self._get("party.getById", partyId=party_id)
        return Party.model_validate(raw)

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
    ) -> AsyncIterator[Party]: ...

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
    ) -> CursorPage[Party]: ...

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
    ) -> CursorPage[Party] | AsyncIterator[Party]:
        """
        Get political parties (cursor-paginated), optionally filtered by country.

        Args:
            country_id: Filter to parties in this country.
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
            "party.getManyPaginated",
            countryId=country_id,
            limit=limit,
            cursor=cursor,
            direction=direction,
        )
        return CursorPage.from_raw(raw, Party)

    async def get_by_country(self, country_id: str) -> list[Party]:
        """Convenience: fetch all parties in a given country."""
        items = []
        async for item in await self.get_paginated(country_id=country_id, auto_items=True):
            items.append(item)
        return items

    async def get_inactive_member_ids(self, party_id: str) -> list[str]:
        """Get the IDs of party members whose profile is inactive."""
        raw = await self._get("party.getInactiveMemberIds", partyId=party_id)
        if isinstance(raw, list):
            return [str(x) for x in raw]
        return []
