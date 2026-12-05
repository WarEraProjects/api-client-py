"""
Regression: procedures that take no input reject ``input={}`` (HTTP 400), while
procedures with an all-optional object input reject a *missing* input. Verified live
2026-12-05 against gameStat.getBadgeStats vs. event.getEventsPaginated.
"""

from __future__ import annotations

import json
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
import respx

from warera import WareraClient

BASE = "https://api2.warera.io/trpc"


def _ok(data):
    return httpx.Response(200, json={"result": {"data": data}})


@respx.mock
@pytest.mark.asyncio
async def test_no_input_procedure_sends_no_input_param():
    route = respx.get(url__startswith=f"{BASE}/gameStat.getWorldDevelopment").mock(
        return_value=_ok(1.5)
    )
    async with WareraClient(api_key="k") as client:
        assert await client.game_stat.get_world_development() == 1.5
    assert "input" not in parse_qs(urlparse(str(route.calls[0].request.url)).query)


@respx.mock
@pytest.mark.asyncio
async def test_object_input_procedure_with_all_defaults_sends_empty_object():
    route = respx.get(url__startswith=f"{BASE}/event.getEventsPaginated").mock(
        return_value=_ok({"items": []})
    )
    async with WareraClient(api_key="k") as client:
        await client.event.get_paginated()
    query = parse_qs(urlparse(str(route.calls[0].request.url)).query)
    assert json.loads(query["input"][0]) == {}


@respx.mock
@pytest.mark.asyncio
async def test_batch_body_omits_no_input_procedures():
    route = respx.post(url__startswith=BASE).mock(
        return_value=httpx.Response(
            200, json=[{"result": {"data": 1.0}}, {"result": {"data": {"items": []}}}]
        )
    )
    async with WareraClient(api_key="k") as client:
        await client._http.post_batch(
            ["gameStat.getWorldDevelopment", "event.getEventsPaginated"], [None, {}]
        )
    assert json.loads(route.calls[0].request.content) == {"1": {}}
