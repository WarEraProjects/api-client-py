"""
All StrEnum classes derived directly from the WarEra API schema v0.24.1-beta.
Import from here to get tab-completion and typo safety on enum values.
"""

from __future__ import annotations

import enum

# Use StrEnum from enum if available (Python 3.11+), otherwise fallback
if hasattr(enum, "StrEnum"):
    from enum import StrEnum  # type: ignore[attr-defined]
else:

    class StrEnum(str, enum.Enum):  # type: ignore[no-redef]
        """Fallback for Python < 3.11."""

        def __str__(self) -> str:
            return str(self.value)


class RequestPriority(StrEnum):  # type: ignore[misc]
    """
    Priority levels for background batch queuing.
    HIGH tasks are surgically injected into the next physical HTTP chunk.
    NORMAL tasks wait for the standard 5ms auto-batch window.
    LOW tasks are accumulated until the chunk fills naturally.
    """

    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


class ArticleType(StrEnum):  # type: ignore[misc]
    DAILY = "daily"
    WEEKLY = "weekly"
    TOP = "top"
    MY = "my"
    SUBSCRIPTIONS = "subscriptions"
    LAST = "last"
    SAVED = "saved"


# ---------------------------------------------------------------------------
# Battle
# ---------------------------------------------------------------------------


class BattleDirection(StrEnum):  # type: ignore[misc]
    FORWARD = "forward"
    BACKWARD = "backward"


class BattleFilter(StrEnum):  # type: ignore[misc]
    ALL = "all"
    YOUR_COUNTRY = "yourCountry"
    YOUR_ENEMIES = "yourEnemies"


# ---------------------------------------------------------------------------
# Battle Ranking
# ---------------------------------------------------------------------------


class BattleRankingDataType(StrEnum):  # type: ignore[misc]
    DAMAGE = "damage"
    POINTS = "points"
    MONEY = "money"


class BattleRankingEntityType(StrEnum):  # type: ignore[misc]
    USER = "user"
    COUNTRY = "country"
    MU = "mu"
    ALLIANCE = "alliance"


class BattleRankingSide(StrEnum):  # type: ignore[misc]
    ATTACKER = "attacker"
    DEFENDER = "defender"
    MERGED = "merged"


# ---------------------------------------------------------------------------
# Event
# ---------------------------------------------------------------------------


class EventType(StrEnum):  # type: ignore[misc]
    WAR_DECLARED = "warDeclared"
    PEACE_AGREEMENT = "peace_agreement"
    BATTLE_OPENED = "battleOpened"
    BATTLE_ENDED = "battleEnded"
    NEW_PRESIDENT = "newPresident"
    REGION_TRANSFER = "regionTransfer"
    PEACE_MADE = "peaceMade"
    COUNTRY_MONEY_TRANSFER = "countryMoneyTransfer"
    DEPOSIT_DISCOVERED = "depositDiscovered"
    DEPOSIT_DEPLETED = "depositDepleted"
    SYSTEM_REVOLT = "systemRevolt"
    BANKRUPTCY = "bankruptcy"
    ALLIANCE_FORMED = "allianceFormed"
    ALLIANCE_BROKEN = "allianceBroken"
    ALLIANCE_MEMBER_JOINED = "allianceMemberJoined"
    ALLIANCE_MEMBER_LEFT = "allianceMemberLeft"
    ALLIANCE_MEMBER_EXCLUDED = "allianceMemberExcluded"
    DEFENSIVE_PACT_FORMED = "defensivePactFormed"
    DEFENSIVE_PACT_BROKEN = "defensivePactBroken"
    REGION_LIBERATED = "regionLiberated"
    STRATEGIC_RESOURCES_RESHUFFLED = "strategicResourcesReshuffled"
    RESISTANCE_INCREASED = "resistanceIncreased"
    RESISTANCE_DECREASED = "resistanceDecreased"
    REVOLUTION_STARTED = "revolutionStarted"
    REVOLUTION_ENDED = "revolutionEnded"
    FINANCED_REVOLT = "financedRevolt"


# ---------------------------------------------------------------------------
# Ranking
# ---------------------------------------------------------------------------


