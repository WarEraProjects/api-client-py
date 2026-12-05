"""
Contract-test harness built on recorded live responses.

Every fixture in ``tests/fixtures/responses/<procedure>.json`` was captured from the
live API with an input the server accepted::

    {"procedure": "...", "input": {...} | null, "response": <result.data>}

A contract test calls one client method against a fake HTTP session that serves the
fixture and checks three things:

1. the method calls the recorded procedure;
2. it sends exactly the recorded input (so a renamed input key fails here, not in prod);
3. parsing kept the data: no model field that has a non-null value in the raw JSON is
   ``None`` after parsing, at any depth (so a reshaped response fails here instead of
   silently returning empty objects).
"""

from __future__ import annotations

import importlib
import json
import os
import pkgutil
from collections.abc import Awaitable, Callable
from functools import cache
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel
from pydantic.alias_generators import to_snake

import warera.resources
from warera import WareraClient
from warera.models.common import CursorPage
from warera.resources._base import BaseResource

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "responses"

#: ``WARERA_LIVE=1`` runs every contract test against the real API instead of fixtures:
#: same calls, same three checks, applied to the live response. Use it to detect drift.
LIVE = os.environ.get("WARERA_LIVE") == "1"
_live_raw: dict[str, Any] = {}


class LiveVerified(Exception):  # noqa: N818 - control flow, not an error
    """Raised by ``check()`` in live mode once the structural checks pass.

    Assertions after ``check()`` compare against fixture values (trimmed lists, exact
    numbers) that legitimately differ live; ``conftest.py`` turns this into a pass.
    """


@cache
def _load_fixture(procedure: str) -> dict[str, Any]:
    with open(FIXTURES / f"{procedure}.json", encoding="utf-8") as f:
        doc: dict[str, Any] = json.load(f)
    return doc


def load(procedure: str) -> dict[str, Any]:
    """The recorded fixture, or in live mode the response this test just received."""
    doc = _load_fixture(procedure)
    if LIVE and procedure in _live_raw:
        return {**doc, "response": _live_raw[procedure]}
    return doc


def all_fixture_procedures() -> list[str]:
    return sorted(p.stem for p in FIXTURES.glob("*.json"))


class FakeHttp:
    """Stands in for ``HttpSession``: serves fixtures and records every call."""

    def __init__(self, overrides: dict[str, Any] | None = None) -> None:
        self.calls: list[tuple[str, dict[str, Any] | None]] = []
        self._overrides = overrides or {}
        self._api_key = "test"
        self._swr_cache: dict[str, Any] = {}

    async def get(self, procedure: str, params: dict[str, Any] | None = None, **_: Any) -> Any:
        self.calls.append((procedure, params))
        if procedure in self._overrides:
            return self._overrides[procedure]
        return _load_fixture(procedure)["response"]

    async def get_swr(self, procedure: str, params: dict[str, Any] | None, _ttl: float) -> Any:
        return await self.get(procedure, params)


def _discovered_resources() -> dict[str, type[BaseResource]]:
    """Every BaseResource subclass in ``warera.resources``, keyed by module name."""
    found: dict[str, type[BaseResource]] = {}
    for mod in pkgutil.iter_modules(warera.resources.__path__):
        if mod.name.startswith("_"):
            continue
        module = importlib.import_module(f"warera.resources.{mod.name}")
        for obj in vars(module).values():
            if (
                isinstance(obj, type)
                and issubclass(obj, BaseResource)
                and obj.__module__ == module.__name__
                and obj.__name__.endswith("Resource")
            ):
                found[mod.name.rstrip("_")] = obj
    return found


def make_client(overrides: dict[str, Any] | None = None) -> tuple[WareraClient, FakeHttp]:
    if LIVE and overrides:
        pytest.skip("uses a synthetic response; offline only")
    client = WareraClient(api_key="test")
    fake = FakeHttp(overrides)
    # Attach resources that exist as modules but are not registered on the client yet.
    for name, cls in _discovered_resources().items():
        if not hasattr(client, name):
            setattr(client, name, cls(fake))  # type: ignore[arg-type]
    for name in vars(client):
        resource = getattr(client, name)
        if hasattr(resource, "_http"):
            resource._http = fake
    return client, fake


def _norm(params: dict[str, Any] | None) -> dict[str, Any]:
    return {k: v for k, v in (params or {}).items() if v is not None}


# ---------------------------------------------------------------------------
# Lossless-parse check
# ---------------------------------------------------------------------------


def _raw_value(raw: dict[str, Any], model: BaseModel, field: str) -> tuple[bool, Any]:
    """Return (present, value) of ``field`` in ``raw`` under any of its aliases."""
    info = type(model).model_fields[field]
    names = [field]
    if info.alias:
        names.append(info.alias)
    va = info.validation_alias
    if isinstance(va, str):
        names.append(va)
    elif va is not None:  # AliasChoices: only plain string choices are checked
        names.extend(c for c in getattr(va, "choices", []) if isinstance(c, str))
    for n in names:
        if n in raw:
            return True, raw[n]
    return False, None


