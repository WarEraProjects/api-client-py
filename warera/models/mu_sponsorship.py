from __future__ import annotations

from typing import Any

from pydantic import Field

from .common import CursorPage, WareraModel


class MuSponsorship(WareraModel):
    """A country's sponsorship of a military unit, offered through a law."""

    country: str | None = None
    mu: str | None = None
    law: str | None = None
    status: str | None = None
    """``"offered"`` or ``"active"`` (ended sponsorships are unverified)."""
    offered_at: str | None = None
    offer_expires_at: str | None = None
    accepted_at: str | None = None
    accepted_by: str | None = None
    kicked_users: list[str] = Field(default_factory=list)
    live: bool | None = None
    created_at: str | None = None
    updated_at: str | None = None


class SponsoredMu(WareraModel):
    """Summary of an MU referred to by a sponsorship list."""

    name: str | None = None
    members_count: int | None = None
    hq_level: int | None = None


class SponsorableMu(WareraModel):
    """An MU the country could sponsor."""

    name: str | None = None
    members_count: int | None = None


class MuSponsorshipsByCountry(WareraModel):
    """A country's active, offered and past sponsorships (muSponsorship.getByCountry)."""

    active: list[MuSponsorship] = Field(default_factory=list)
    offered: list[MuSponsorship] = Field(default_factory=list)
    past: list[MuSponsorship] = Field(default_factory=list)
    mus: dict[str, SponsoredMu] = Field(default_factory=dict)
    """Keyed by MU id."""


class MuSponsorshipPage(CursorPage[MuSponsorship]):
    """A page of active sponsorships plus the page's MUs keyed by MU id."""

    mus: dict[str, SponsoredMu] = Field(default_factory=dict)

    @classmethod
    def from_response(cls, raw: Any) -> MuSponsorshipPage:
        """Parse a ``{items, mus, nextCursor}`` response."""
        page = cls.from_raw(raw, MuSponsorship)
        raw_mus = raw.get("mus") if isinstance(raw, dict) else None
        if isinstance(raw_mus, dict):
            page.mus = {k: SponsoredMu.model_validate(v) for k, v in raw_mus.items()}
        return page
