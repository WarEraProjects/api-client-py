"""Contract tests for endpoints that existed before the 2026-12 API drift fixes."""

from __future__ import annotations

import pytest

from tests.contract._harness import check, load, make_client
from warera.models import Battle, Country, Region

COUNTRY = "6813b6d546e731854c7ac85c"
BATTLE = "6b138936c239dd13d1888e41"
ROUND = "6b138936c239dd13d1888e43"
HITTER = "6a762d9a9b7e078fa64c5782"
USER = "6b1378446fb909c72ed79ab8"
MU = "6b1390a9439b258d0eabeb39"
COMPANY = "696fd77058b9cb99aa106eaa"
REGION = "6813b7039403bc4170a5d68a"
ALLIANCE = "6af8c5903fd2dbec091ae186"


# --- country / region / government -----------------------------------------


async def test_country_get_all():
    countries = await check("country.getAllCountries", lambda c: c.country.get_all())
    assert len(countries) == len(load("country.getAllCountries")["response"])
    assert all(isinstance(v, Country) and v.id == k for k, v in countries.items())


async def test_country_get():
    country = await check("country.getCountryById", lambda c: c.country.get(COUNTRY))
    assert country.id == COUNTRY and country.name


async def test_region_get():
    region = await check("region.getById", lambda c: c.region.get(REGION))
    assert region.id == REGION and region.name


async def test_region_get_all_list():
    regions = await check("region.getAll", lambda c: c.region.get_all_list())
    assert regions and all(isinstance(r, Region) and r.id for r in regions)


async def test_government_get():
    gov = await check("government.getByCountryId", lambda c: c.government.get(COUNTRY))
    assert gov.id is not None


# --- battle / round ---------------------------------------------------------


async def test_battle_get():
    battle = await check("battle.getById", lambda c: c.battle.get(BATTLE))
    assert battle.id == BATTLE and battle.attacker is not None


async def test_battle_get_many():
    page = await check("battle.getBattles", lambda c: c.battle.get_many(is_active=True, limit=2))
    assert len(page.items) == 2 and all(isinstance(b, Battle) for b in page.items)
    assert page.has_more and page.next_cursor


async def test_battle_get_live_reads_nested_shape():
    live = await check("battle.getLiveBattleData", lambda c: c.battle.get_live(BATTLE))
    raw = load("battle.getLiveBattleData")["response"]
    assert live.round is not None and live.battle is not None
    assert live.attacker_damage == raw["round"]["attackerDamages"]
    assert live.attacker_score == raw["round"]["attackerPoints"]
    assert live.is_active == raw["battle"]["isActive"]


async def test_round_get():
    rnd = await check("round.getById", lambda c: c.round.get(ROUND))
    assert rnd.id == ROUND and rnd.battle_id == BATTLE


async def test_round_get_last_hits_merges_sides():
    hits = await check("round.getLastHits", lambda c: c.round.get_last_hits(ROUND), lossless=False)
    raw = load("round.getLastHits")["response"]
    assert len(hits) == len(raw["attacker"]) + len(raw["defender"])
    assert {h.side for h in hits} == {"attacker", "defender"}
    assert all(h.user and h.damages is not None for h in hits)
    assert [h.hit_at for h in hits] == sorted((h.hit_at for h in hits), reverse=True)


async def test_battle_ranking_get():
    rows = await check(
        "battleRanking.getRanking",
        lambda c: c.battle_ranking.get("damage", "user", "attacker", battle_id=BATTLE, limit=3),
        lossless=False,
    )
    assert len(rows) == 3 and all(r.value is not None for r in rows)


async def test_battle_order_get_by_battle():
    orders = await check(
        "battleOrder.getByBattle", lambda c: c.battle_order.get_by_battle(BATTLE, "attacker")
    )
    assert orders and orders[0].side == "attacker"


async def test_battle_loot_summary():
    loot = await check(
        "battleLootSummary.getByBattleAndUser",
        lambda c: c.battle_loot_summary.get_by_battle_and_user(BATTLE, HITTER),
    )
    assert loot.battle == BATTLE


async def test_battle_get_ranking_deprecated_sends_required_fields():
    client, fake = make_client(overrides={"battleRanking.getRanking": {"items": []}})
    with pytest.deprecated_call():
        await client.battle.get_ranking(BATTLE)
    _, params = fake.calls[0]
    assert params == {"battleId": BATTLE, "dataType": "damage", "type": "user", "side": "merged"}


async def test_mercenary_auctions_parse_without_round_field():
    page = await check(
        "mercenaryContractAuction.getPaginatedAuctions",
        lambda c: c.mercenary_contract_auction.get_paginated_auctions(status="won", limit=3),
    )
    assert len(page.items) == 3 and all(a.battle and a.budget is not None for a in page.items)


