from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import WareraModel


class BattleLootPoolItem(WareraModel):
    item: dict[str, Any] | None = None  # RoundWeapon
    pool: str | None = None
    rank: int | None = None
    round: str | None = None


class BattleLootSummary(WareraModel):
    """Loot one user earned in one battle. All fields optional: the API adds/drops keys."""

    v: int | None = None  # __v
    battle: str | None = None
    user: str | None = None
    hits: int | None = None
    total_dmg: float | None = None
    case1_count: int | None = None
    case2_count: int | None = None
    toolbox_count: int | None = None
    pool_loot: list[BattleLootPoolItem] = Field(default_factory=list)
    total_money_from_bounty: float | None = None
    total_money_from_contract: float | None = None
    created_at: str | None = None
    updated_at: str | None = None
