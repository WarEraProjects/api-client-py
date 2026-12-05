"""Contract tests for the employee/manager economy and related stats endpoints (2026-12)."""

from __future__ import annotations

import pytest

from tests.contract._harness import assert_lossless, check, load, make_client
from warera.models.common import CursorPage

EMPLOYEE = "6adf6c1ba94f21983414f483"
COMPANY = "696fd77058b9cb99aa106eaa"
COUNTRY = "6813b6d546e731854c7ac85c"
REGION = "6813b7039403bc4170a5d68a"


# --- employee ----------------------------------------------------------------


async def test_employee_get():
    e = await check("employee.getById", lambda c: c.employee.get(EMPLOYEE))
    assert e is not None and e.id == EMPLOYEE and e.company == COMPANY
    assert e.estimate is not None and e.estimate.item_code == "cookedFish"
    assert e.breakdown["production"].total == 13
    assert e.tool_item is not None and e.tool_item.skills["production"] == 14


async def test_employee_get_company_employees():
    employees = await check(
        "employee.getCompanyEmployees", lambda c: c.employee.get_company_employees(COMPANY)
    )
    assert len(employees) == len(load("employee.getCompanyEmployees")["response"])
    assert all(e.company == COMPANY for e in employees)


async def test_employee_get_company_estimate():
    hourly = await check(
        "employee.getCompanyEstimate", lambda c: c.employee.get_company_estimate(COMPANY)
    )
    assert hourly.item_code == "cookedFish" and hourly.cap == 3
    assert hourly.wage_cost == pytest.approx(0.454177)


async def test_employee_get_company_roster():
    roster = await check(
        "employee.getCompanyRoster", lambda c: c.employee.get_company_roster(COMPANY)
    )
    assert len(roster.employees) == len(load("employee.getCompanyRoster")["response"]["employees"])
    assert roster.hourly is not None and roster.hourly.production == pytest.approx(10.33)


async def test_employee_get_company_rosters():
    roster = load("employee.getCompanyRoster")["response"]
    raw = [{"companyId": COMPANY, **roster}]
    client, fake = make_client(overrides={"employee.getCompanyRosters": raw})
    rosters = await client.employee.get_company_rosters([COMPANY])
    assert fake.calls == [("employee.getCompanyRosters", {"companyIds": [COMPANY]})]
    assert_lossless(rosters, raw)
    assert len(rosters) == 1 and rosters[0].company_id == COMPANY
    assert len(rosters[0].employees) == len(roster["employees"])
    assert rosters[0].hourly is not None and rosters[0].hourly.cap == 3


async def test_employee_get_manager_point_value():
    value = await check(
        "employee.getManagerPointValue", lambda c: c.employee.get_manager_point_value(COMPANY)
    )
    assert value == pytest.approx(0.12)


async def test_employee_get_mine():
    employees = await check("employee.getMyEmployees", lambda c: c.employee.get_mine())
    assert len(employees) == len(load("employee.getMyEmployees")["response"])
    assert all(e.id for e in employees)


async def test_employee_get_my_workforce_summary():
    s = await check(
        "employee.getMyWorkforceSummary", lambda c: c.employee.get_my_workforce_summary()
    )
    assert s.employee_count == 15 and s.manager_count == 2
    assert s.production_by_item["steak"] == pytest.approx(26.42)


# --- employeeEvent -------------------------------------------------------------


async def test_employee_event_get_history():
    events = await check(
        "employeeEvent.getHistory", lambda c: c.employee_event.get_history(EMPLOYEE)
    )
    assert events == []


async def test_employee_event_get_mine():
    events = await check("employeeEvent.getMine", lambda c: c.employee_event.get_mine())
    assert len(events) == len(load("employeeEvent.getMine")["response"])
    first = events[0]
    assert first.status == "pending" and first.cast and first.options
    assert any(o.costs for o in first.options) and first.params


async def test_employee_event_get_pending_count():
    count = await check(
        "employeeEvent.getPendingCount", lambda c: c.employee_event.get_pending_count()
    )
    assert count == 3


# --- manager / managerOffer ----------------------------------------------------


async def test_manager_get_by_company():
    m = await check("manager.getByCompanyId", lambda c: c.manager.get_by_company(COMPANY))
    assert m is not None and m.id == "6af06a2417df436ddf2020cb" and m.company == COMPANY
    assert m.management_level == 2 and m.is_inactive is not None


async def test_manager_offer_get_by_company():
    offer = await check(
        "managerOffer.getByCompanyId", lambda c: c.manager_offer.get_by_company(COMPANY)
    )
    assert offer is None


async def test_manager_offer_get_paginated():
    page = await check(
        "managerOffer.getManyPaginated", lambda c: c.manager_offer.get_paginated(limit=3)
    )
    assert isinstance(page, CursorPage)
    assert len(page.items) == 3 and page.has_more and page.next_cursor
    assert page.items[0].min_management == 10


async def test_manager_offer_get_wage_stats():
    stats = await check(
        "managerOffer.getWageStats",
        lambda c: c.manager_offer.get_wage_stats(management=10, citizenship=COUNTRY),
    )
    assert stats.allowed_range is not None and stats.allowed_range.source == "market"
    assert stats.top_eligible_offer == pytest.approx(0.20642)


async def test_manager_offer_get_wage_stats_partial_profile():
    client, fake = make_client()
    stats = await client.manager_offer.get_wage_stats(management=5)
    assert fake.calls[-1] == ("managerOffer.getWageStats", {"profile": {"management": 5}})
    await client.manager_offer.get_wage_stats()
    assert fake.calls[-1] == ("managerOffer.getWageStats", {})
    assert stats.top_offer is not None


