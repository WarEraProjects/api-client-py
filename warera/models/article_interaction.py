from __future__ import annotations

from .common import WareraModel


class ArticleInteraction(WareraModel):
    """One like, dislike, tip or gem tip on an article: who and when."""

    user_id: str | None = None
    created_at: str | None = None
