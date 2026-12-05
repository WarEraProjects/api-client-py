"""
Contract tests for endpoints with no usable live fixture: gated for normal API tokens
(premium / "API tokens cannot access this endpoint"), or returning nothing for the
recorded ids. Responses are synthetic, shaped after the TS types in WarEraProjects/TRPC;
the request side (procedure + params) is checked exactly.
"""

from __future__ import annotations

from tests.contract._harness import check, load, make_client

COMPANY = "696fd77058b9cb99aa106eaa"
USER = "6b1378446fb909c72ed79ab8"


async def test_action_log_get_many():
    client, fake = make_client(
        overrides={
            "actionLog.getPaginated": {
                "items": [{"_id": "a1", "userId": USER, "actionType": "work", "timestamp": "t"}],
                "nextCursor": None,
            }
        }
    )
    page = await client.action_log.get_many(limit=5, user_id=USER)
    assert fake.calls == [("actionLog.getPaginated", {"limit": 5, "userId": USER})]
    assert page.items[0].user_id == USER and page.items[0].action_type == "work"


async def test_item_offer_get():
    client, fake = make_client(
        overrides={"itemOffer.getById": {"_id": "o1", "itemCode": "bread", "price": 1.5}}
    )
    offer = await client.item_trading.get_offer("o1")
    assert fake.calls == [("itemOffer.getById", {"itemOfferId": "o1"})]
    assert (offer.id, offer.item_code, offer.price) == ("o1", "bread", 1.5)


async def test_work_stats_by_company_and_user():
    row = {"dailyDate": "2026-12-01", "total": 12.5, "wage": 3.0, "employeeProd": 9.5}
    client, fake = make_client(
        overrides={"work.getStatsByCompany": [row], "work.getStatsByUserId": [row]}
    )
    by_company = await client.work.get_stats_by_company(COMPANY, days=7)
    by_user = await client.work.get_stats_by_user(USER, days=7)
    assert fake.calls[0] == (
        "work.getStatsByCompany",
        {"companyId": COMPANY, "days": 7, "timezone": "UTC"},
    )
    assert fake.calls[1] == (
        "work.getStatsByUserId",
        {"userId": USER, "days": 7, "timezone": "UTC"},
    )
    assert by_company[0].total == 12.5 and by_user[0].employee_prod == 9.5


async def test_recommended_region_ids_maps_objects_to_ids():
    await check(
        "company.getRecommendedRegionIdsByItemCode",
        lambda c: c.company.get_recommended_region_ids_by_item_code("bread"),
    )
    client, _ = make_client(
        overrides={
            "company.getRecommendedRegionIdsByItemCode": [
                {"regionId": "r1", "bonus": 30},
                {"regionId": "r2", "bonus": 20},
            ]
        }
    )
    assert await client.company.get_recommended_region_ids_by_item_code("bread") == ["r1", "r2"]


async def test_region_get_all_keyed_by_id():
    regions = await check("region.getRegionsObject", lambda c: c.region.get_all())
    assert set(regions) == set(load("region.getRegionsObject")["response"])
    assert all(r.id == k for k, r in regions.items())
