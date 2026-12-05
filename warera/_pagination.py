from __future__ import annotations

import asyncio
import base64
import contextlib
import json
import os
from collections.abc import AsyncGenerator, Callable, Coroutine
from datetime import datetime, timedelta, timezone
from typing import Any, TypeVar

from .models.common import CursorPage

"""
Pagination helpers for cursor-based WarEra API endpoints.

Provides the `_auto_paginate_pages` engine that powers `auto_items=True` and `collect_all`.
"""


T = TypeVar("T")

# A callable that accepts keyword args including an optional `cursor` and
# returns a coroutine that resolves to a CursorPage[T].
PageFetcher = Callable[..., Coroutine[Any, Any, CursorPage[T]]]


def encode_cursor(created_at: str, item_id: str) -> str:
    """Build a server-format ``v2.`` cursor pointing just past ``(created_at, item_id)``."""
    parts = [{"t": "date", "v": created_at}, {"t": "str", "v": item_id}]
    raw = json.dumps(parts, separators=(",", ":")).encode()
    return "v2." + base64.urlsafe_b64encode(raw).decode().rstrip("=")


def _parse_iso(value: str) -> datetime | None:
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _parse_cursor_date(cursor: str) -> datetime | None:
    """
    Return the sort date a cursor points at, or ``None`` if it is not date-sorted.

    Formats:
      • ``v2.<base64url JSON>``: current server format, a list of ``{"t": type, "v": value}``
        sort keys, e.g. ``[{"t":"date","v":"2026-12-05T03:47:02.410Z"},{"t":"str","v":"<id>"}]``.
        Lists sorted by a number (rankings, donation amounts) have no date.
      • ``{iso_date}|{id}``: legacy format, still accepted by the server.
    """
    if not cursor:
        return None
    if cursor.startswith("v2."):
        body = cursor[3:]
        try:
            parts = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
        except (ValueError, UnicodeDecodeError):
            return None
        if not isinstance(parts, list) or not parts or not isinstance(parts[0], dict):
            return None
        kind, value = parts[0].get("t"), parts[0].get("v")
        if kind in ("date", "str") and isinstance(value, str):
            return _parse_iso(value)
        return None
    if "|" not in cursor:
        return None
    date_str = cursor.split("|", 1)[0]
    # JS Date.toString(): "Wed May 27 2026 05:41:00 GMT+0000 (Coordinated Universal Time)"
    if "GMT" in date_str:
        try:
            dt = datetime.strptime(date_str.split(" GMT")[0], "%a %b %d %Y %H:%M:%S")
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            return None
    return _parse_iso(date_str)


async def _auto_paginate_pages(
    fetch_fn: PageFetcher[T],
    max_pages: int | float = float("inf"),
    cursor_end: datetime | str | None = None,
    **kwargs: Any,
) -> AsyncGenerator[CursorPage[T], None]:
    """
    Async generator that fetches and yields full CursorPages transparently.
    Stops when has_more=False, max_pages is reached, or cursor_end is hit.

    Args:
        fetch_fn:   An async callable returning a CursorPage[T].
        max_pages:  Max number of pages to yield.
        cursor_end: Cutoff date. Stops when the next_cursor is older than this.
        **kwargs:   Extra arguments forwarded to the fetch_fn.
    """
    if isinstance(cursor_end, str):
        cursor_end = cursor_end.replace("Z", "+00:00")
        cursor_end = datetime.fromisoformat(cursor_end)

    # If the user supplied an initial cursor (e.g., from `get_paginated(cursor="foo")`), use it.
    cursor: str | None = kwargs.pop("cursor", None)
    pages_fetched = 0

    while pages_fetched < max_pages:
        page: CursorPage[T] = await fetch_fn(**kwargs, cursor=cursor)
        yield page
        pages_fetched += 1

        if not page.has_more or not page.next_cursor:
            break

        # Check cursor_end cutoff
        if cursor_end is not None:
            c_date = _parse_cursor_date(page.next_cursor)
            # If the cursor date is strictly older than cursor_end, we stop
            if c_date is not None and c_date < cursor_end:
                break

        cursor = page.next_cursor


