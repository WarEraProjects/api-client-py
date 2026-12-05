from __future__ import annotations

from pydantic import Field

from .common import WareraModel
from .league import LeagueReward


class MuLeagueDivisionCounts(WareraModel):
    """Number of MUs per league division this week."""

    year_week: str | None = None
    mus: list[int] = Field(default_factory=list)


class MuLeagueGroup(WareraModel):
    """An MU's weekly league group."""

    group_index: int | None = None
    groups_count: int | None = None
    strength_avg: float | None = None
    members_count: int | None = None
    promote_count: int | None = None
    demote_count: int | None = None


class MuLeagueMe(WareraModel):
    """The requested MU's standing in its league group."""

    rank: int | None = None
    points: float | None = None
    division: int | None = None
    multiplier: float | None = None
    move: str | None = None
    """``"up"``, ``"stay"`` or ``"down"``."""


class MuLeagueRow(WareraModel):
    """One MU's row in a league group, best first."""

    mu: str | None = None
    rank: int | None = None
    points: float | None = None
    seats: int | None = None
    is_eligible: bool | None = None
    pot: LeagueReward | None = None
    division: int | None = None
    move: str | None = None


class MuLeagueShareRewardItems(WareraModel):
    """Cases awarded to a player as part of an MU league reward."""

    case1: int | None = None
    case2: int | None = None


class MuLeagueShareReward(WareraModel):
    """A player's reward from an MU league pot."""

    money: float | None = None
    items: MuLeagueShareRewardItems | None = None


class MuLeagueShare(WareraModel):
    """One player's part of the MU's points and reward."""

    user: str | None = None
    points: float | None = None
    share: float | None = None
    is_member: bool | None = None
    reward: MuLeagueShareReward | None = None


class MuLeague(WareraModel):
    """An MU's weekly league (muLeague.getMuLeague)."""

    year_week: str | None = None
    week_ends_at: str | None = None
    league: MuLeagueGroup | None = None
    """Absent (with ``me``) when the MU is in no league this week."""
    me: MuLeagueMe | None = None
    rows: list[MuLeagueRow] = Field(default_factory=list)
    shares: list[MuLeagueShare] = Field(default_factory=list)
    place_pots: list[LeagueReward | None] = Field(default_factory=list)
