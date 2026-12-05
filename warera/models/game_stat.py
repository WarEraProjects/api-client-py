from __future__ import annotations

from .common import WareraModel


class GameStatHolderCount(WareraModel):
    """How many users reached a badge or milestone tier, and their share in percent."""

    count: int | None = None
    percent: float | None = None
