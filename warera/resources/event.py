from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from .._enums import EventType
from ..models.common import CursorPage
from ..models.event import Event
from ._base import PaginatedResource


class EventResource(PaginatedResource):
    """
    Endpoints:
      • event.getEventsPaginated  (cursor-paginated)
    """

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        event_types: list[EventType | str] | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[Event]: ...

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        event_types: list[EventType | str] | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Event]: ...

    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        country_id: str | None = None,
        event_types: list[EventType | str] | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Event] | AsyncIterator[Event]:
        """Get game events, optionally filtered by country and/or event type."""
        if auto_items:
            return self._auto_items(
                self.get_paginated,
                max_pages=max_pages,
                cursor_end=cursor_end,
                limit=limit,
                cursor=cursor,
                country_id=country_id,
                event_types=event_types,
            )

        raw = await self._get(
            "event.getEventsPaginated",
            limit=limit,
            cursor=cursor,
            countryId=country_id,
            eventTypes=event_types,
        )
        return CursorPage.from_raw(raw, Event)