class RankingType(StrEnum):  # type: ignore[misc]
    # Country rankings
    WEEKLY_COUNTRY_DAMAGES = "weeklyCountryDamages"
    WEEKLY_COUNTRY_DAMAGES_PER_CITIZEN = "weeklyCountryDamagesPerCitizen"
    COUNTRY_REGION_DIFF = "countryRegionDiff"
    COUNTRY_DEVELOPMENT = "countryDevelopment"
    COUNTRY_ACTIVE_POPULATION = "countryActivePopulation"
    COUNTRY_DAMAGES = "countryDamages"
    COUNTRY_WEALTH = "countryWealth"
    COUNTRY_BOUNTY = "countryBounty"

    # User rankings
    WEEKLY_USER_DAMAGES = "weeklyUserDamages"
    USER_DAMAGES = "userDamages"
    USER_WEALTH = "userWealth"
    USER_LEVEL = "userLevel"
    USER_REFERRALS = "userReferrals"
    USER_MERCENARY_EARNINGS = "userMercenaryEarnings"
    USER_MILESTONE_TIERS = "userMilestoneTiers"
    USER_MISSIONS_CLAIMED = "userMissionsClaimed"
    USER_WELCOME_GIFTS = "userWelcomeGifts"
    USER_SUBSCRIBERS = "userSubscribers"
    USER_TERRAIN = "userTerrain"
    USER_PREMIUM_MONTHS = "userPremiumMonths"
    USER_PREMIUM_GIFTS = "userPremiumGifts"
    USER_CASES_OPENED = "userCasesOpened"
    USER_GEMS_PURCHASED = "userGemsPurchased"
    USER_BOUNTY = "userBounty"
    USER_SKINS_OWNED = "userSkinsOwned"

    # Military unit rankings
    MU_WEEKLY_DAMAGES = "muWeeklyDamages"
    MU_DAMAGES = "muDamages"
    MU_TERRAIN = "muTerrain"
    MU_WEALTH = "muWealth"
    MU_BOUNTY = "muBounty"
    MU_REPUTATION = "muReputation"
    MU_MERCENARY_EARNINGS = "muMercenaryEarnings"

    # Alliance rankings
    ALLIANCE_INITIAL_DEVELOPMENT = "allianceInitialDevelopment"
    ALLIANCE_DEVELOPMENT = "allianceDevelopment"
    ALLIANCE_WEEKLY_DAMAGES = "allianceWeeklyDamages"
    ALLIANCE_DAMAGES = "allianceDamages"
    ALLIANCE_POPULATION = "alliancePopulation"
    ALLIANCE_WEEKLY_DAMAGES_PER_CITIZEN = "allianceWeeklyDamagesPerCitizen"


# ---------------------------------------------------------------------------
# Transaction
# ---------------------------------------------------------------------------


class TransactionType(StrEnum):  # type: ignore[misc]
    APPLICATION_FEE = "applicationFee"
    TRADING = "trading"
    ITEM_MARKET = "itemMarket"
    WAGE = "wage"
    DONATION = "donation"
    ARTICLE_TIP = "articleTip"
    OPEN_CASE = "openCase"
    CRAFT_ITEM = "craftItem"
    DISMANTLE_ITEM = "dismantleItem"
    BATTLE_LOOT = "battleLoot"
    COUNTRY_MONEY_TRANSFER = "countryMoneyTransfer"


# ---------------------------------------------------------------------------
# Upgrade
# ---------------------------------------------------------------------------


class UpgradeType(StrEnum):  # type: ignore[misc]
    BUNKER = "bunker"
    BASE = "base"
    PACIFICATION_CENTER = "pacificationCenter"
    STORAGE = "storage"
    AUTOMATED_ENGINE = "automatedEngine"
    BREAK_ROOM = "breakRoom"
    HEADQUARTERS = "headquarters"
    DORMITORIES = "dormitories"


# ---------------------------------------------------------------------------
# Mercenary Contract Auction
# ---------------------------------------------------------------------------


class MercenaryAuctionStatus(StrEnum):  # type: ignore[misc]
    ACTIVE = "active"
    WON = "won"
    EXPIRED_NO_BIDS = "expiredNoBids"
    EXPIRED_BATTLE = "expiredBattle"
    EXPIRED_ROUND = "expiredRound"
    CANCELLED = "cancelled"
    TERMINATED = "terminated"


# ---------------------------------------------------------------------------
# Battle Order
# ---------------------------------------------------------------------------


class BattleOrderSide(StrEnum):  # type: ignore[misc]
    ATTACKER = "attacker"
    DEFENDER = "defender"


# ---------------------------------------------------------------------------
# Action Log
# ---------------------------------------------------------------------------


