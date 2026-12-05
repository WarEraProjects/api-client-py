"""
warera-client — Python client for the WarEra tRPC API

Quick start:
    import asyncio
    from warera import WareraClient

    async def main():
        async with WareraClient(api_key="YOUR_KEY") as client:
            user = await client.user.get_by_id("12345")
            print(user.username)

    asyncio.run(main())

Sync:
    from warera.sync import WareraClient
    client = WareraClient(api_key="YOUR_KEY")
    user = client.user.get_by_id("12345")
"""

import typing

from ._cancellation import CancellationScope
from ._enums import (
    ActionLogActionType,
    ArticleType,
    BattleDirection,
    BattleFilter,
    BattleOrderSide,
    BattleRankingDataType,
    BattleRankingEntityType,
    BattleRankingSide,
    EventType,
    MercenaryAuctionStatus,
    RankingType,
    RequestPriority,
    TransactionType,
    UpgradeType,
)
from ._http import RetryInfo
from .cache_backends import CacheBackend, MemoryCacheBackend, SQLiteCacheBackend
from .client import WareraClient
from .exceptions import (
    WareraBatchError,
    WareraError,
    WareraForbiddenError,
    WareraHTTPError,
    WareraNotFoundError,
    WareraRateLimitError,
    WareraServerError,
    WareraUnauthorizedError,
    WareraValidationError,
)
from .models import (
    ActionLog,
    Alliance,
    AllianceMemberCountry,
    AllianceRankingEntry,
    AllianceRankings,
    Article,
    ArticleInteraction,
    ArticleLite,
    ArticleStats,
    BadgeReward,
    BadgeRewardWithMetadata,
    BadgeRewardWithPreserve,
    BarSkillLevels,
    BarSkillLevelZero,
    BarSkillTrack,
    BattleLive,
    BattleLiveBattle,
    BattleLiveRound,
    BattleLootPoolItem,
    BattleLootSummary,
    BattleOrder,
    BattleRankingEntry,
    BattleSide,
    BattleStats,
    BattleTickPoints,
    Company,
    CompanyActiveUpgradeLevels,
    CompanyDates,
    CongressSeat,
    Contribution,
    ContributionPage,
    ContributionUser,
    Country,
    CountryDates,
    CountryDefensivePact,
    CountryDiplomacy,
    CountryRankings,
    CountryStrategicBonuses,
    CountryStrategicResourceMap,
    CountryStrategicResources,
    CountrySwornEnemy,
    CountryTaxes,
    CountryUnrest,
    CursorPage,
    Donation,
    DonationTotals,
    Election,
    ElectionCandidate,
    ElectionList,
    Employee,
    EmployeeCharmLuck,
    EmployeeCompanyHourly,
    EmployeeCompanyRoster,
    EmployeeEstimate,
    EmployeeEvent,
    EmployeeEventAppliedEffect,
    EmployeeEventCastMember,
    EmployeeEventChanceLine,
    EmployeeEventCost,
    EmployeeEventModifier,
    EmployeeEventOption,
    EmployeeEventOutcome,
    EmployeeGainedTrait,
    EmployeeHappinessBreakdown,
    EmployeeHappinessContribution,
    EmployeeProductionBonus,
    EmployeeProductionBonusContribution,
    EmployeeStatBreakdown,
    EmployeeStatContribution,
    EmployeeStats,
    EmployeeToolItem,
    EmployeeToolStatus,
    EmployeeTrainingHistoryEntry,
    EmployeeTrainingOutcome,
    EmployeeTrait,
    EmployeeWork,
    EmployeeWorkforceSummary,
    EmployeeWorkTool,
    Equipment,
    EquipmentSkills,
    Event,
    GameConfig,
    GameConfigAlliance,
    GameConfigBadges,
    GameConfigBattle,
    GameConfigCitizenshipApplication,
    GameConfigCompany,
    GameConfigCountry,
    GameConfigElection,
    GameConfigGovernment,
    GameConfigGovernmentAnnouncement,
    GameConfigItems,
    GameConfigLaw,
    GameConfigLoot,
    GameConfigMercenaryContract,
    GameConfigMission,
    GameConfigMu,
    GameConfigNewspaper,
    GameConfigOrg,
    GameConfigParty,
    GameConfigReferral,
    GameConfigRegion,
    GameConfigSkills,
    GameConfigSubSkinReward,
    GameConfigUnrest,
    GameConfigUpgrade,
    GameConfigUpgradesConfig,
    GameConfigUser,
    GameConfigWorker,
    GameDates,
    GameStatHolderCount,
    GiftedSkin,
    Giveaway,
    Government,
    GovernmentDates,
    GovernmentMinister,
    Hit,
    ItemAmmo,
    ItemBoots,
    ItemBread,
    ItemCase,
    ItemChestOrPants,
    ItemCocain,
    ItemConcrete,
    ItemCookedFish,
    ItemDepositResource,
    ItemDynamicStatsArmor,
    ItemDynamicStatsCriticalDamages,
    ItemDynamicStatsDodge,
    ItemDynamicStatsPrecision,
    ItemDynamicStatsWeaponBase,
    ItemFlatStatsCocain,
    ItemFlatStatsHealthRegen,
    ItemFlatStatsPercentAttack,
    ItemGloves,
    ItemHeavyAmmo,
    ItemHelmet,
    ItemIconComponent,
    ItemOffer,
    ItemOil,
    ItemPaper,
    ItemPrice,
    ItemProductionNeedsCoca,
    ItemProductionNeedsFish,
    ItemProductionNeedsGrain,
    ItemProductionNeedsIron,
    ItemProductionNeedsLead,
    ItemProductionNeedsLimestone,
    ItemProductionNeedsLivestock,
    ItemProductionNeedsPetroleum,
    ItemProductionNeedsWood,
    ItemRawResource,
    ItemRifleLike,
    ItemScraps,
    ItemSteak,
    ItemSteel,
    ItemTradingHistory,
    ItemTradingValue,
    ItemWeaponMeleeOrHeavy,
    ItemWood,
    LawActionCost,
    LawActionCostAndMaintenance,
    LawSendMoneyToCountry,
    LeagueGroup,
    LeagueMe,
    LeagueReward,
    LeagueRow,
    Manager,
    ManagerOffer,
    ManagerOfferAllowedRange,
    ManagerOfferWageStats,
    MapAttackLine,
    MapData,
    MapDynamicData,
    MapFeatureCollection,
    MapGeometryCollection,
    MapOverseasLink,
    MapOverseasLinkProperties,
    MapTopology,
    MapTransform,
    MercenaryAuctionConfig,
    MercenaryContractAuction,
    MercenaryContractAuctionBid,
    MercenaryContractAuctionBidEligibility,
    MercenaryReputationConfig,
    MergingCostByRarity,
    MilitaryUnit,
    MissionRerollCostByLevel,
    MissionRewardByPeriod,
    MissionRewardConfig,
    MuActiveUpgradeLevels,
    MuLeague,
    MuLeagueDivisionCounts,
    MuLeagueGroup,
    MuLeagueMe,
    MuLeagueRow,
    MuLeagueShare,
    MuLeagueShareReward,
    MuLeagueShareRewardItems,
    MuLeveling,
    MuMember,
    MuRankings,
    MuReputationBuyStatus,
    MuRoles,
    MuSponsorship,
    MuSponsorshipPage,
    MuSponsorshipsByCountry,
    Party,
    PartyEthics,
    Poll,
    PollOption,
    PollVote,
    PrivateMercenaryDamage,
    RankingDetail,
    RankingEntry,
    RankingInfo,
    RankingPage,
    RankingSnapshotDay,
    RecentRanks,
    Region,
    RegionActiveUpgradeLevels,
    RegionDates,
    RegionDeposit,
    RegionIncome,
    RegionResourceBonusByTier,
    RegionStats,
    RegionUpgrade,
    RegionUpgradeConstruction,
    RegionUpgradesV2,
    ReprMixin,
    Round,
    RoundLive,
    RoundSide,
    SearchResult,
    SearchResults,
    ShopGift,
    ShopGiftGiver,
    ShopSubscribedUser,
    SideAmounts,
    SkillDetail,
    SkillLevel,
    SkillLevels,
    SkillLevelZero,
    SkillTrack,
    SkinGift,
    SponsorableMu,
    SponsoredMu,
    StateArmyExpenseDayTotal,
    StateArmyExpenseEntry,
    StateArmyExpenseOverview,
    StateArmyExpenseTotal,
    StateArmyExpenseUnitTotal,
    StrategicResourceBonuses,
    SubGiftDropEntrant,
    SubGiftDropView,
    Tournament,
    TournamentMatch,
    TournamentMatchPredecessors,
    TournamentRegistered,
    TournamentRound,
    TournamentTeam,
    TradingOrder,
    Transaction,
    Upgrade,
    UpgradeConfigAttackBonusStats,
    UpgradeConfigAutomatedEngine,
    UpgradeConfigBase,
    UpgradeConfigBaseLevel,
    UpgradeConfigBaseLevels,
    UpgradeConfigBreakRoom,
    UpgradeConfigBreakRoomLevel,
    UpgradeConfigBreakRoomLevels,
    UpgradeConfigBreakRoomStats,
    UpgradeConfigBunker,
    UpgradeConfigBunkerLevel,
    UpgradeConfigBunkerLevels,
    UpgradeConfigDefenseBonusStats,
    UpgradeConfigDormitories,
    UpgradeConfigDormitoriesLevel,
    UpgradeConfigDormitoriesLevels,
    UpgradeConfigDormitoriesStats,
    UpgradeConfigHeadquarters,
    UpgradeConfigHeadquartersLevel,
    UpgradeConfigHeadquartersLevels,
    UpgradeConfigPacificationCenter,
    UpgradeConfigPacificationCenterLevel,
    UpgradeConfigPacificationCenterLevels,
    UpgradeConfigPacificationCenterStats,
    UpgradeConfigStorage,
    UpgradeConfigStorageCapacityLevel,
    UpgradeConfigStorageCapacityLevels,
    UpgradeConfigStorageCapacityStats,
    UpgradeConfigStorageLevel,
    UpgradeConfigStorageLevels,
    UpgradeConfigStorageStats,
    UpgradeConstruction,
    User,
    UserDailyReward,
    UserDates,
    UserEquipment,
    UserEquipmentSets,
    UserInfos,
    UserLeague,
    UserLeveling,
    UserLite,
    UserLiteDates,
    UserMissions,
    UserMissionsClaimedAt,
    UserPreferences,
    UserRankings,
    UserSkills,
    UserSkillsDates,
    UserSkillSheet,
    UserStats,
    UserStatsCase1,
    UserStatsCase1ByRarity,
    UserStatsWealth,
    War,
    WareraModel,
    WarSide,
    WorkStats,
)
from .telemetry import TelemetryHooks

