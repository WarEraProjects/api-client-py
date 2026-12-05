from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class ContributionUser(WareraModel):
    """A populated user document inside a contribution."""

    username: str | None = None
    is_admin: bool | None = None


class Contribution(WareraModel):
    """One resource contribution to a country's unrest or a region's resistance."""

    type: str | None = None
    user: str | ContributionUser | None = None
    """A user id, or a populated user document depending on the endpoint."""
    country: str | None = None
    region: str | None = None
    amount: float | None = None
    resource: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class ContributionPage(WareraModel):
    """A page-number-paginated list of contributions."""

    results: list[Contribution] = Field(default_factory=list)
    count: int | None = None
    limit: int | None = None
    page: int | None = None
    pages: int | None = None
    next_page: int | None = None
