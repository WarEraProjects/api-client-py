"""Contract tests: polls, articles, article interactions, gifts/shop, giveaways, tournaments, users."""

from __future__ import annotations

from tests.contract._harness import check
from warera.models.common import CursorPage

POLL_ID = "6b1379fae4b878cb54b24400"
ARTICLE_ID = "6b1396aa4b8642f1cad9f6cf"
COUNTRY_ID = "6813b6d546e731854c7ac85c"
DROP_ID = "6b1301330ded92ece3dd4841"
TOURNAMENT_ID = "6b0cbc85f81afd59ff9cfba0"
TEAM_ID = "6b1300ce7da99c08dc45fbe1"
USER_ID = "6b1378446fb909c72ed79ab8"


# --- poll ---------------------------------------------------------------------


async def test_poll_get() -> None:
    poll = await check("poll.getPoll", lambda c: c.poll.get(POLL_ID))
    assert poll.id == POLL_ID
    assert poll.total_voters == 7
    assert poll.options[0].id == 0 and poll.options[0].votes == 5
    assert poll.article == "6b137a340ded92ece31a103b"


async def test_poll_get_voters() -> None:
    page = await check("poll.getPollVoters", lambda c: c.poll.get_voters(POLL_ID, 0, limit=3))
    assert isinstance(page, CursorPage)
    assert len(page.items) == 3
    assert page.items[0].user == "69a738d8df5814a03536ed6b"
    assert page.items[0].options == [0]
    assert page.next_cursor is not None


# --- article ------------------------------------------------------------------


async def test_article_get() -> None:
    article = await check("article.getArticleById", lambda c: c.article.get(ARTICLE_ID))
    assert article.id == ARTICLE_ID
    assert article.stats is not None and article.stats.tips == 3
    assert article.publish_paper_cost == 15


async def test_article_get_lite() -> None:
    article = await check("article.getArticleLiteById", lambda c: c.article.get_lite(ARTICLE_ID))
    assert article.id == ARTICLE_ID
    assert article.stats is not None and article.stats.views == 22


async def test_article_get_paginated() -> None:
    page = await check(
        "article.getArticlesPaginated", lambda c: c.article.get_paginated("last", limit=3)
    )
    assert len(page.items) == 3
    assert page.items[0].id == "6b139980e1900a30ca049987"
    assert page.next_cursor is not None


async def test_article_get_pinned() -> None:
    pinned = await check("article.getPinnedArticles", lambda c: c.article.get_pinned())
    assert pinned == []


async def test_article_get_welcome_by_country() -> None:
    article = await check(
        "article.getWelcomeArticleByCountryId",
        lambda c: c.article.get_welcome_by_country(COUNTRY_ID),
    )
    assert article is None


# --- articleInteraction -------------------------------------------------------


async def test_article_interaction_get_likers() -> None:
    rows = await check(
        "articleInteraction.getArticleLikers",
        lambda c: c.article_interaction.get_likers(ARTICLE_ID),
    )
    assert len(rows) == 2
    assert rows[0].user_id == "6b055418179854eeca1a3889"
    assert rows[0].created_at == "2026-12-05T04:45:24.633Z"


async def test_article_interaction_get_dislikers() -> None:
    rows = await check(
        "articleInteraction.getArticleDislikers",
        lambda c: c.article_interaction.get_dislikers(ARTICLE_ID),
    )
    assert rows == []


async def test_article_interaction_get_tippers() -> None:
    rows = await check(
        "articleInteraction.getArticleTippers",
        lambda c: c.article_interaction.get_tippers(ARTICLE_ID),
    )
    assert len(rows) == 3
    assert rows[0].user_id == "6a693178eb87621547916053"


async def test_article_interaction_get_gem_tippers() -> None:
    rows = await check(
        "articleInteraction.getArticleGemTippers",
        lambda c: c.article_interaction.get_gem_tippers(ARTICLE_ID),
    )
    assert rows == []


# --- assetSale / shop ---------------------------------------------------------


async def test_asset_sale_get_last_skin_gifts() -> None:
    gifts = await check("assetSale.getLastSkinGifts", lambda c: c.asset_sale.get_last_skin_gifts())
    assert len(gifts) == 3
    assert gifts[0].gifted_to == "699679e34f89f5df12e44265"
    assert gifts[1].skins[2].key == "femboyRifle" and gifts[1].skins[2].slot == "rifle"


async def test_shop_get_last_gifts() -> None:
    gifts = await check("shop.getLastGifts", lambda c: c.shop.get_last_gifts())
    assert len(gifts) == 3
    assert gifts[0].id == "6b138053dcfa3e6b750f06b7"
    assert gifts[0].gifted_by == "69f9439befb1bfca84e17ab7"


