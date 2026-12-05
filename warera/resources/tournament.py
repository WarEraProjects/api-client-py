from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from ..models.common import CursorPage
from ..models.tournament import Tournament, TournamentTeam
from ._base import BaseResource


class TournamentResource(BaseResource):
    """
    Endpoints:
      • tournament.getLastTournament
      • tournament.getById
      • tournament.getManyPaginated  (cursor-paginated)
      • tournamentTeam.getById
      • tournamentTeam.getByTournamentId
    """

    async def get_last_tournament(self) -> Tournament:
        """Get the latest tournament details."""
        raw = await self._get("tournament.getLastTournament")
        return Tournament.model_validate(raw)

    async def get_team_by_id(self, tournament_team_id: str) -> TournamentTeam:
        """Get a tournament team by its ID."""
        raw = await self._get(
            "tournamentTeam.getById",
            tournamentTeamId=tournament_team_id,
        )
        return TournamentTeam.model_validate(raw)

    async def get_teams_by_tournament(self, tournament_id: str) -> list[TournamentTeam]:
        """Get all teams for a specific tournament."""
        raw = await self._get(
            "tournamentTeam.getByTournamentId",
            tournamentId=tournament_id,
        )
        if isinstance(raw, list):
            return [TournamentTeam.model_validate(item) for item in raw]
        return []

    async def get_by_id(self, tournament_id: str) -> Tournament:
        """Get tournament by ID."""
        res = await self._get("tournament.getById", tournamentId=tournament_id)
        return Tournament.model_validate(res)

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[Tournament]: ...

    @typing.overload
    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Tournament]: ...

    async def get_paginated(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[Tournament] | AsyncIterator[Tournament]:
        """Get tournaments, newest first (cursor-paginated)."""
        if auto_items:
            return self._auto_items(
                self.get_paginated,
                max_pages=max_pages,
                cursor_end=cursor_end,
                limit=limit,
                cursor=cursor,
            )

        raw = await self._get(
            "tournament.getManyPaginated",
            limit=limit,
            cursor=cursor,
        )
        return CursorPage.from_raw(raw, Tournament)