if typing.TYPE_CHECKING:
    from .resources.action_log import ActionLogResource
    from .resources.alliance import AllianceResource
    from .resources.article import ArticleResource
    from .resources.article_interaction import ArticleInteractionResource
    from .resources.asset_sale import AssetSaleResource
    from .resources.battle import BattleResource
    from .resources.battle_loot_summary import BattleLootSummaryResource
    from .resources.battle_order import BattleOrderResource
    from .resources.battle_ranking import BattleRankingResource
    from .resources.company import CompanyResource
    from .resources.contribution import ContributionResource
    from .resources.country import CountryResource
    from .resources.country_diplomacy import CountryDiplomacyResource
    from .resources.donation import DonationResource
    from .resources.election import ElectionResource
    from .resources.employee import EmployeeResource
    from .resources.employee_event import EmployeeEventResource
    from .resources.event import EventResource
    from .resources.game_config import GameConfigResource
    from .resources.game_stat import GameStatResource
    from .resources.giveaway import GiveawayResource
    from .resources.government import GovernmentResource
    from .resources.inventory import InventoryResource
    from .resources.item_trading import ItemTradingResource
    from .resources.league import LeagueResource
    from .resources.manager import ManagerResource
    from .resources.manager_offer import ManagerOfferResource
    from .resources.map import MapResource
    from .resources.mercenary_contract_auction import MercenaryContractAuctionResource
    from .resources.mu import MUResource
    from .resources.mu_league import MuLeagueResource
    from .resources.mu_member import MuMemberResource
    from .resources.mu_sponsorship import MuSponsorshipResource
    from .resources.party import PartyResource
    from .resources.poll import PollResource
    from .resources.ranking import RankingResource
    from .resources.ranking_snapshot import RankingSnapshotResource
    from .resources.region import RegionResource
    from .resources.round_ import RoundResource
    from .resources.search import SearchResource
    from .resources.shop import ShopResource
    from .resources.state_army_expense import StateArmyExpenseResource
    from .resources.sub_gift_drop import SubGiftDropResource
    from .resources.tournament import TournamentResource
    from .resources.transaction import TransactionResource
    from .resources.upgrade import UpgradeResource
    from .resources.upgrade_construction import UpgradeConstructionResource
    from .resources.user import UserResource
    from .resources.war import WarResource
    from .resources.work import WorkResource

    action_log: ActionLogResource
    alliance: AllianceResource
    article: ArticleResource
    article_interaction: ArticleInteractionResource
    asset_sale: AssetSaleResource
    battle: BattleResource
    battle_loot_summary: BattleLootSummaryResource
    battle_order: BattleOrderResource
    battle_ranking: BattleRankingResource
    company: CompanyResource
    contribution: ContributionResource
    country: CountryResource
    country_diplomacy: CountryDiplomacyResource
    donation: DonationResource
    election: ElectionResource
    employee: EmployeeResource
    employee_event: EmployeeEventResource
    event: EventResource
    game_config: GameConfigResource
    game_stat: GameStatResource
    giveaway: GiveawayResource
    government: GovernmentResource
    inventory: InventoryResource
    item_trading: ItemTradingResource
    league: LeagueResource
    manager: ManagerResource
    manager_offer: ManagerOfferResource
    map: MapResource
    mercenary_contract_auction: MercenaryContractAuctionResource
    mu: MUResource
    mu_league: MuLeagueResource
    mu_member: MuMemberResource
    mu_sponsorship: MuSponsorshipResource
    party: PartyResource
    poll: PollResource
    ranking: RankingResource
    ranking_snapshot: RankingSnapshotResource
    region: RegionResource
    round: RoundResource
    search: SearchResource
    shop: ShopResource
    state_army_expense: StateArmyExpenseResource
    sub_gift_drop: SubGiftDropResource
    tournament: TournamentResource
    transaction: TransactionResource
    upgrade: UpgradeResource
    upgrade_construction: UpgradeConstructionResource
    user: UserResource
    war: WarResource
    work: WorkResource