# --- market -----------------------------------------------------------------


async def test_item_trading_get_prices():
    prices = await check(
        "itemTrading.getPrices", lambda c: c.item_trading.get_prices(), lossless=False
    )
    raw = load("itemTrading.getPrices")["response"]
    assert set(prices) == set(raw)
    assert all(prices[k].price == v for k, v in raw.items())


async def test_item_trading_get_top_orders_flattens_book():
    orders = await check(
        "tradingOrder.getTopOrders",
        lambda c: c.item_trading.get_top_orders("bread", limit=3),
        lossless=False,
    )
    raw = load("tradingOrder.getTopOrders")["response"]
    assert len(orders) == len(raw["buyOrders"]) + len(raw["sellOrders"])
    assert {o.type for o in orders} <= {"buy", "sell"}
    assert all(o.price is not None and o.item_code == "bread" for o in orders)


async def test_item_trading_get_top_orders_per_item_code():
    books = await check(
        "tradingOrder.getTopOrdersPerItemCode",
        lambda c: c.item_trading.get_top_orders_per_item_code(["bread", "steel"], limit=2),
        lossless=False,
    )
    assert set(books) == {"bread", "steel"}
    assert all(o.item_code == code for code, orders in books.items() for o in orders)


async def test_item_trading_public_orders_by_owner():
    summary = await check(
        "tradingOrder.getPublicOrdersByOwner",
        lambda c: c.item_trading.get_public_orders_by_owner(COUNTRY),
        lossless=False,
    )
    assert summary.buy_orders == []


async def test_transaction_get_paginated():
    page = await check(
        "transaction.getPaginatedTransactions", lambda c: c.transaction.get_paginated(limit=3)
    )
    assert len(page.items) == 3 and all(t.transaction_type for t in page.items)


# --- ranking / search -------------------------------------------------------


async def test_ranking_get():
    rows = await check("ranking.getRanking", lambda c: c.ranking.get("userDamages"), lossless=False)
    raw = load("ranking.getRanking")["response"]["items"]
    assert len(rows) == len(raw) and rows[0].entity_id == raw[0]["user"]


async def test_ranking_get_page():
    page = await check(
        "ranking.getRankingPage", lambda c: c.ranking.get_page("userDamages", limit=3)
    )
    assert len(page.items) == 3 and page.next_cursor
    assert page.ranking is not None and page.ranking.count


async def test_ranking_get_around():
    rows = await check(
        "ranking.getRankingAround", lambda c: c.ranking.get_around("userLevel", USER)
    )
    assert any(r.entity_id == USER for r in rows)


async def test_ranking_get_ranking_deprecated():
    client, fake = make_client()
    with pytest.deprecated_call():
        rows = await client.ranking.get_ranking("userDamages")
    assert rows and fake.calls[0] == ("ranking.getRanking", {"rankingType": "userDamages"})


async def test_search_query():
    res = await check("search.searchAnything", lambda c: c.search.query("war"), lossless=False)
    raw = load("search.searchAnything")["response"]
    assert len(res.results) == sum(len(v) for v in raw.values() if isinstance(v, list))


@pytest.mark.parametrize(
    ("procedure", "method", "kind"),
    [("search.searchMus", "search_mus", "mu"), ("search.searchUsers", "search_users", "user")],
)
async def test_search_by_type(procedure, method, kind):
    res = await check(procedure, lambda c: getattr(c.search, method)("war"), lossless=False)
    assert [r.id for r in res] == load(procedure)["response"]
    assert {r.type for r in res} == {kind}


async def test_search_rejects_blank_query():
    client, _ = make_client()
    with pytest.raises(ValueError):
        await client.search.search_users("   ")


# --- companies / MU / misc --------------------------------------------------


async def test_company_get():
    company = await check("company.getById", lambda c: c.company.get(COMPANY))
    assert company.id == COMPANY


async def test_company_get_companies_returns_ids():
    page = await check(
        "company.getCompanies", lambda c: c.company.get_companies(user_id=USER, per_page=5)
    )
    assert page.items and all(isinstance(i, str) for i in page.items)


async def test_company_production_bonus_reads_renamed_field():
    client, _ = make_client(
        overrides={
            "company.getProductionBonus": {
                "depositBonus": 10,
                "total": 25,
                "strategicResourcesBonus": 15,
            }
        }
    )
    bonus = await client.company.get_production_bonus(COMPANY)
    assert (bonus.strategic_bonus, bonus.deposit_bonus, bonus.total) == (15.0, 10.0, 25.0)


async def test_event_get_paginated():
    page = await check("event.getEventsPaginated", lambda c: c.event.get_paginated(limit=3))
    assert len(page.items) == 3


