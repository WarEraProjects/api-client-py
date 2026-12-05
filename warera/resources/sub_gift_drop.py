"""Sub gift drop resource — gem / supporter-plan drops joined from articles."""

from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.common import CursorPage
from ..models.sub_gift_drop import SubGiftDropEntrant, SubGiftDropView
from ._base import BaseResource


class SubGiftDropResource(BaseResource):
    """
    Endpoints:
      • subGiftDrop.getView
      • subGiftDrop.getEntrants  (cursor-paginated)
    """

    async def get_view(self, drop_id: str) -> SubGiftDropView:
        """Get a sub gift drop by ID (prize, entrant count, winners once drawn)."""
        raw = await self._get("subGiftDrop.getView", dropId=drop_id)
        return SubGiftDropView.model_validate(raw)

    @typing.overload
    async def get_entrants(
        self,
        drop_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[SubGiftDropEntrant]: ...

    @typing.overload
    async def get_entrants(
        self,
        drop_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[SubGiftDropEntrant]: ...

    async def get_entrants(
        self,
        drop_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[SubGiftDropEntrant] | AsyncIterator[SubGiftDropEntrant]:
        """Get the entrants of a sub gift drop (cursor-paginated, newest first)."""
        if auto_items:
            return self._auto_items(
                self.get_entrants,
                max_pages=max_pages,
                cursor_end=cursor_end,
                drop_id=drop_id,
                limit=limit,
                cursor=cursor,
            )

        raw = await self._get(
            "subGiftDrop.getEntrants",
            dropId=drop_id,
            limit=limit,
            cursor=cursor,
        )
        return CursorPage.from_raw(raw, SubGiftDropEntrant)