def assert_lossless(parsed: Any, raw: Any, path: str = "$") -> None:
    """Fail if a value present in ``raw`` is missing from ``parsed``."""
    if raw is None:
        return
    if isinstance(parsed, CursorPage):
        items = raw.get("items", []) if isinstance(raw, dict) else raw
        assert len(parsed.items) == len(items), (
            f"{path}: page has {len(parsed.items)} of {len(items)} items"
        )
        for i, (p, r) in enumerate(zip(parsed.items, items, strict=True)):
            assert_lossless(p, r, f"{path}.items[{i}]")
        return
    if isinstance(parsed, BaseModel):
        assert isinstance(raw, dict), (
            f"{path}: model {type(parsed).__name__} parsed from {type(raw).__name__}"
        )
        for field in type(parsed).model_fields:
            present, value = _raw_value(raw, parsed, field)
            if not present or value is None or value == [] or value == {}:
                continue
            got = getattr(parsed, field)
            assert got is not None, f"{path}.{field}: raw has {str(value)[:60]!r}, parsed is None"
            assert_lossless(got, value, f"{path}.{field}")
        return
    if isinstance(parsed, list) and isinstance(raw, list):
        assert len(parsed) == len(raw), f"{path}: {len(parsed)} parsed of {len(raw)} raw"
        for i, (p, r) in enumerate(zip(parsed, raw, strict=True)):
            assert_lossless(p, r, f"{path}[{i}]")
        return
    if isinstance(parsed, dict) and isinstance(raw, dict):
        for k, r in raw.items():
            if k in parsed:
                assert_lossless(parsed[k], r, f"{path}.{k}")


def _snake(key: str) -> str:
    return to_snake(key).lstrip("_")


def find_stale_fields(parsed: Any, raw: Any, path: str = "$") -> list[str]:
    """
    Find model fields left ``None`` while the raw JSON carries their value under a key
    the model does not map (it landed in ``model_extra`` because of ``extra="allow"``).

    Example: ``MilitaryUnit.country_id`` stayed ``None`` because the API sends ``country``.
    A field matches an unmapped key when the key, snake-cased, equals the field name with
    an ``_id``/``_ids`` suffix removed, or the field name equals ``<key>_id``.
    """
    out: list[str] = []
    if isinstance(parsed, CursorPage):
        items = raw.get("items", []) if isinstance(raw, dict) else raw
        for i, (p, r) in enumerate(zip(parsed.items, items or [], strict=False)):
            out += find_stale_fields(p, r, f"{path}.items[{i}]")
        return out
    if isinstance(parsed, BaseModel) and isinstance(raw, dict):
        extras = {_snake(k): k for k in (parsed.model_extra or {})}
        for field in type(parsed).model_fields:
            got = getattr(parsed, field)
            if got is None:
                stem = field.removesuffix("_ids").removesuffix("_id")
                for cand in (field, stem, f"{stem}s"):
                    key = extras.get(cand)
                    if key is not None and raw.get(key) not in (None, [], {}):
                        out.append(f"{path}.{field} is None but raw[{key!r}] is set")
                        break
            elif isinstance(got, (BaseModel, list, dict)):
                present, value = _raw_value(raw, parsed, field)
                if present:
                    out += find_stale_fields(got, value, f"{path}.{field}")
        return out
    if isinstance(parsed, list) and isinstance(raw, list):
        for i, (p, r) in enumerate(zip(parsed, raw, strict=False)):
            out += find_stale_fields(p, r, f"{path}[{i}]")
    elif isinstance(parsed, dict) and isinstance(raw, dict):
        for k, p in parsed.items():
            if k in raw:
                out += find_stale_fields(p, raw[k], f"{path}.{k}")
    return out


async def check(
    procedure: str,
    call: Callable[[WareraClient], Awaitable[Any]],
    *,
    lossless: bool = True,
    stale: bool = True,
) -> Any:
    """Run ``call`` against the fixture for ``procedure`` and apply the three checks."""
    if LIVE:
        return await _check_live(procedure, call, lossless=lossless, stale=stale)
    client, fake = make_client()
    result = await call(client)
    doc = load(procedure)
    assert fake.calls, "method made no API call"
    sent_proc, sent_params = fake.calls[0]
    assert sent_proc == procedure, f"called {sent_proc!r}, expected {procedure!r}"
    assert _norm(sent_params) == _norm(doc["input"]), (
        f"sent {_norm(sent_params)} but the live-verified input is {_norm(doc['input'])}"
    )
    if lossless:
        assert_lossless(result, doc["response"])
    if stale:
        problems = find_stale_fields(result, doc["response"])
        assert not problems, "stale field mappings:\n  " + "\n  ".join(problems)
    return result


async def _check_live(
    procedure: str,
    call: Callable[[WareraClient], Awaitable[Any]],
    *,
    lossless: bool,
    stale: bool,
) -> Any:
    """Live mode: real API, raw responses recorded by wrapping ``HttpSession.get``."""
    calls: list[tuple[str, Any]] = []
    async with WareraClient() as client:
        real_get = client._http.get

        async def recording_get(proc: str, params: Any = None, *a: Any, **kw: Any) -> Any:
            raw = await real_get(proc, params, *a, **kw)
            calls.append((proc, params))
            _live_raw[proc] = raw
            return raw

        client._http.get = recording_get  # type: ignore[method-assign,assignment]
        result = await call(client)
    assert calls and calls[0][0] == procedure, f"called {calls[:1]}, expected {procedure!r}"
    raw = _live_raw[procedure]
    if lossless:
        assert_lossless(result, raw)
    if stale:
        problems = find_stale_fields(result, raw)
        assert not problems, "stale field mappings (live):\n  " + "\n  ".join(problems)
    raise LiveVerified(procedure)
