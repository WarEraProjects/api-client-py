"""Giveaway resource — wraps giveaway.getManyPaginated."""

from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.common import CursorPage
from ..models.giveaway import Giveaway
from ._base import BaseResource


class GiveawayResource(BaseResource):
    """
    Endpoints:
      • giveaway.getManyPaginated  (cursor-paginated)
    """

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[Giveaway]: ...

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Giveaway]: ...

    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Giveaway] | AsyncIterator[Giveaway]:
        """Get giveaways, newest first (cursor-paginated; ``limit`` 1-100)."""
        if auto_items:
            return self._auto_items(
                self.get_paginated,
                max_pages=max_pages,
                cursor_end=cursor_end,
                limit=limit,
                cursor=cursor,
            )

        raw = await self._get(
            "giveaway.getManyPaginated",
            limit=limit,
            cursor=cursor,
        )
        return CursorPage.from_raw(raw, Giveaway)
