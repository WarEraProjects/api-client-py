"""
Property tests over every resource method, discovered by introspection.

Regression class: ``get_paginated(auto_items=True)`` built its API params from
``locals()``, which leaked unrelated names (``auto_paginate_items``) into the call and
raised ``TypeError`` in 13 resources. These properties hold for any combination of
optional arguments, for every paginated method the client has now or gains later.
"""

from __future__ import annotations

import asyncio
import inspect
from typing import Any

import pytest
from hypothesis import assume, given, settings
from hypothesis import strategies as st
from pydantic.alias_generators import to_camel

from tests.contract._harness import make_client
from warera.client import resource_classes

SKIP_PARAMS = {"self", "auto_items", "max_pages", "cursor_end", "cursor"}
PAGE_SIZE_PARAMS = {"limit", "per_page"}


def _auto_items_methods() -> list[tuple[str, str]]:
    out = []
    for attr, cls in resource_classes().items():
        for name, fn in inspect.getmembers(cls, inspect.iscoroutinefunction):
            if not name.startswith("_") and "auto_items" in inspect.signature(fn).parameters:
                out.append((attr, name))
    return sorted(out)


METHODS = _auto_items_methods()


def test_discovered_paginated_methods():
    assert len(METHODS) >= 20, METHODS


@pytest.mark.parametrize(("attr", "method"), METHODS, ids=[f"{a}.{m}" for a, m in METHODS])
@settings(max_examples=25, deadline=None)
@given(data=st.data())
def test_auto_items_forwards_exactly_the_given_params(attr, method, data):
    client, fake = make_client()
    fake.get = _final_page(fake)  # one empty, final page
    fn = getattr(getattr(client, attr), method)
    sig = inspect.signature(fn)
    kwargs: dict[str, Any] = {}
    expected: dict[str, Any] = {}
    for p in sig.parameters.values():
        if p.name in SKIP_PARAMS:
            continue
        required = p.default is inspect.Parameter.empty
        if required or data.draw(st.booleans(), label=p.name):
            value: Any = (
                data.draw(st.integers(1, 50), label=p.name)
                if p.name in PAGE_SIZE_PARAMS
                else data.draw(st.text("abcdef0123456789", min_size=1, max_size=8), label=p.name)
            )
            kwargs[p.name] = value
            expected[to_camel(p.name)] = value

    async def run() -> None:
        async for _ in await fn(auto_items=True, **kwargs):
            pass

    try:
        asyncio.run(run())
    except ValueError:
        # documented precondition (e.g. upgrade_construction.list needs a region or country)
        assert not fake.calls, "raised ValueError after calling the API"
        assume(False)
    assert len(fake.calls) == 1
    _, sent = fake.calls[0]
    sent = {k: v for k, v in (sent or {}).items() if v is not None}
    page_key = next((to_camel(n) for n in PAGE_SIZE_PARAMS if n in sig.parameters), None)
    if page_key and page_key not in expected:
        # no size given: the largest page the server allows is used
        assert sent.pop(page_key) in (50, 100)
    assert sent == expected


def _final_page(fake):
    async def get(procedure, params=None, **_):
        fake.calls.append((procedure, params))
        return {"items": [], "nextCursor": None}

    return get
