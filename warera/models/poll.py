from __future__ import annotations

from pydantic import Field

from .common import WareraModel


class PollOption(WareraModel):
    """One answer option of a poll with its vote count."""

    # Options carry a plain numeric ``id`` (not a Mongo ``_id``).
    id: int | None = Field(default=None, alias="id")  # type: ignore[assignment]
    text: str | None = None
    votes: int | None = None


class Poll(WareraModel):
    """A poll attached to an article (poll.getPoll)."""

    author: str | None = None
    article: str | None = None
    question: str | None = None
    options: list[PollOption] = Field(default_factory=list)
    allow_multiple: bool | None = None
    duration_hours: float | None = None
    total_voters: int | None = None
    started_at: str | None = None
    ends_at: str | None = None
    is_ended: bool | None = None
    # The API key owner's option ids; ``None`` without a vote or without a key.
    my_vote: list[int] | None = None
    can_vote: bool | None = None
    cannot_vote_reason: str | None = None
    restricted_country: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class PollVote(WareraModel):
    """One user's vote on a poll (poll.getPollVoters item)."""

    poll: str | None = None
    user: str | None = None
    options: list[int] = Field(default_factory=list)
    created_at: str | None = None
    updated_at: str | None = None
