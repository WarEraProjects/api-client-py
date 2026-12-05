"""
Property tests for cursor pagination, run against a simulated server.

The simulated server mirrors the live API (2026-12): items sorted newest-first by
(createdAt, _id); cursors are ``v2.<base64url JSON [{"t":"date","v":iso},{"t":"str","v":id}]>``
pointing at the last item of the previous page; a page has ``nextCursor`` only if more remain.
"""

from __future__ import annotations

import asyncio
import base64
import json
from datetime import datetime, timedelta, timezone
from typing import Any

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from warera._pagination import (
    _parse_cursor_date,
    auto_paginate_items,
    encode_cursor,
    parallel_collect_all,
)
from warera.models.common import CursorPage, WareraModel

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)


class Item(WareraModel):
    created_at: str | None = None


def iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{dt.microsecond // 1000:03d}Z"


def make_dataset(offsets_ms: list[int]) -> list[dict[str, Any]]:
    rows = [
        {"_id": f"{i:024x}", "createdAt": iso(T0 + timedelta(milliseconds=ms))}
        for i, ms in enumerate(offsets_ms)
    ]
    rows.sort(key=lambda r: (r["createdAt"], r["_id"]), reverse=True)
    return rows


def decode(cursor: str) -> tuple[str, str]:
    parts = json.loads(base64.urlsafe_b64decode(cursor[3:] + "=" * (-len(cursor[3:]) % 4)))
    return parts[0]["v"], parts[1]["v"]


class FakeServer:
    def __init__(self, rows: list[dict[str, Any]], page_size: int, jitter: list[int]) -> None:
        self.rows = rows
        self.page_size = page_size
        self.jitter = jitter or [0]
        self.requests = 0

    async def fetch(self, *, cursor: str | None = None, **_: Any) -> CursorPage[Item]:
        self.requests += 1
        # vary scheduling so concurrent chunks interleave differently per example
        for _tick in range(self.jitter[self.requests % len(self.jitter)]):
            await asyncio.sleep(0)
        rows = self.rows
        if cursor:
            if cursor.startswith("v2."):
                key = decode(cursor)
            else:  # legacy "{iso}|{id}"
                d, i = cursor.split("|", 1)
                key = (d, i)
            rows = [r for r in rows if (r["createdAt"], r["_id"]) < key]
        page = rows[: self.page_size]
        more = len(rows) > self.page_size
        raw = {
            "items": page,
            "nextCursor": encode_cursor(page[-1]["createdAt"], page[-1]["_id"]) if more else None,
        }
        return CursorPage.from_raw(raw, Item)


datasets = st.lists(st.integers(0, 10 * 86_400_000), max_size=60)


@settings(max_examples=150, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(offsets=datasets, page_size=st.integers(1, 7), max_pages=st.integers(1, 30))
def test_auto_paginate_yields_each_item_once_in_order(offsets, page_size, max_pages):
    rows = make_dataset(offsets)
    server = FakeServer(rows, page_size, [0])

    async def run() -> list[str]:
        return [i.id async for i in auto_paginate_items(server.fetch, max_pages=max_pages)]

    got = asyncio.run(run())
    expected = [r["_id"] for r in rows][: page_size * max_pages]
    assert got == expected
    assert server.requests <= max_pages


@settings(max_examples=150, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(
    offsets=datasets,
    page_size=st.integers(1, 7),
    cutoff_ms=st.integers(0, 10 * 86_400_000),
)
def test_cursor_end_stops_at_cutoff_and_loses_nothing_newer(offsets, page_size, cutoff_ms):
    rows = make_dataset(offsets)
    server = FakeServer(rows, page_size, [0])
    cutoff = T0 + timedelta(milliseconds=cutoff_ms)

    async def run() -> list[str]:
        return [i.id async for i in auto_paginate_items(server.fetch, cursor_end=cutoff)]

    got = asyncio.run(run())
    newer = [r["_id"] for r in rows if r["createdAt"] >= iso(cutoff)]
    assert got[: len(newer)] == newer, "an item newer than cursor_end was skipped"
    # it may overshoot by at most one page past the cutoff, never scan everything
    assert len(got) <= len(newer) + page_size


@settings(max_examples=120, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(
    offsets=datasets,
    page_size=st.integers(1, 7),
    slice_days=st.sampled_from([0.25, 0.5, 1.0, 3.0]),
    concurrency=st.integers(1, 8),
    jitter=st.lists(st.integers(0, 4), min_size=1, max_size=8),
)
def test_parallel_collect_all_returns_exactly_the_dataset(
    offsets, page_size, slice_days, concurrency, jitter
):
    rows = make_dataset(offsets)
    server = FakeServer(rows, page_size, jitter)
    oldest = T0 - timedelta(days=1)

    async def run() -> list[Any]:
        return await parallel_collect_all(
            server.fetch,
            oldest_date=oldest,
            newest_date=T0 + timedelta(days=10),
            time_slice_days=slice_days,
            concurrency=concurrency,
        )

    got = asyncio.run(run())
    ids = [i.id for i in got]
    assert len(ids) == len(set(ids)), "duplicates returned"
    assert set(ids) == {r["_id"] for r in rows}, "items lost"
    # cost stays proportional to the data: every slice reads its own pages plus at most
    # one overshoot page, instead of each slice scanning the whole dataset
    span_days = (T0 + timedelta(days=10) - oldest).total_seconds() / 86_400
    n_slices = int(span_days / slice_days) + 2
    budget = -(-len(rows) // page_size) + 2 * n_slices
    assert server.requests <= budget, f"{server.requests} requests for {len(rows)} rows"


@settings(max_examples=200, deadline=None)
@given(
    dt=st.datetimes(
        min_value=datetime(2024, 1, 1),
        max_value=datetime(2030, 1, 1),
        timezones=st.just(timezone.utc),
    ),
    oid=st.text("0123456789abcdef", min_size=24, max_size=24),
)
def test_cursor_date_roundtrip(dt, oid):
    dt = dt.replace(microsecond=dt.microsecond // 1000 * 1000)
    assert _parse_cursor_date(encode_cursor(iso(dt), oid)) == dt
    assert _parse_cursor_date(f"{iso(dt)}|{oid}") == dt


@given(n=st.integers(-(10**9), 10**9), oid=st.text("0123456789abcdef", min_size=24, max_size=24))
def test_numeric_cursor_has_no_date(n, oid):
    raw = json.dumps([{"t": "num", "v": n}, {"t": "str", "v": oid}]).encode()
    cursor = "v2." + base64.urlsafe_b64encode(raw).decode().rstrip("=")
    assert _parse_cursor_date(cursor) is None


@given(st.text(max_size=80))
def test_cursor_parser_never_raises(s):
    _parse_cursor_date(s)
    _parse_cursor_date("v2." + s)