async def test_shop_get_subscribed_users() -> None:
    users = await check("shop.getSubscribedUsers", lambda c: c.shop.get_subscribed_users())
    assert users[0].id == "6a9c64247d02813357041a21"
    assert users[0].subscription_date == "2026-12-05T02:54:37.865Z"


async def test_shop_get_top_gift_givers() -> None:
    givers = await check("shop.getTopGiftGivers", lambda c: c.shop.get_top_gift_givers())
    assert givers[0].id == "6a33160cd20284bc2140ae74"
    assert givers[0].gift_count == 11


# --- subGiftDrop / giveaway ---------------------------------------------------


async def test_sub_gift_drop_get_view() -> None:
    drop = await check("subGiftDrop.getView", lambda c: c.sub_gift_drop.get_view(DROP_ID))
    assert drop.drop_id == DROP_ID
    assert drop.prize == "supporterPlan" and drop.count == 5
    assert drop.entrants_count == 47
    assert len(drop.recent_entrant_ids) == 3


async def test_sub_gift_drop_get_entrants() -> None:
    page = await check(
        "subGiftDrop.getEntrants", lambda c: c.sub_gift_drop.get_entrants(DROP_ID, limit=3)
    )
    assert len(page.items) == 3
    assert page.items[0].user == "6aff9dd7dd70e20148252e3c"
    assert page.next_cursor is not None


async def test_giveaway_get_paginated() -> None:
    page = await check("giveaway.getManyPaginated", lambda c: c.giveaway.get_paginated(limit=3))
    assert len(page.items) == 3
    first = page.items[0]
    assert first.id == "6b0cbc86c170e6108a20861f"
    assert first.prize == {"case1": 30}
    assert first.winners_quantity == 5


# --- tournament ---------------------------------------------------------------


async def test_tournament_get_paginated() -> None:
    page = await check("tournament.getManyPaginated", lambda c: c.tournament.get_paginated(limit=3))
    assert len(page.items) == 3
    first = page.items[0]
    assert first.id == TOURNAMENT_ID
    assert first.rounds["2"].matches[0].predecessors is not None
    assert page.next_cursor is not None


async def test_tournament_get_last_tournament() -> None:
    t = await check("tournament.getLastTournament", lambda c: c.tournament.get_last_tournament())
    assert t.id == TOURNAMENT_ID
    assert t.team_count == 8
    assert t.rounds["1"].matches[0].battle == "6b1300cf7da99c08dc45fc16"


async def test_tournament_get_by_id() -> None:
    t = await check("tournament.getById", lambda c: c.tournament.get_by_id(TOURNAMENT_ID))
    assert t.id == TOURNAMENT_ID
    assert t.skill_key == "criticalDamages"


async def test_tournament_get_team_by_id() -> None:
    team = await check("tournamentTeam.getById", lambda c: c.tournament.get_team_by_id(TEAM_ID))
    assert team.id == TEAM_ID
    assert team.tournament == TOURNAMENT_ID
    assert team.estimated_users == 64853


async def test_tournament_get_teams_by_tournament() -> None:
    teams = await check(
        "tournamentTeam.getByTournamentId",
        lambda c: c.tournament.get_teams_by_tournament(TOURNAMENT_ID),
    )
    assert teams[0].id == TEAM_ID
    assert all(t.tournament == TOURNAMENT_ID for t in teams)


# --- user ---------------------------------------------------------------------


async def test_user_get_by_id() -> None:
    user = await check("user.getUserById", lambda c: c.user.get_by_id(USER_ID))
    assert user.id == USER_ID
    assert user.username == "EdmanLaraLocochon"
    assert user.country == COUNTRY_ID


async def test_user_get_lite() -> None:
    user = await check("user.getUserLite", lambda c: c.user.get_lite(USER_ID))
    assert user.id == USER_ID
    assert user.leveling is not None and user.leveling.level == 1


async def test_user_get_by_country() -> None:
    page = await check(
        "user.getUsersByCountry", lambda c: c.user.get_by_country(COUNTRY_ID, limit=3)
    )
    # Items now only carry {_id, createdAt} (API change).
    assert len(page.items) == 3
    assert page.items[0].id == USER_ID
    assert page.items[0].created_at == "2026-12-05T02:34:44.202Z"


async def test_user_get_skills() -> None:
    sheet = await check(
        "user.getUserSkills", lambda c: c.user.get_skills("6a762d9a9b7e078fa64c5782")
    )
    assert sheet.id == "6a762d9a9b7e078fa64c5782"
    assert sheet.skills is not None and sheet.skills.attack is not None
    assert sheet.skills.attack.total == 371
    assert sheet.leveling is not None and sheet.leveling.level == 40
    assert sheet.dates is not None and sheet.dates.last_skills_reset_at is not None


async def test_user_get_today_claim_count() -> None:
    count = await check("user.getTodayClaimCount", lambda c: c.user.get_today_claim_count())
    assert count == 7905
