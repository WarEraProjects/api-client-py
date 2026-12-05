"""Base class shared by all resource namespaces."""

from __future__ import annotations

import warnings
from collections.abc import AsyncIterator
from datetime import datetime
from typing import TYPE_CHECKING, Any, TypeVar

if TYPE_CHECKING:
    from .._http import HttpSession
    from .._pagination import PageFetcher

T = TypeVar("T")


class BaseResource:
    def __init__(self, http: HttpSession) -> None:
        self._http = http

    def __str__(self) -> str:
        return f"<{self.__class__.__name__}>"

    async def _get(self, procedure: str, **params: Any) -> Any:
        """
        Call one procedure, stripping None values from params.

        Called with no params at all, the procedure is treated as taking no input and
        none is sent (the server rejects ``{}`` there). Called with params that are all
        None, ``{}`` is sent (object-input procedures reject a missing input).
        """
        if not params:
            return await self._http.get(procedure, None)
        cleaned = {k: v for k, v in params.items() if v is not None}
        return await self._http.get(procedure, cleaned)

    async def _get_swr(self, procedure: str, ttl_seconds: float, **params: Any) -> Any:
        """Call one procedure through the SWR cache (same input rules as :meth:`_get`)."""
        cleaned = {k: v for k, v in params.items() if v is not None} if params else None
        return await self._http.get_swr(procedure, cleaned, ttl_seconds)

    def invalidate_cache(self) -> None:
        """Clear the SWR cache for all resources."""
        self._http._swr_cache.clear()

    def _auto_items(
        self,
        fetch: PageFetcher[T],
        *,
        max_pages: int | float,
        cursor_end: datetime | str | None,
        max_page_size: int = 100,
        page_size_param: str = "limit",
        **params: Any,
    ) -> AsyncIterator[T]:
        """
        Iterate items across pages of a ``get_paginated``-style method.

        ``max_page_size`` is the server's cap for this list (100 for most, 50 for a few).
        ``params`` must be passed explicitly by the caller (never ``locals()``): an
        earlier version forwarded ``locals()`` and leaked unrelated names into the API call.
        """
        from .._pagination import auto_paginate_items

        # Iterating everything: use the largest page the server accepts unless the caller
        # chose a size. Fewer, bigger pages = far fewer round-trips and rate-limit hits.
        if params.get(page_size_param) is None:
            params[page_size_param] = max_page_size
        return auto_paginate_items(fetch, max_pages=max_pages, cursor_end=cursor_end, **params)


class PaginatedResource(BaseResource):
    """A resource exposing a cursor-paginated ``get_paginated`` (or ``get_many``) method."""

    async def collect_all(self, **kwargs: Any) -> list[Any]:
        """Deprecated: fetch all items concurrently. Use ``get_paginated(auto_items=True)``."""
        warnings.warn(
            "`collect_all()` is deprecated. Use `get_paginated(auto_items=True)` directly.",
            DeprecationWarning,
            stacklevel=2,
        )
        from .._pagination import parallel_collect_all

        fetch_fn = getattr(self, "get_paginated", None) or getattr(self, "get_many", None)
        if fetch_fn is None:  # pragma: no cover - guarded by subclass contract
            raise NotImplementedError("Pagination not supported on this resource")

        return await parallel_collect_all(
            fetch_fn,
            oldest_date=kwargs.pop("oldest_date", None),
            time_slice_days=kwargs.pop("time_slice_days", 0.2),
            concurrency=kwargs.pop("concurrency", 500),
            **kwargs,
        )
