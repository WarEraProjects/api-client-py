"""Poll resource — wraps poll.getPoll and poll.getPollVoters."""

from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.common import CursorPage
from ..models.poll import Poll, PollVote
from ._base import BaseResource


class PollResource(BaseResource):
    """
    Endpoints:
      • poll.getPoll
      • poll.getPollVoters  (cursor-paginated)
    """

    async def get(self, poll_id: str) -> Poll:
        """Get a poll (question, options with vote counts, timing) by ID."""
        raw = await self._get("poll.getPoll", pollId=poll_id)
        return Poll.model_validate(raw)

    @typing.overload
    async def get_voters(
        self,
        poll_id: str,
        option_id: int,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[PollVote]: ...

    @typing.overload
    async def get_voters(
        self,
        poll_id: str,
        option_id: int,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[PollVote]: ...

    async def get_voters(
        self,
        poll_id: str,
        option_id: int,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[PollVote] | AsyncIterator[PollVote]:
        """
        Get the votes cast for one option of a poll (cursor-paginated, newest first).

        Each vote lists every option the user picked, not only ``option_id``.
        """
        if auto_items:
            return self._auto_items(
                self.get_voters,
                max_pages=max_pages,
                cursor_end=cursor_end,
                poll_id=poll_id,
                option_id=option_id,
                limit=limit,
                cursor=cursor,
            )

        raw = await self._get(
            "poll.getPollVoters",
            pollId=poll_id,
            optionId=option_id,
            limit=limit,
            cursor=cursor,
        )
        return CursorPage.from_raw(raw, PollVote)
