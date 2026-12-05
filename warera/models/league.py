from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class LeagueReward(WareraModel):
    """The reward for one final place of a weekly league."""

    money: float | None = None
    case1: int | None = None
    case2: int | None = None
    has_badge: bool | None = None


class LeagueGroup(WareraModel):
    """A player's weekly league group."""

    kind: str | None = None
    group_index: int | None = None
    members_count: int | None = None
    rating_avg: float | None = None
    level_avg: float | None = None
    multiplier: float | None = None


class LeagueMe(WareraModel):
    """The requested user's standing in their league group."""

    points: float | None = None
    rank: int | None = None


class LeagueRow(WareraModel):
    """One player's row in a league group, best first."""

    user: str | None = None
    rank: int | None = None
    points: float | None = None
    is_eligible: bool | None = None


class UserLeague(WareraModel):
    """A user's weekly league (league.getUserLeague)."""

    year_week: str | None = None
    week_ends_at: str | None = None
    league: LeagueGroup | None = None
    """Absent (with ``me``) when the user is in no league this week."""
    me: LeagueMe | None = None
    rows: list[LeagueRow] = Field(default_factory=list)
    place_rewards: list[LeagueReward | None] = Field(default_factory=list)
    """Reward per final place, first place first; ``None`` for a place without one."""