class ActionLogActionType(StrEnum):  # type: ignore[misc]
    SET_ORDER = "setOrder"
    UNSET_ORDER = "unsetOrder"
    UPDATE_ORDER = "updateOrder"
    SET_MERCENARY_CONTRACTS = "setMercenaryContracts"
    REMOVE_MERCENARY_CONTRACT = "removeMercenaryContract"
    CREATE_MERCENARY_CONTRACT_PROPOSAL = "createMercenaryContractProposal"
    CANCEL_MERCENARY_CONTRACT_PROPOSAL = "cancelMercenaryContractProposal"
    ACCEPT_MERCENARY_CONTRACT = "acceptMercenaryContract"
    CANCEL_MERCENARY_CONTRACT = "cancelMercenaryContract"
    COMPLETE_MERCENARY_CONTRACT = "completeMercenaryContract"
    CHANGED_USERNAME = "changedUsername"
    CHANGED_CITIZENSHIP = "changedCitizenship"
    CHANGED_DESCRIPTION = "changedDescription"
    INCREASE_RESISTANCE = "increaseResistance"
    DECREASE_RESISTANCE = "decreaseResistance"
    CLAIM_MISSION_XP = "claimMissionXp"
    CLAIM_FINISHED_MISSION_XP = "claimFinishedMissionXp"


# ---------------------------------------------------------------------------
# Market & Items
# ---------------------------------------------------------------------------


class ItemCode(StrEnum):  # type: ignore[misc]
    AMMO = "ammo"
    BOOTS1 = "boots1"
    BOOTS2 = "boots2"
    BOOTS3 = "boots3"
    BOOTS4 = "boots4"
    BOOTS5 = "boots5"
    BOOTS6 = "boots6"
    BREAD = "bread"
    CASE1 = "case1"
    CASE2 = "case2"
    CHEST1 = "chest1"
    CHEST2 = "chest2"
    CHEST3 = "chest3"
    CHEST4 = "chest4"
    CHEST5 = "chest5"
    CHEST6 = "chest6"
    COCA = "coca"
    COCAIN = "cocain"
    CONCRETE = "concrete"
    COOKED_FISH = "cookedFish"
    FISH = "fish"
    GLOVES1 = "gloves1"
    GLOVES2 = "gloves2"
    GLOVES3 = "gloves3"
    GLOVES4 = "gloves4"
    GLOVES5 = "gloves5"
    GLOVES6 = "gloves6"
    GRAIN = "grain"
    GUN = "gun"
    HEAVY_AMMO = "heavyAmmo"
    HELMET1 = "helmet1"
    HELMET2 = "helmet2"
    HELMET3 = "helmet3"
    HELMET4 = "helmet4"
    HELMET5 = "helmet5"
    HELMET6 = "helmet6"
    IRON = "iron"
    JET = "jet"
    KNIFE = "knife"
    LEAD = "lead"
    LIGHT_AMMO = "lightAmmo"
    LIMESTONE = "limestone"
    LIVESTOCK = "livestock"
    OIL = "oil"
    PANTS1 = "pants1"
    PANTS2 = "pants2"
    PANTS3 = "pants3"
    PANTS4 = "pants4"
    PANTS5 = "pants5"
    PANTS6 = "pants6"
    PAPER = "paper"
    PETROLEUM = "petroleum"
    RIFLE = "rifle"
    SCRAPS = "scraps"
    SNIPER = "sniper"
    STEAK = "steak"
    STEEL = "steel"
    TANK = "tank"
    WOOD = "wood"


# ---------------------------------------------------------------------------
# Sorting
# ---------------------------------------------------------------------------


class SortBy(StrEnum):  # type: ignore[misc]
    BUDGET = "budget"
    CREATED_AT = "createdAt"
    CURRENT_PER_K = "currentPerK"
    DURATION = "duration"
    EXPIRES_AT = "expiresAt"
    MINIMUM_DAMAGE = "minimumDamage"


class SortOrder(StrEnum):  # type: ignore[misc]
    ASC = "asc"
    DESC = "desc"


class StateArmyExpenseKind(StrEnum):  # type: ignore[misc]
    HQ_OIL = "hqOil"
    CONTRACT = "contract"
    SPONSOR_LAW = "sponsorLaw"
    REVOKE_LAW = "revokeLaw"


class RankingHistoryRange(StrEnum):  # type: ignore[misc]
    DAYS_7 = "7d"
    DAYS_30 = "30d"
    DAYS_90 = "90d"
    YEAR_1 = "1y"