async def auto_paginate_items(
    fetch_fn: PageFetcher[T],
    max_pages: int | float = float("inf"),
    cursor_end: datetime | str | None = None,
    **kwargs: Any,
) -> AsyncGenerator[T, None]:
    """
    Async generator that fetches pages transparently and yields individual items directly.
    """
    async for page in _auto_paginate_pages(
        fetch_fn, max_pages=max_pages, cursor_end=cursor_end, **kwargs
    ):
        for item in page.items:
            yield item


WARERA_EPOCH = datetime(2025, 1, 1, tzinfo=timezone.utc)
WARERA_MAX_CONCURRENCY = int(os.environ.get("WARERA_MAX_CONCURRENCY", 500))


async def parallel_collect_all(
    fetch_fn: Callable[..., Coroutine[Any, Any, CursorPage[T]]],
    oldest_date: datetime | str | None = None,
    time_slice_days: float = 0.2,
    concurrency: int | None = None,
    newest_date: datetime | None = None,
    **kwargs: Any,
) -> list[T]:
    """
    Fetch a date-sorted paginated list concurrently by splitting it into time slices.

    Slices of ``time_slice_days`` run from ``newest_date`` (default: now) back to
    ``oldest_date``; each slice pages from its own start cursor until it crosses into the
    next slice. Items are de-duplicated by ``id`` and sorted newest first.

    Invariants (property-tested in ``tests/property/test_pagination_props.py``):
      • every item newer than ``oldest_date`` is returned exactly once;
      • request count is about ``pages(data) + 2 × slices``, not ``slices × pages(data)``;
      • a failing slice raises instead of silently returning partial data.
    """
    if oldest_date is None:
        oldest_date = WARERA_EPOCH
    elif isinstance(oldest_date, str):
        oldest_date = datetime.fromisoformat(oldest_date.replace("Z", "+00:00"))

    now = newest_date or datetime.now(timezone.utc)
    chunks: list[tuple[str | None, datetime]] = []
    current_end = now

    while current_end > oldest_date:
        chunk_start = max(oldest_date, current_end - timedelta(days=time_slice_days))
        if current_end == now:
            cursor = None
        else:
            iso_str = current_end.strftime("%Y-%m-%dT%H:%M:%S.") + (
                f"{current_end.microsecond // 1000:03d}Z"
            )
            # "fff…" sorts after every real ObjectId, so items exactly at the slice
            # boundary are included in this slice rather than skipped.
            cursor = encode_cursor(iso_str, "f" * 24)
        chunks.append((cursor, chunk_start))
        current_end = chunk_start

    concurrency = concurrency or WARERA_MAX_CONCURRENCY
    sem = asyncio.Semaphore(concurrency)
    # Index of the newest slice known to reach the end of the data; slices older than
    # it have nothing to fetch. Newer slices must still run to completion.
    end_reached_at = len(chunks)

    async def fetch_chunk(index: int, cur: str | None, cur_end: datetime) -> list[T]:
        nonlocal end_reached_at
        chunk_items: list[T] = []
        async with sem:
            if index > end_reached_at:
                return chunk_items
            async for page in _auto_paginate_pages(
                fetch_fn, cursor=cur, cursor_end=cur_end, **kwargs
            ):
                chunk_items.extend(page.items)
                if not page.has_more:
                    end_reached_at = min(end_reached_at, index)
                    break
        return chunk_items

    # gather() without return_exceptions: the first failure propagates (and the
    # remaining tasks are cancelled by the TaskGroup-like semantics below).
    tasks = [asyncio.create_task(fetch_chunk(i, c, s)) for i, (c, s) in enumerate(chunks)]
    try:
        chunk_results = await asyncio.gather(*tasks)
    except BaseException:
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise

    unique_items: list[T] = []
    seen = set()

    for chunk in chunk_results:
        for item in chunk:
            # Pydantic models usually have .id or fallback to hashing?
            # In this API, almost everything has an ID.
            item_id = getattr(item, "id", None)
            if item_id is None:
                # Can not reliably deduplicate, just append
                unique_items.append(item)
                continue

            if item_id not in seen:
                seen.add(item_id)
                unique_items.append(item)

    # Attempt to sort globally by descending created_at
    with contextlib.suppress(Exception):
        unique_items.sort(
            key=lambda x: getattr(x, "created_at", getattr(x, "createdAt", "")), reverse=True
        )

    return unique_items