# --- work (premium-gated: no fixtures) -----------------------------------------


async def test_work_get_last_by_employee():
    raw = [
        {
            "_id": "w1",
            "wage": 0.19,
            "production": 5.5,
            "tool": {
                "code": "skillet3",
                "skills": {"production": 14},
                "state": 56,
                "maxState": 100,
            },
            "createdAt": "2026-11-24T03:00:00.000Z",
        },
        {
            "_id": "w2",
            "wage": 0.19,
            "production": 5.1,
            "foundItemCode": "toolbox",
            "createdAt": "2026-11-24T02:00:00.000Z",
        },
    ]
    client, fake = make_client(overrides={"work.getLastByEmployee": raw})
    works = await client.work.get_last_by_employee(EMPLOYEE, limit=2)
    assert fake.calls == [("work.getLastByEmployee", {"employeeId": EMPLOYEE, "limit": 2})]
    assert_lossless(works, raw)
    assert works[0].id == "w1" and works[0].tool is not None and works[0].tool.max_state == 100
    assert works[1].found_item_code == "toolbox"


async def test_work_get_stats_by_employee():
    raw = [
        {"dailyDate": "2026-11-23", "total": 0, "wage": 0, "employeeProd": 0},
        {"dailyDate": "2026-11-24", "total": 40.2, "wage": 1.5, "employeeProd": 40.2},
    ]
    client, fake = make_client(overrides={"work.getStatsByEmployee": raw})
    stats = await client.work.get_stats_by_employee(EMPLOYEE, days=1)
    assert fake.calls == [("work.getStatsByEmployee", {"employeeId": EMPLOYEE, "days": 1})]
    assert_lossless(stats, raw)
    assert stats[1].daily_date == "2026-11-24" and stats[1].employee_prod == pytest.approx(40.2)


# --- itemTrading / gameStat / gameConfig -----------------------------------------


async def test_item_trading_get_item_history():
    h = await check(
        "itemTrading.getItemTrading", lambda c: c.item_trading.get_item_history("bread")
    )
    assert h.item_code == "bread" and h.min_price == 2 and h.max_price == 20
    assert len(h.values) == len(load("itemTrading.getItemTrading")["response"]["values"])
    assert h.values[0].value_at == "2026-11-06" and h.current_value is not None


async def test_game_stat_get_badge_stats():
    stats = await check("gameStat.getBadgeStats", lambda c: c.game_stat.get_badge_stats())
    assert stats["battleTop1"].count == 5428
    assert stats["battleTop1"].percent == pytest.approx(18.29)


async def test_game_stat_get_milestone_stats():
    stats = await check("gameStat.getMilestoneStats", lambda c: c.game_stat.get_milestone_stats())
    assert stats["helpMuMembers"]["1"].count == 14540
    assert len(stats) == len(load("gameStat.getMilestoneStats")["response"])


async def test_game_stat_get_pp_money_value():
    value = await check("gameStat.getPpMoneyValue", lambda c: c.game_stat.get_pp_money_value())
    assert value == pytest.approx(0.0935)


async def test_game_stat_get_pp_money_value_by_item():
    values = await check(
        "gameStat.getPpMoneyValueByItem", lambda c: c.game_stat.get_pp_money_value_by_item()
    )
    assert values["cookedFish"] == pytest.approx(0.0997)
    assert len(values) == len(load("gameStat.getPpMoneyValueByItem")["response"])


async def test_game_stat_get_world_development():
    value = await check(
        "gameStat.getWorldDevelopment", lambda c: c.game_stat.get_world_development()
    )
    assert value == pytest.approx(43566.11)


async def test_game_config_get_max_bounty_rate():
    value = await check(
        "gameConfig.getMaxBountyRate", lambda c: c.game_config.get_max_bounty_rate()
    )
    assert value == pytest.approx(0.84)


# --- upgrade / upgradeConstruction / map -----------------------------------------


async def test_upgrade_get_map_upgrades():
    upgrades = await check("upgrade.getMapUpgrades", lambda c: c.upgrade.get_map_upgrades())
    assert len(upgrades) == len(load("upgrade.getMapUpgrades")["response"])
    assert upgrades[0].region_id and upgrades[0].upgrade_type and upgrades[0].level == 1


async def test_upgrade_construction_get_map_constructions():
    items = await check(
        "upgradeConstruction.getMapConstructions",
        lambda c: c.upgrade_construction.get_map_constructions(),
    )
    assert items == []


async def test_upgrade_construction_get_region_constructions():
    items = await check(
        "upgradeConstruction.getRegionConstructions",
        lambda c: c.upgrade_construction.get_region_constructions(REGION),
    )
    assert items == []


async def test_upgrade_construction_list():
    page = await check(
        "upgradeConstruction.listConstructions",
        lambda c: c.upgrade_construction.list(country_id=COUNTRY, limit=3),
    )
    assert isinstance(page, CursorPage) and page.items == [] and not page.has_more


async def test_upgrade_construction_list_requires_filter():
    client, fake = make_client()
    with pytest.raises(ValueError):
        await client.upgrade_construction.list(limit=3)
    assert fake.calls == []


async def test_map_get_map_data():
    data = await check("map.getMapData", lambda c: c.map.get_map_data())
    assert data.map is not None and data.map.type == "Topology" and data.map.arcs
    assert "regions" in data.map.objects
    assert data.inner_countries_topo is not None and data.inner_countries_topo.bbox
    assert data.overseas_links is not None and data.overseas_links.features[0].type == "Feature"
    assert data.updated_at == "2026-12-05T05:00:08.523Z"
