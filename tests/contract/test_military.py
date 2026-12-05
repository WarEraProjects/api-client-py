"""Contract tests for military, politics and ranking-snapshot endpoints."""

from __future__ import annotations

from tests.contract._harness import check
from warera._enums import RankingType
from warera.models.common import CursorPage
from warera.models.contribution import ContributionUser
from warera.models.mu_sponsorship import MuSponsorshipPage

COUNTRY = "6813b6d546e731854c7ac85c"
BATTLE = "6b138936c239dd13d1888e41"
MU = "6b1390a9439b258d0eabeb39"
USER = "6a762d9a9b7e078fa64c5782"


async def test_alliance_get_strategic_resource_bonuses() -> None:
    res = await check(
        "alliance.getStrategicResourceBonuses",
        lambda c: c.alliance.get_strategic_resource_bonuses("6af8c5903fd2dbec091ae186"),
    )
    assert res is not None
    assert res.alliance_id == "6af8c5903fd2dbec091ae186"
    assert len(res.country_ids) == 3
    assert res.region_ids is not None and res.region_ids.lithium == [
        "683ddd3f36dbc90b780475b6",
        "6873d11594e6b3b7989a4c47",
    ]
    assert res.bonuses is not None
    assert res.bonuses.development_percent == 25
    assert res.bonuses.skills == {"energy": 10, "precision": 5, "management": 1, "lootChance": 2}


async def test_battle_get_active_by_country() -> None:
    res = await check(
        "battle.getActiveBattlesByCountry", lambda c: c.battle.get_active_by_country(COUNTRY)
    )
    assert res == []


async def test_battle_get_viewers_count() -> None:
    res = await check("battle.getViewersCount", lambda c: c.battle.get_viewers_count(BATTLE))
    assert res == 0 and isinstance(res, int)


async def test_battle_ranking_get_private_mercenary_damage() -> None:
    res = await check(
        "battleRanking.getPrivateMercenaryDamage",
        lambda c: c.battle_ranking.get_private_mercenary_damage(BATTLE),
    )
    assert res.attacker == 0 and res.defender == 0
    assert res.ground is not None and res.ground.attacker == 0
    assert res.money is not None and res.money.defender == 0


async def test_mercenary_contract_auction_get_active_auctions() -> None:
    res = await check(
        "mercenaryContractAuction.getActiveAuctions",
        lambda c: c.mercenary_contract_auction.get_active_auctions(limit=3),
    )
    assert isinstance(res, CursorPage)
    assert res.items == [] and not res.has_more


async def test_mercenary_contract_auction_get_bid_eligibility() -> None:
    res = await check(
        "mercenaryContractAuction.getBidEligibility",
        lambda c: c.mercenary_contract_auction.get_bid_eligibility(MU, []),
    )
    assert res == {}


async def test_mu_get_reputation_buy_status() -> None:
    res = await check("mu.getReputationBuyStatus", lambda c: c.mu.get_reputation_buy_status(MU))
    assert res.can_buy is False
    assert res.cost == 200
    assert res.amount == 1
    assert res.current_reputation == 0


async def test_country_get_strategic_resource_bonuses() -> None:
    res = await check(
        "country.getStrategicResourceBonuses",
        lambda c: c.country.get_strategic_resource_bonuses(COUNTRY),
    )
    assert res is None


async def test_country_get_unrest_data() -> None:
    res = await check("country.getUnrestData", lambda c: c.country.get_unrest_data(COUNTRY))
    assert res.bar == 60 and res.bar_max == 940
    assert res.last_contribution_at == "2026-12-01T05:03:29.083Z"
    assert res.is_full is False and res.is_on_revolution_cooldown is False


async def test_election_get() -> None:
    res = await check("election.getElection", lambda c: c.election.get("6b135404ffa81d12de8a3903"))
    assert res.id == "6b135404ffa81d12de8a3903"
    assert res.type == "congressList" and res.elected_count == 5
    assert res.lists is not None and len(res.lists) == 1
    assert res.lists[0].party == "698cfccb842d2f3f5866bcad"
    assert res.lists[0].registered_by == "686c6d8fbe1cef5842840efe"


async def test_government_get_congress_seats() -> None:
    res = await check(
        "government.getCongressSeats", lambda c: c.government.get_congress_seats(COUNTRY)
    )
    assert len(res) == 3
    assert res[0].user == "686c6d8fbe1cef5842840efe"
    assert res[0].party == "698cfccb842d2f3f5866bcad"
    assert res[0].has_left_party is False


async def test_party_get_inactive_member_ids() -> None:
    res = await check(
        "party.getInactiveMemberIds",
        lambda c: c.party.get_inactive_member_ids("698f453d7495f11e1d4d4fc1"),
    )
    assert res == []


async def test_league_get_user_league() -> None:
    res = await check("league.getUserLeague", lambda c: c.league.get_user_league(USER))
    assert res.year_week == "2026-49"
    assert res.league is not None and res.league.group_index == 1739
    assert res.league.members_count == 10
    assert res.me is not None and res.me.rank == 9
    assert len(res.rows) == 3 and res.rows[0].user == "69a6c0424858c3b30133b0d1"
    assert res.place_rewards[0] is not None and res.place_rewards[0].has_badge is True


async def test_mu_league_get_division_counts() -> None:
    res = await check("muLeague.getDivisionCounts", lambda c: c.mu_league.get_division_counts())
    assert res.year_week == "2026-49"
    assert res.mus == [276, 119, 103]