async def test_upgrade_get():
    upgrade = await check(
        "upgrade.getUpgradeByTypeAndEntity",
        lambda c: c.upgrade.get("bunker", region_id=REGION),
    )
    assert upgrade.upgrade_type == "bunker" and upgrade.level is not None


async def test_inventory_get_equipment():
    equipment = await check(
        "inventory.fetchCurrentEquipment",
        lambda c: c.inventory.get_equipment(HITTER),
        lossless=False,
    )
    raw = load("inventory.fetchCurrentEquipment")["response"]
    assert {e.slot for e in equipment} == set(raw)


async def test_mu_get():
    mu = await check("mu.getById", lambda c: c.mu.get(MU))
    assert mu.id == MU and mu.name


async def test_mu_get_paginated():
    page = await check("mu.getManyPaginated", lambda c: c.mu.get_paginated(limit=3))
    assert len(page.items) == 3


async def test_mu_member_get_by_mu():
    members = await check("muMember.getByMu", lambda c: c.mu_member.get_by_mu(MU))
    assert members and members[0].mu == MU


async def test_alliance_get():
    alliance = await check("alliance.getById", lambda c: c.alliance.get(ALLIANCE))
    assert alliance.id == ALLIANCE and alliance.member_countries


async def test_alliance_get_many():
    alliances = await check("alliance.getByIds", lambda c: c.alliance.get_many([ALLIANCE]))
    assert [a.id for a in alliances] == [ALLIANCE]


async def test_alliance_get_paginated():
    page = await check("alliance.getManyPaginated", lambda c: c.alliance.get_paginated(limit=3))
    assert len(page.items) == 3


async def test_donation_get_paginated():
    page = await check(
        "donation.getManyPaginated",
        lambda c: c.donation.get_paginated(country_id=COUNTRY, limit=3),
    )
    assert len(page.items) == 3


async def test_donation_get_totals():
    totals = await check("donation.getTotalDonations", lambda c: c.donation.get_totals(mu_id=MU))
    assert totals.donor_count is not None


async def test_election_get_paginated():
    page = await check(
        "election.getElections",
        lambda c: c.election.get_paginated(country_id=COUNTRY, limit=3),
    )
    assert len(page.items) == 3


async def test_party_get_paginated():
    page = await check(
        "party.getManyPaginated", lambda c: c.party.get_paginated(country_id=COUNTRY, limit=3)
    )
    assert len(page.items) == 3


async def test_party_get():
    party = await check("party.getById", lambda c: c.party.get("698f453d7495f11e1d4d4fc1"))
    assert party.name


async def test_war_get():
    war = await check("war.getById", lambda c: c.war.get("6b09208912ccdfb9e8009eb7"))
    assert war.attacker is not None and war.attacker.damages is not None


async def test_game_stat_equipment_avg():
    avg = await check(
        "gameStat.getEquipmentAvgByCode", lambda c: c.game_stat.get_equipment_avg("helmet1")
    )
    assert avg == load("gameStat.getEquipmentAvgByCode")["response"]


async def test_game_config_get_dates():
    dates = await check("gameConfig.getDates", lambda c: c.game_config.get_dates())
    assert dates.next_day_at


async def test_game_config_get():
    config = await check("gameConfig.getGameConfig", lambda c: c.game_config.get())
    assert config is not None


async def test_mu_country_id_reads_country_key():
    """Regression: MilitaryUnit.country_id was always None (API sends ``country``)."""
    raw = load("mu.getById")["response"]
    mu = await check("mu.getById", lambda c: c.mu.get(MU))
    assert mu.country_id == raw["country"] and mu.owner_id == raw["user"]


async def test_mu_get_by_country_filters_all_pages_at_max_page_size():
    raw = load("mu.getManyPaginated")["response"]
    target = raw["items"][0]["country"]
    client, fake = make_client(overrides={"mu.getManyPaginated": {**raw, "nextCursor": None}})
    mus = await client.mu.get_by_country(target)
    assert fake.calls == [("mu.getManyPaginated", {"limit": 100})]
    assert mus and all(m.country_id == target for m in mus)
    assert len(mus) == sum(1 for i in raw["items"] if i["country"] == target)


async def test_party_get_by_country_auto_items_regression():
    """Regression: get_by_country raised TypeError (locals() leaked into kwargs)."""
    raw = load("party.getManyPaginated")["response"]
    client, fake = make_client(overrides={"party.getManyPaginated": {**raw, "nextCursor": None}})
    parties = await client.party.get_by_country(COUNTRY)
    assert len(parties) == len(raw["items"])
    assert fake.calls == [("party.getManyPaginated", {"countryId": COUNTRY, "limit": 100})]