_default_client: WareraClient | None = None
api_key: str | None = None


def set_api_key(key: str) -> None:
    """Configure the global API key for the module-level client."""
    global api_key, _default_client
    api_key = key
    if _default_client is not None:
        _default_client._http._api_key = key


def get_client() -> WareraClient:
    """Get or create the global WareraClient."""
    global _default_client
    if _default_client is None:
        _default_client = WareraClient(api_key=api_key)
    return _default_client


async def validate_api_key() -> bool:
    """
    Check whether the configured API key is accepted by the server.

    Returns ``True`` if the key is valid, ``False`` if no key is configured
    or the server rejected it. Typical flow::

        warera.set_api_key("...")
        if not await warera.validate_api_key():
            raise SystemExit("invalid WarEra API key")
    """
    return await get_client().validate_api_key()


def __getattr__(name: str) -> typing.Any:
    from .client import resource_classes

    if name in resource_classes():
        return getattr(get_client(), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__version__ = "0.3.0"

__all__ = [
    "ArticleInteraction",
    "ArticleStats",
    "BadgeReward",
    "BadgeRewardWithMetadata",
    "BadgeRewardWithPreserve",
    "BarSkillLevelZero",
    "BarSkillLevels",
    "BarSkillTrack",
    "BattleLiveBattle",
    "BattleLiveRound",
    "BattleSide",
    "BattleStats",
    "BattleTickPoints",
    "CompanyActiveUpgradeLevels",
    "CompanyDates",
    "CongressSeat",
    "Contribution",
    "ContributionPage",
    "ContributionUser",
    "CountryDates",
    "CountryDefensivePact",
    "CountryDiplomacy",
    "CountrySwornEnemy",
    "ElectionList",
    "Employee",
    "EmployeeCharmLuck",
    "EmployeeCompanyHourly",
    "EmployeeCompanyRoster",
    "EmployeeEstimate",
    "EmployeeEvent",
    "EmployeeEventAppliedEffect",
    "EmployeeEventCastMember",
    "EmployeeEventChanceLine",
    "EmployeeEventCost",
    "EmployeeEventModifier",
    "EmployeeEventOption",
    "EmployeeEventOutcome",
    "EmployeeGainedTrait",
    "EmployeeHappinessBreakdown",
    "EmployeeHappinessContribution",
    "EmployeeProductionBonus",
    "EmployeeProductionBonusContribution",
    "EmployeeStatBreakdown",
    "EmployeeStatContribution",
    "EmployeeStats",
    "EmployeeToolItem",
    "EmployeeToolStatus",
    "EmployeeTrainingHistoryEntry",
    "EmployeeTrainingOutcome",
    "EmployeeTrait",
    "EmployeeWork",
    "EmployeeWorkTool",
    "EmployeeWorkforceSummary",
    "GameConfigAlliance",
    "GameConfigBadges",
    "GameConfigBattle",
    "GameConfigCitizenshipApplication",
    "GameConfigCompany",
    "GameConfigCountry",
    "GameConfigElection",
    "GameConfigGovernment",
    "GameConfigGovernmentAnnouncement",
    "GameConfigItems",
    "GameConfigLaw",
    "GameConfigLoot",
    "GameConfigMercenaryContract",
    "GameConfigMission",
    "GameConfigMu",
    "GameConfigNewspaper",
    "GameConfigOrg",
    "GameConfigParty",
    "GameConfigReferral",
    "GameConfigRegion",
    "GameConfigSkills",
    "GameConfigSubSkinReward",
    "GameConfigUnrest",
    "GameConfigUpgrade",
    "GameConfigUpgradesConfig",
    "GameConfigUser",
    "GameConfigWorker",
    "GameStatHolderCount",
    "GiftedSkin",
    "Giveaway",
    "GovernmentMinister",
    "ItemAmmo",
    "ItemBoots",
    "ItemBread",
    "ItemCase",
    "ItemChestOrPants",
    "ItemCocain",
    "ItemConcrete",
    "ItemCookedFish",
    "ItemDepositResource",
    "ItemDynamicStatsArmor",
    "ItemDynamicStatsCriticalDamages",
    "ItemDynamicStatsDodge",
    "ItemDynamicStatsPrecision",
    "ItemDynamicStatsWeaponBase",
    "ItemFlatStatsCocain",
    "ItemFlatStatsHealthRegen",
    "ItemFlatStatsPercentAttack",
    "ItemGloves",
    "ItemHeavyAmmo",
    "ItemHelmet",
    "ItemIconComponent",
    "ItemOil",
    "ItemPaper",
    "ItemProductionNeedsCoca",
    "ItemProductionNeedsFish",
    "ItemProductionNeedsGrain",
    "ItemProductionNeedsIron",
    "ItemProductionNeedsLead",
    "ItemProductionNeedsLimestone",
    "ItemProductionNeedsLivestock",
    "ItemProductionNeedsPetroleum",
    "ItemProductionNeedsWood",
    "ItemRawResource",
    "ItemRifleLike",
    "ItemScraps",
    "ItemSteak",
    "ItemSteel",
    "ItemTradingHistory",
    "ItemTradingValue",
    "ItemWeaponMeleeOrHeavy",
    "ItemWood",
    "LawActionCost",
    "LawActionCostAndMaintenance",
    "LawSendMoneyToCountry",
    "LeagueGroup",
    "LeagueMe",
    "LeagueReward",
    "LeagueRow",
    "Manager",
    "ManagerOffer",
    "ManagerOfferAllowedRange",
    "ManagerOfferWageStats",
    "MapAttackLine",
    "MapData",
    "MapDynamicData",
    "MapFeatureCollection",
    "MapGeometryCollection",
    "MapOverseasLink",
    "MapOverseasLinkProperties",
    "MapTopology",
    "MapTransform",
    "MercenaryAuctionConfig",
    "MercenaryContractAuctionBidEligibility",
    "MercenaryReputationConfig",
    "MergingCostByRarity",
    "MissionRerollCostByLevel",
    "MissionRewardByPeriod",
    "MissionRewardConfig",
    "MuLeague",
    "MuLeagueDivisionCounts",
    "MuLeagueGroup",
    "MuLeagueMe",
    "MuLeagueRow",
    "MuLeagueShare",
    "MuLeagueShareReward",
    "MuLeagueShareRewardItems",
    "MuReputationBuyStatus",
    "MuSponsorship",
    "MuSponsorshipPage",
    "MuSponsorshipsByCountry",
    "Poll",
    "PollOption",
    "PollVote",
    "PrivateMercenaryDamage",
    "RankingInfo",
    "RankingPage",
    "RankingSnapshotDay",
    "RecentRanks",
    "RegionActiveUpgradeLevels",
    "RegionDates",
    "RegionDeposit",
    "RegionIncome",
    "RegionResourceBonusByTier",
    "RegionStats",
    "RegionUpgrade",
    "RegionUpgradeConstruction",
    "RegionUpgradesV2",
    "RoundLive",
    "RoundSide",
    "ShopGift",
    "ShopGiftGiver",
    "ShopSubscribedUser",
    "SideAmounts",
    "SkillLevel",
    "SkillLevelZero",
    "SkillLevels",
    "SkillTrack",
    "SkinGift",
    "SponsorableMu",
    "SponsoredMu",
    "StateArmyExpenseDayTotal",
    "StateArmyExpenseEntry",
    "StateArmyExpenseOverview",
    "StateArmyExpenseTotal",
    "StateArmyExpenseUnitTotal",
    "StrategicResourceBonuses",
    "SubGiftDropEntrant",
    "SubGiftDropView",
    "TournamentMatchPredecessors",
    "UpgradeConfigAttackBonusStats",
    "UpgradeConfigAutomatedEngine",
    "UpgradeConfigBase",
    "UpgradeConfigBaseLevel",
    "UpgradeConfigBaseLevels",
    "UpgradeConfigBreakRoom",
    "UpgradeConfigBreakRoomLevel",
    "UpgradeConfigBreakRoomLevels",
    "UpgradeConfigBreakRoomStats",
    "UpgradeConfigBunker",
    "UpgradeConfigBunkerLevel",
    "UpgradeConfigBunkerLevels",
    "UpgradeConfigDefenseBonusStats",
    "UpgradeConfigDormitories",
    "UpgradeConfigDormitoriesLevel",
    "UpgradeConfigDormitoriesLevels",
    "UpgradeConfigDormitoriesStats",
    "UpgradeConfigHeadquarters",
    "UpgradeConfigHeadquartersLevel",
    "UpgradeConfigHeadquartersLevels",
    "UpgradeConfigPacificationCenter",
    "UpgradeConfigPacificationCenterLevel",
    "UpgradeConfigPacificationCenterLevels",
    "UpgradeConfigPacificationCenterStats",
    "UpgradeConfigStorage",
    "UpgradeConfigStorageCapacityLevel",
    "UpgradeConfigStorageCapacityLevels",
    "UpgradeConfigStorageCapacityStats",
    "UpgradeConfigStorageLevel",
    "UpgradeConfigStorageLevels",
    "UpgradeConfigStorageStats",
    "UpgradeConstruction",
    "UserDailyReward",
    "UserEquipment",
    "UserEquipmentSets",
    "UserInfos",
    "UserLeague",
    "UserLiteDates",
    "UserMissions",
    "UserMissionsClaimedAt",
    "UserSkillSheet",
    "UserSkillsDates",
    "UserStatsCase1",
    "UserStatsCase1ByRarity",
    "UserStatsWealth",
    "WarSide",
    # Client
    "WareraClient",
    "CancellationScope",
    "set_api_key",
    "get_client",
    "validate_api_key",
    "RetryInfo",
    # Cache
    "CacheBackend",
    "MemoryCacheBackend",
    "SQLiteCacheBackend",
    # Telemetry
    "TelemetryHooks",
    # Exceptions
    "WareraError",
    "WareraHTTPError",
    "WareraUnauthorizedError",
    "WareraForbiddenError",
    "WareraNotFoundError",
    "WareraRateLimitError",
    "WareraServerError",
    "WareraValidationError",
    "WareraBatchError",
    # Enums
    "ActionLogActionType",
    "ArticleType",
    "BattleDirection",
    "BattleFilter",
    "BattleOrderSide",
    "BattleRankingDataType",
    "BattleRankingEntityType",
    "BattleRankingSide",
    "EventType",
    "MercenaryAuctionStatus",
    "RankingType",
    "TransactionType",
    "UpgradeType",
    "RequestPriority",
    # Models
    "ActionLog",
    "Alliance",
    "AllianceMemberCountry",
    "AllianceRankingEntry",
    "AllianceRankings",
    "Article",
    "ArticleLite",
    "Battle",
    "BattleLootPoolItem",
    "BattleLootSummary",
    "BattleLive",
    "BattleOrder",
    "BattleRankingEntry",
    "Company",
    "Country",
    "CountryRankings",
    "CountryStrategicBonuses",
    "CountryStrategicResourceMap",
    "CountryStrategicResources",
    "CountryTaxes",
    "CountryUnrest",
    "CursorPage",
    "Donation",
    "DonationTotals",
    "Election",
    "ElectionCandidate",
    "Equipment",
    "EquipmentSkills",
    "Event",
    "GameConfig",
    "GameDates",
    "Government",
    "GovernmentDates",
    "Hit",
    "ItemOffer",
    "ItemPrice",
    "MercenaryContractAuction",
    "MercenaryContractAuctionBid",
    "MilitaryUnit",
    "MuActiveUpgradeLevels",
    "MuLeveling",
    "MuMember",
    "MuRankings",
    "MuRoles",
    "Party",
    "PartyEthics",
    "RankingDetail",
    "RankingEntry",
    "Region",
    "ReprMixin",
    "Round",
    "SearchResult",
    "SearchResults",
    "SkillDetail",
    "Tournament",
    "TournamentMatch",
    "TournamentRegistered",
    "TournamentRound",
    "TournamentTeam",
    "TradingOrder",
    "Transaction",
    "Upgrade",
    "User",
    "UserDates",
    "UserLeveling",
    "UserLite",
    "UserPreferences",
    "UserRankings",
    "UserSkills",
    "UserStats",
    "WareraModel",
    "WorkStats",
    "War",
]
