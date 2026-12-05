from __future__ import annotations

from pydantic import AliasChoices, Field

from .common import WareraModel


class GovernmentDates(WareraModel):
    announcement_created_ats: list[str] | None = None


class GovernmentMinister(WareraModel):
    """A minister: the user, their portfolio (``title``) and the rights it grants."""

    user: str | None = None
    title: str | None = None  # e.g. "minOfDefense"
    rights: list[str] = Field(default_factory=list)
    appointed_at: str | None = None
    badge_granted_at: str | None = None


class Government(WareraModel):
    dates: GovernmentDates | None = None
    country: str | None = None
    country_id: str | None = Field(
        default=None, validation_alias=AliasChoices("country", "countryId", "country_id")
    )
    president: str | None = None
    vice_president: str | None = None
    min_of_defense: str | None = None
    min_of_economy: str | None = None
    min_of_foreign_affairs: str | None = None
    # Use default_factory so each Government instance gets its own list.
    # A bare `= []` class-level default would be shared across all instances,
    # which is a classic mutable-default bug even though Pydantic v2 copies it
    # internally — it's still inconsistent with every other list field here
    # and signals the wrong intent to readers.
    congress_members: list[str] = Field(default_factory=list)
    ministers: list[GovernmentMinister] = Field(default_factory=list)

    def has_president(self) -> bool:
        return self.president is not None


class CongressSeat(WareraModel):
    """One seat in a country's congress."""

    user: str | None = None
    party: str | None = None
    has_left_party: bool | None = None
