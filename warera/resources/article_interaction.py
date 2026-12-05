"""Article interaction resource — who liked, disliked or tipped an article."""

from __future__ import annotations

from ..models.article_interaction import ArticleInteraction
from ._base import BaseResource


class ArticleInteractionResource(BaseResource):
    """
    Endpoints:
      • articleInteraction.getArticleLikers
      • articleInteraction.getArticleDislikers
      • articleInteraction.getArticleTippers
      • articleInteraction.getArticleGemTippers

    Each returns the whole list, newest first (the server ignores limit/cursor).
    """

    async def _list(self, procedure: str, article_id: str) -> list[ArticleInteraction]:
        raw = await self._get(procedure, articleId=article_id)
        if isinstance(raw, list):
            return [ArticleInteraction.model_validate(x) for x in raw]
        return []

    async def get_likers(self, article_id: str) -> list[ArticleInteraction]:
        """Get the users who liked an article."""
        return await self._list("articleInteraction.getArticleLikers", article_id)

    async def get_dislikers(self, article_id: str) -> list[ArticleInteraction]:
        """Get the users who disliked an article."""
        return await self._list("articleInteraction.getArticleDislikers", article_id)

    async def get_tippers(self, article_id: str) -> list[ArticleInteraction]:
        """Get the users who tipped an article."""
        return await self._list("articleInteraction.getArticleTippers", article_id)

    async def get_gem_tippers(self, article_id: str) -> list[ArticleInteraction]:
        """Get the users who tipped an article with gems."""
        return await self._list("articleInteraction.getArticleGemTippers", article_id)
