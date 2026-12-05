from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class GiftedSkin(WareraModel):
    """A gifted skin: ``key`` names the skin, ``slot`` the equipment slot."""

    key: str | None = None
    slot: str | None = None


class SkinGift(WareraModel):
    """One skin gift: ``buyer`` paid, ``gifted_to`` received (both user ids)."""

    created_at: str | None = None
    buyer: str | None = None
    gifted_to: str | None = None
    skins: list[GiftedSkin] = Field(default_factory=list)
