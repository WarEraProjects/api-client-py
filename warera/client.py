"""
WareraClient — the single entry point for the WarEra API client library.

Async usage (recommended):
    async with WareraClient(api_key="...") as client:
        user = await client.user.get_by_id("12345")

Sync usage (convenience shim):
    from warera.sync import WareraClient
    client = WareraClient(api_key="...")
    user = client.user.get_by_id("12345")

No API key (anonymous, lower rate limits):
    async with WareraClient() as client:   # reads WARERA_API_KEY env var if set
        countries = await client.country.get_all()

Batch requests (one HTTP round-trip for many calls):
    async with client.batch() as batch:
        c1 = batch.add("company.getById",        {"companyId": "111"})
        c2 = batch.add("company.getById",        {"companyId": "222"})
        gov = batch.add("government.getByCountryId", {"countryId": "7"})
    print(c1.result, c2.result, gov.result)
"""

from __future__ import annotations

from typing import Any, get_type_hints

from ._batch import MAX_BATCH_SIZE, BatchSession
from ._http import DEFAULT_BASE_URL, HttpSession, OnRetryCallback
from .cache_backends import CacheBackend
from .resources._base import BaseResource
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
from .telemetry import TelemetryHooks


class WareraClient:
    """
    Async client for the WarEra tRPC API.

    Rate limiting is handled automatically by reading the ``ratelimit-remaining``
    and ``ratelimit-reset`` headers returned by the API on every response — no
    hardcoded limits.  If the quota is exhausted the client sleeps for exactly
    as long as the server says it needs to before sending the next request.

    All resource namespaces are exposed as attributes:
        client.user          → UserResource
        client.company       → CompanyResource
        client.country       → CountryResource
        client.government    → GovernmentResource
        client.region        → RegionResource
        client.battle        → BattleResource
        client.battle_ranking→ BattleRankingResource
        client.battle_order  → BattleOrderResource
        client.round         → RoundResource
        client.event         → EventResource
        client.item_trading  → ItemTradingResource
        client.work          → WorkResource
        client.mu            → MUResource
        client.mu_member     → MuMemberResource
        client.party         → PartyResource
        client.donation      → DonationResource
        client.election      → ElectionResource
        client.game_stat     → GameStatResource
        client.ranking       → RankingResource
        client.transaction   → TransactionResource
        client.upgrade       → UpgradeResource
        client.article       → ArticleResource
        client.search        → SearchResource
        client.game_config   → GameConfigResource
        client.inventory     → InventoryResource
        client.action_log    → ActionLogResource
        client.battle_loot_summary → BattleLootSummaryResource
        client.mercenary_contract_auction → MercenaryContractAuctionResource
        client.tournament    → TournamentResource
        client.alliance      → AllianceResource
        client.war           → WarResource
    """

    # Resource namespaces. This annotation list is the single registry: the
    # constructor, the sync shim and the module-level shortcuts all derive from it.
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

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
        max_retries: int = 3,
        initial_delay_ms: int = 250,
        max_delay_ms: int = 5000,
        backoff_multiplier: float = 2.0,
        jitter: bool = True,
        retryable_status_codes: set[int] | list[int] | tuple[int, ...] | None = None,
        max_batch_size: int = 50,
        concurrency: int | None = None,
        auto_batch_delay: float = 0.005,
        event_hooks: dict[str, list[Any]] | None = None,
        headers: dict[str, str] | None = None,
        on_retry: OnRetryCallback | None = None,
        cache_backend: CacheBackend | None = None,
        telemetry: TelemetryHooks | None = None,
    ) -> None:
        """
        Args:
            api_key:              X-API-Key token. If None, also checks WARERA_API_KEY
                                  environment variable. Omitting auth works but gives
                                  lower rate limits.
            base_url:             Override the API base URL (useful for testing).
            timeout:              HTTP request timeout in seconds.
            max_retries:          Max retry attempts for 429 / 5xx errors.
            initial_delay_ms:     Initial retry delay in milliseconds (default: 250).
            max_delay_ms:         Maximum retry delay in milliseconds (default: 5000).
            backoff_multiplier:   Multiplier for exponential backoff (default: 2.0).
            jitter:               Whether to add random jitter to retry delays (default: True).
            retryable_status_codes: Custom set of HTTP status codes to retry on (default: 408, 409, 425, 429, 50x).
            max_batch_size:       Default max procedures per batch POST.
            concurrency:          Default max concurrent chunk POSTs per batch flush.
            auto_batch_delay:     Wait time (in seconds) to accumulate concurrent requests
                                  before flushing the batch (aligns with tRPC httpBatchLink).
            event_hooks:          Dictionary mapping 'request' or 'response' to a list of
                                  async hook functions (aligns with tRPC Links/Middleware).
            headers:              Additional custom HTTP headers to send with every request.
            on_retry:             Optional callback invoked before each retry sleep with a
                                  :class:`warera.RetryInfo` (attempt, delay_s, error,
                                  status_code) — mirrors the TS wrapper's ``onRetry``.
                                  Exceptions raised by the callback are logged and ignored.
            cache_backend:        An optional CacheBackend instance to back the SWR Cache.
                                  Defaults to an in-memory dictionary.
        """
        self._http = HttpSession(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            initial_delay_ms=initial_delay_ms,
            max_delay_ms=max_delay_ms,
            backoff_multiplier=backoff_multiplier,
            jitter=jitter,
            retryable_status_codes=retryable_status_codes,
            auto_batch_delay=auto_batch_delay,
            event_hooks=event_hooks,
            headers=headers,
            on_retry=on_retry,
            cache_backend=cache_backend,
            telemetry=telemetry,
            max_batch_size=min(max_batch_size, MAX_BATCH_SIZE),
        )
        # Clamp to server hard limit — the API rejects batches > 50 procedures.
        self._max_batch_size = min(max_batch_size, MAX_BATCH_SIZE)
        self._concurrency = concurrency

        # --- Resource namespaces ---
        # Declared once as class annotations above; instantiated here.
        for name, resource_cls in resource_classes().items():
            setattr(self, name, resource_cls(self._http))

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def __aenter__(self) -> WareraClient:
        await self._http.__aenter__()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self._http.__aexit__(*args)

    async def aclose(self) -> None:
        """Explicitly close the underlying HTTP session."""
        await self._http.aclose()

    # ------------------------------------------------------------------
    # Authentication
    # ------------------------------------------------------------------

    @property
    def has_api_key(self) -> bool:
        """Whether an API key is configured on this client."""
        return bool(self._http._api_key)

    async def validate_api_key(self) -> bool:
        """
        Check whether the configured API key is accepted by the server.

        Performs one cheap authenticated request
        (``transaction.getPaginatedTransactions`` with ``limit=1``).

        Returns:
            ``True``  — the key is valid.
            ``False`` — no key is configured, or the server rejected it (401).

        Any other error (network failure, 5xx, ...) propagates so that an
        outage is not mistaken for an invalid key.
        """
        from .exceptions import WareraUnauthorizedError

        if not self.has_api_key:
            return False
        try:
            await self._http.get("transaction.getPaginatedTransactions", {"limit": 1})
        except WareraUnauthorizedError:
            return False
        return True

    # ------------------------------------------------------------------
    # Rate-limit introspection & cumulative stats
    # ------------------------------------------------------------------

    @property
    def rate_limit_remaining(self) -> int | None:
        """
        Requests remaining in the current rate-limit window, as reported by
        the most recent API response.  ``None`` if no response has been received yet.
        """
        return self._http._rate_limit.remaining

    @property
    def rate_limit_total(self) -> int | None:
        """
        Total requests allowed per window, as reported by the most recent API
        response.  ``None`` if no response has been received yet.
        """
        return self._http._rate_limit.limit

    @property
    def stats(self) -> dict[str, int | float | None]:
        """
        Cumulative session statistics for diagnostics and benchmarking.

        Keys:
            total_http_requests:      Raw HTTP requests made (GET + POST).
            total_procedures:         Individual tRPC procedures called
                                      (a batch of 50 counts as 50).
            window_refreshes:         Times the rate-limit window refreshed
                                      (remaining jumped back up in headers).
            total_wait_seconds:       Time spent sleeping on rate limits.
            quota_used_current_window: Requests consumed in the current window.
            quota_limit_per_window:   Server-reported max requests per window.
            quota_remaining:          Requests remaining in current window.
        """
        rl = self._http._rate_limit
        return {
            "total_http_requests": rl.total_http_requests,
            "total_procedures": rl.total_procedures,
            "window_refreshes": rl.window_refreshes,
            "total_wait_seconds": rl.total_wait_seconds,
            "quota_used_current_window": rl.quota_used_current_window,
            "quota_limit_per_window": rl.limit,
            "quota_remaining": rl.remaining,
        }

    # ------------------------------------------------------------------
    # Batch
    # ------------------------------------------------------------------

    def batch(
        self, max_batch_size: int | None = None, concurrency: int | None = None
    ) -> BatchSession:
        """
        Create a BatchSession for sending multiple procedures in one HTTP round-trip.

        Usage:
            async with client.batch() as batch:
                item_a = batch.add("company.getById",        {"companyId": "111"})
                item_b = batch.add("government.getByCountryId", {"countryId": "7"})
            # Both resolved after the block
            print(item_a.result)
            print(item_b.result)

        Args:
            max_batch_size: Override the client's default batch chunk size.
            concurrency: Override the client's default concurrency limit.
        """
        return BatchSession(
            http=self._http,
            # BatchSession will also clamp; being explicit here is good for clarity.
            max_batch_size=min(max_batch_size, MAX_BATCH_SIZE)
            if max_batch_size
            else self._max_batch_size,
            concurrency=concurrency if concurrency is not None else self._concurrency,
        )

    # ------------------------------------------------------------------
    # Repr
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        has_key = bool(self._http._api_key)
        return f"WareraClient(authenticated={has_key}, base_url={self._http._base_url!r})"

    def __str__(self) -> str:
        return repr(self)


def resource_classes() -> dict[str, type[BaseResource]]:
    """Map attribute name -> resource class, derived from ``WareraClient`` annotations."""
    global _RESOURCE_CLASSES
    if _RESOURCE_CLASSES is None:
        hints = get_type_hints(WareraClient)
        _RESOURCE_CLASSES = {
            name: hint
            for name, hint in hints.items()
            if isinstance(hint, type) and issubclass(hint, BaseResource)
        }
    return _RESOURCE_CLASSES


_RESOURCE_CLASSES: dict[str, type[BaseResource]] | None = None