async def test_mu_league_get() -> None:
    res = await check("muLeague.getMuLeague", lambda c: c.mu_league.get(MU))
    assert res.week_ends_at == "2026-12-07T00:00:00.000Z"
    assert res.league is None and res.rows == []


async def test_mu_sponsorship_get_active_by_country() -> None:
    res = await check(
        "muSponsorship.getActiveByCountryPaginated",
        lambda c: c.mu_sponsorship.get_active_by_country(COUNTRY, limit=3),
    )
    assert isinstance(res, MuSponsorshipPage)
    assert res.items == [] and res.mus == {}


async def test_mu_sponsorship_get_active_by_country_parses_mus() -> None:
    page = MuSponsorshipPage.from_response(
        {
            "items": [{"_id": "s1", "mu": "m1", "status": "active", "kickedUsers": []}],
            "mus": {"m1": {"name": "Unit", "membersCount": 4, "hqLevel": 2}},
            "nextCursor": "c",
        }
    )
    assert page.items[0].mu == "m1"
    assert page.mus["m1"].hq_level == 2
    assert page.has_more and page.next_cursor == "c"


async def test_mu_sponsorship_get_by_country() -> None:
    res = await check(
        "muSponsorship.getByCountry", lambda c: c.mu_sponsorship.get_by_country(COUNTRY)
    )
    assert res.active == [] and res.offered == [] and res.past == [] and res.mus == {}


async def test_mu_sponsorship_get_for_mu() -> None:
    res = await check("muSponsorship.getForMu", lambda c: c.mu_sponsorship.get_for_mu(MU))
    assert res is None


async def test_mu_sponsorship_get_sponsorable() -> None:
    res = await check(
        "muSponsorship.getSponsorable", lambda c: c.mu_sponsorship.get_sponsorable(COUNTRY)
    )
    assert len(res) == 2
    assert res[0].id == "69a62a982b9ecc888d7c7c90"
    assert res[0].name == "Black Lotus l" and res[0].members_count == 2


async def test_state_army_expense_get_ledger() -> None:
    res = await check(
        "stateArmyExpense.getLedger",
        lambda c: c.state_army_expense.get_ledger(COUNTRY, limit=3),
    )
    assert isinstance(res, CursorPage)
    assert res.items == []


async def test_state_army_expense_get_overview() -> None:
    res = await check(
        "stateArmyExpense.getOverview",
        lambda c: c.state_army_expense.get_overview(COUNTRY, days=7),
    )
    assert res.by_kind == [] and res.by_unit == [] and res.by_day == []


async def test_ranking_snapshot_get_entity_recent_ranks() -> None:
    res = await check(
        "rankingSnapshot.getEntityRecentRanks",
        lambda c: c.ranking_snapshot.get_entity_recent_ranks(USER),
    )
    assert res.days == ["2026-11-25", "2026-11-26", "2026-11-27"]
    assert res.ranks["userDamages"] == [6702, 6704, 6750]
    assert len(res.ranks) == 13


async def test_ranking_snapshot_get_history() -> None:
    res = await check(
        "rankingSnapshot.getHistory",
        lambda c: c.ranking_snapshot.get_history(USER, RankingType.USER_DAMAGES, "7d"),
    )
    assert len(res) == 3
    assert res[0].day == "2026-11-28" and res[0].rank == 6776
    assert res[0].value == 20094005 and res[0].count == 21304


async def test_ranking_snapshot_get_previous_ranks() -> None:
    res = await check(
        "rankingSnapshot.getPreviousRanks",
        lambda c: c.ranking_snapshot.get_previous_ranks("userDamages", [USER]),
    )
    assert res == {USER: 6952}


async def test_contribution_get_country_unrest() -> None:
    res = await check(
        "contribution.getCountryUnrestContributions",
        lambda c: c.contribution.get_country_unrest(COUNTRY),
    )
    assert res.count == 84 and res.pages == 9 and res.next_page == 2
    assert len(res.results) == 3
    first = res.results[0]
    assert first.id == "6b0e55219b8098fda50f1e5d"
    assert first.user == "6b0231bd043e21f5de7dbc11" and first.resource == "health"


async def test_contribution_get_region() -> None:
    res = await check(
        "contribution.getRegionContributions",
        lambda c: c.contribution.get_region("6813b7039403bc4170a5d68a"),
    )
    assert res.count == 1790 and res.page == 1 and res.limit == 10
    assert res.results[0].region == "6813b7039403bc4170a5d68a"
    assert res.results[0].type == "resistance"


async def test_contribution_populated_user() -> None:
    from warera.models.contribution import Contribution

    c = Contribution.model_validate({"user": {"_id": "u1", "username": "bob"}, "amount": 1})
    assert isinstance(c.user, ContributionUser) and c.user.username == "bob"


async def test_country_diplomacy_get_by_country() -> None:
    res = await check(
        "countryDiplomacy.getByCountry", lambda c: c.country_diplomacy.get_by_country(COUNTRY)
    )
    assert res.sworn_enemy is not None
    assert res.sworn_enemy.enemy == "6813b6d546e731854c7ac865"
    assert res.sworn_enemy.damages_dealt == 6577676
    assert len(res.defensive_pacts) == 3
    assert res.defensive_pacts[0].partner == "6873d0ea1758b40e712b5f16"
