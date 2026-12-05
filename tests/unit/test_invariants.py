"""
Structural invariants of the client, checked against the vendored OpenAPI spec
(``tests/fixtures/openapi.json``) and the live-recorded fixtures.

These catch whole classes of drift at once: an endpoint the server removed, an enum
value the server added, a resource registered in one place but not another, a model
field that is required (and so turns one missing key into a crash).
"""

from __future__ import annotations

import ast
import importlib
import inspect
import json
import pkgutil
import re
from pathlib import Path

import pytest
from pydantic import BaseModel

import warera
import warera.models
import warera.resources
from tests.contract._harness import _discovered_resources, all_fixture_procedures
from warera import _enums
from warera.client import WareraClient, resource_classes

ROOT = Path(__file__).resolve().parents[2]
SPEC = json.loads((ROOT / "tests/fixtures/openapi.json").read_text())
DOCUMENTED = {p.lstrip("/") for p in SPEC["paths"]}
RECORDED = set(all_fixture_procedures())
# Exist on the server but cannot be recorded with a normal API token.
GATED = {
    "actionLog.getPaginated",  # "API tokens cannot access this endpoint"
    "work.getStatsByCompany",  # premium
    "work.getStatsByUserId",  # premium
    "work.getStatsByEmployee",  # premium
    "work.getLastByEmployee",  # premium
    "employee.getCompanyRosters",  # verified live, no fixture (batch input)
    "itemOffer.getById",  # needs a live item-offer id; offers expire quickly
}
PROC_RE = re.compile(r"^[a-z][A-Za-z]+\.[a-z][A-Za-z]+$")


def _procedures_used() -> set[str]:
    """Every tRPC procedure name string literal in warera/resources/*.py."""
    used: set[str] = set()
    for path in (ROOT / "warera/resources").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and PROC_RE.match(node.value)
            ):
                used.add(node.value)
    return used


# --- endpoints --------------------------------------------------------------


def test_every_procedure_is_known_to_exist():
    unknown = _procedures_used() - DOCUMENTED - RECORDED - GATED
    assert not unknown, f"procedures neither documented nor recorded live: {sorted(unknown)}"


def test_every_documented_procedure_is_wrapped():
    missing = DOCUMENTED - _procedures_used()
    assert not missing, f"documented endpoints with no client method: {sorted(missing)}"


def test_every_recorded_fixture_is_used():
    unused = RECORDED - _procedures_used()
    assert not unused, f"fixtures for procedures the client never calls: {sorted(unused)}"


def test_every_procedure_has_a_contract_test():
    text = "\n".join(p.read_text() for p in (ROOT / "tests/contract").glob("test_*.py"))
    untested = {p for p in _procedures_used() if f'"{p}"' not in text}
    assert not untested, f"procedures without a contract test: {sorted(untested)}"


# --- registry ---------------------------------------------------------------


def test_every_resource_module_is_registered():
    assert set(_discovered_resources()) == set(resource_classes())


def test_registry_matches_module_level_type_hints():
    tree = ast.parse((ROOT / "warera/__init__.py").read_text())
    block = next(n for n in tree.body if isinstance(n, ast.If))  # if typing.TYPE_CHECKING
    hinted = {n.target.id for n in block.body if isinstance(n, ast.AnnAssign)}
    assert hinted == set(resource_classes())


def test_sync_client_exposes_every_resource():
    from warera.sync import WareraClient as SyncClient

    client = SyncClient()
    try:
        for name in resource_classes():
            assert hasattr(client, name), name
    finally:
        client.close()


def test_async_client_instantiates_every_resource():
    client = WareraClient()
    for name, cls in resource_classes().items():
        assert isinstance(getattr(client, name), cls)


# --- enums ------------------------------------------------------------------

# client enum -> (procedure, input field) whose spec enum it must cover
ENUM_SOURCES = {
    "ArticleType": ("article.getArticlesPaginated", "type"),
    "BattleDirection": ("battle.getBattles", "direction"),
    "BattleFilter": ("battle.getBattles", "filter"),
    "BattleOrderSide": ("battleOrder.getByBattle", "side"),
    "BattleRankingDataType": ("battleRanking.getRanking", "dataType"),
    "BattleRankingEntityType": ("battleRanking.getRanking", "type"),
    "BattleRankingSide": ("battleRanking.getRanking", "side"),
    "EventType": ("event.getEventsPaginated", "eventTypes"),
    "MercenaryAuctionStatus": ("mercenaryContractAuction.getPaginatedAuctions", "status"),
    "RankingType": ("ranking.getRanking", "rankingType"),
    "TransactionType": ("transaction.getPaginatedTransactions", "transactionType"),
    "UpgradeType": ("upgrade.getUpgradeByTypeAndEntity", "upgradeType"),
}
# Values the server accepts although the spec omits them (verified live).
UNDOCUMENTED_OK = {"MercenaryAuctionStatus": {"terminated"}}


def _spec_enum(procedure: str, field: str) -> set[str]:
    schema = SPEC["paths"][f"/{procedure}"]["post"]["requestBody"]["content"]["application/json"]
    prop = schema["schema"]["properties"][field]
    for cand in [prop, prop.get("items", {}), *prop.get("anyOf", [])]:
        for c in (cand, cand.get("items", {})):
            if c.get("enum"):
                return set(c["enum"])
    raise AssertionError(f"no enum for {procedure}.{field}")


@pytest.mark.parametrize("name", sorted(ENUM_SOURCES))
def test_enum_matches_spec(name):
    values = {m.value for m in getattr(_enums, name)}
    spec = _spec_enum(*ENUM_SOURCES[name])
    assert spec - values == set(), f"{name} lacks server values {sorted(spec - values)}"
    extra = values - spec - UNDOCUMENTED_OK.get(name, set())
    assert extra == set(), f"{name} has values the server rejects: {sorted(extra)}"


# --- models -----------------------------------------------------------------


def _all_models() -> list[type[BaseModel]]:
    models = []
    for mod in pkgutil.iter_modules(warera.models.__path__):
        module = importlib.import_module(f"warera.models.{mod.name}")
        for obj in vars(module).values():
            if (
                inspect.isclass(obj)
                and issubclass(obj, BaseModel)
                and obj.__module__ == module.__name__
                and "[" not in obj.__name__
            ):
                models.append(obj)
    return models


@pytest.mark.parametrize("model", _all_models(), ids=lambda m: m.__name__)
def test_model_fields_are_all_optional(model):
    """A required field turns one key the API drops into a ValidationError for the whole call."""
    required = [n for n, f in model.model_fields.items() if f.is_required()]
    assert not required, f"{model.__name__} requires {required}"
    model.model_validate({})


def test_every_model_is_exported():
    exported = set(warera.models.__all__)
    missing = {m.__name__ for m in _all_models()} - exported
    assert not missing, f"models not exported from warera.models: {sorted(missing)}"
    assert exported <= set(warera.__all__)
