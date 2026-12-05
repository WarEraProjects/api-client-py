from __future__ import annotations

import typing
from collections.abc import AsyncIterator

from .._enums import ArticleType
from ..models.article import Article, ArticleLite
from ..models.common import CursorPage
from ._base import PaginatedResource


class ArticleResource(PaginatedResource):
    """
    Endpoints:
      • article.getArticleById
      • article.getArticleLiteById
      • article.getArticlesPaginated  (cursor-paginated)
      • article.getPinnedArticles
      • article.getWelcomeArticleByCountryId
    """

    async def get(self, article_id: str) -> Article:
        """Get a full article by ID (includes content body)."""
        raw = await self._get("article.getArticleById", articleId=article_id)
        return Article.model_validate(raw)

    async def get_lite(self, article_id: str) -> ArticleLite:
        """Get a lightweight article by ID (metadata only, no content body)."""
        raw = await self._get("article.getArticleLiteById", articleId=article_id)
        return ArticleLite.model_validate(raw)

    @typing.overload
    async def get_paginated(
        self,
        type: ArticleType | str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        user_id: str | None = None,
        categories: list[str] | None = None,
        languages: list[str] | None = None,
        positive_score_only: bool | None = None,
        auto_items: typing.Literal[True],
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> AsyncIterator[ArticleLite]: ...

    @typing.overload
    async def get_paginated(
        self,
        type: ArticleType | str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        user_id: str | None = None,
        categories: list[str] | None = None,
        languages: list[str] | None = None,
        positive_score_only: bool | None = None,
        auto_items: typing.Literal[False] = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[ArticleLite]: ...

    async def get_paginated(
        self,
        type: ArticleType | str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        user_id: str | None = None,
        categories: list[str] | None = None,
        languages: list[str] | None = None,
        positive_score_only: bool | None = None,
        auto_items: bool = False,
        max_pages: int | float = float("inf"),
        cursor_end: str | None = None,
    ) -> CursorPage[ArticleLite] | AsyncIterator[ArticleLite]:
        """
        Get articles (cursor-paginated).

        Args:
            type:               Article feed type (daily, weekly, top, my, subscriptions, last).
            user_id:            Filter to articles by a specific author.
            categories:         Filter by category list.
            languages:          Filter by language codes (e.g. ["en", "ro"]).
            positive_score_only: When True, exclude downvoted articles.
            auto_items:         If True, returns an AsyncIterator of individual items.
            max_pages:          Maximum number of pages to fetch when auto-paginating.
            cursor_end:         Date string. Auto-pagination stops when cursor date is older than this.
        """
        if auto_items:
            return self._auto_items(
                self.get_paginated,
                max_pages=max_pages,
                cursor_end=cursor_end,
                type=type,
                limit=limit,
                cursor=cursor,
                user_id=user_id,
                categories=categories,
                languages=languages,
                positive_score_only=positive_score_only,
            )

        raw = await self._get(
            "article.getArticlesPaginated",
            type=type,
            limit=limit,
            cursor=cursor,
            userId=user_id,
            categories=categories,
            languages=languages,
            positiveScoreOnly=positive_score_only,
        )
        return CursorPage.from_raw(raw, ArticleLite)

    async def get_pinned(self) -> list[ArticleLite]:
        """Get the articles pinned right now (each carries ``pinned_until``)."""
        raw = await self._get("article.getPinnedArticles")
        if isinstance(raw, list):
            return [ArticleLite.model_validate(x) for x in raw]
        return []

    async def get_welcome_by_country(self, country_id: str) -> Article | None:
        """Get a country's welcome article, or ``None`` if it has none."""
        raw = await self._get("article.getWelcomeArticleByCountryId", countryId=country_id)
        if raw is None:
            return None
        return Article.model_validate(raw)
