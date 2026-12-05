from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class MercenaryContractAuctionBid(WareraModel):
    bid_at: str | None = None
    mu: str | None = None
    payout: float | None = None
    per_k: float | None = None
    user: str | None = None


class MercenaryContractAuction(WareraModel):
    # Every field is optional: the API dropped ``round``/``roundNumber`` in v0.17 and a
    # required field turned that into a ValidationError for every page.
    v: int | None = Field(default=None, alias="__v")
    battle: str | None = None
    bids: list[MercenaryContractAuctionBid] = Field(default_factory=list)
    budget: float | None = None
    country: str | None = None
    created_at: str | None = None
    created_by: str | None = None
    current_payout: float | None = None
    current_per_k: float | None = None
    current_winner: str | None = None
    current_winner_user: str | None = None
    duration: int | None = None
    expires_at: str | None = None
    for_country: str | None = None
    for_country_side: str | None = None
    initial_per_k: float | None = None
    minimum_damage: float | None = None
    professionals_only: bool | None = None
    round: str | None = None
    round_number: int | None = None
    status: str | None = None
    updated_at: str | None = None


class MercenaryContractAuctionBidEligibility(WareraModel):
    """Whether an MU may bid on one auction."""

    blocked_reason: str | None = None
    """Why the MU cannot bid (e.g. ``"ally"``, ``"pact"``); ``None`` when it can."""
