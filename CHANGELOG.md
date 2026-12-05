# Changelog

## [0.3.0] — 2026-12-05

Brings the client back in line with the live API (`api2.warera.io`, checked 2026-12-05
against the OpenAPI docs and the WarEraProjects/TRPC wrapper). Every procedure the client
calls now has a contract test built on a recorded live response.

### ⚠️ Breaking changes
- **`client.worker` and `client.work_offer` removed.** The API deleted `worker.*` and
  `workOffer.*` (every call returned 404). Use `client.employee`, `client.manager` and
  `client.manager_offer` instead. See the migration guide.
- **`work.get_stats_by_worker_and_company()` removed** (procedure gone). Use
  `work.get_stats_by_employee()`.
- **Enum values the server rejects were removed:** `ArticleType.MU`, `ArticleType.USER`,
  `ArticleType.COUNTRY` and `RankingType.COUNTRY_PRODUCTION_BONUS` (all return HTTP 400).
- **`ranking.get_page()` returns `RankingPage`** and `battle_ranking.get()` takes
  `limit`/`cursor`, matching the new server responses.

### Bug fixes
- **`auto_items=True` crashed** on `party.get_by_country()`, `mu.get_paginated()` and
  every other paginated method that forwarded `locals()` (`TypeError` from
  `auto_paginate_items`). All 13 paginated resources now pass their parameters explicitly.
- **`MilitaryUnit.country_id` was always `None`** (the API sends `country`). Same class of
  bug fixed in `MilitaryUnit.owner_id` (`user`), `Company.owner_id` (`user`),
  `Government.country_id`, `BattleOrder`, and the production-bonus field
  (`strategicResourcesBonus`).
- **Input-less procedures returned HTTP 400** (`gameStat.*`, `gameConfig.*`,
  `itemTrading.getPrices`, …): the client sent `input={}`. It now omits the input when a
  method takes no parameters, and sends `{}` for object inputs with all-default fields.
- **Pagination with v2 cursors:** the server switched to `v2.<base64 JSON>` cursors.
  `cursor_end` was silently ignored for them and `collect_all()` could not read them.
  Both now handle v2, legacy `"{iso}|{id}"` and numeric cursors.
- **`collect_all()` re-scanned the dataset per time slice.** Simulated benchmark (50 ms
  per request, 2,000 items over 30 days): 4,951 requests and 5.4 s before, 150 requests
  and 0.2 s now. At 20,000 items: 49,951 requests and 53.5 s before, 300 requests and
  0.6 s now. A failed slice now raises instead of returning partial data.
- `search.*` sends `searchText`; `tournament.get_by_id` sends `tournamentId`;
  `company.get_recommended_region_ids_by_item_code` returns region ids again;
  `round.get_last_hits` merges both sides; `battle.get_live` parses the new nested shape.
- `mercenaryContractAuction`, `battleLootSummary`, `region`, `country`, `party`, `war`,
  `gameConfig` and `round` models gained the fields the API now sends.
- The sync shim no longer leaks an event loop or warns "coroutine was never awaited" on
  close, and exposes the `war` resource (it was missing from its resource list).

### Performance
- `auto_items=True` now requests the largest page the server allows (100, or 50 where
  the server caps it) unless you pass `limit`. Scanning 2,000 military units takes 20
  requests instead of 100.

### New endpoints
19 new resources: `article_interaction`, `asset_sale`, `contribution`,
`country_diplomacy`, `employee`, `employee_event`, `giveaway`, `league`, `manager`,
`manager_offer`, `map`, `mu_league`, `mu_sponsorship`, `poll`, `ranking_snapshot`, `shop`,
`state_army_expense`, `sub_gift_drop`, `upgrade_construction`.

New methods on existing resources: `alliance.get_strategic_resource_bonuses`,
`article.get_pinned` / `get_welcome_by_country`, `battle.get_active_by_country` /
`get_viewers_count`, `battle_ranking.get_private_mercenary_damage`,
`country.get_strategic_resource_bonuses` / `get_unrest_data`, `election.get`,
`game_config.get_max_bounty_rate`, `game_stat.get_badge_stats` / `get_milestone_stats` /
`get_pp_money_value` / `get_pp_money_value_by_item` / `get_world_development`,
`government.get_congress_seats`, `item_trading.get_top_orders_per_item_code` /
`get_item_history`, `mercenary_contract_auction.get_active_auctions` /
`get_bid_eligibility`, `mu.get_by_country` / `get_reputation_buy_status`,
`party.get_inactive_member_ids`, `ranking.get_info` / `get_page` / `get_around`,
`tournament.get_paginated`, `upgrade.get_map_upgrades`, `user.get_skills` /
`get_today_claim_count`, `work.get_last_by_employee` / `get_stats_by_employee`.

New enum values: `ArticleType.SAVED`, `BattleRankingEntityType.ALLIANCE`, five new
`RankingType` values; new `StateArmyExpenseKind` and `RankingHistoryRange` enums.

`mu.get_by_country(country_id)` filters on the client: the API ignores `countryId` on
`mu.getManyPaginated`, so it pages through every unit (about 20 requests).

### Deprecated
- `ranking.get_ranking()`: use `ranking.get()` or `ranking.get_page()`.
- `battle.get_ranking()`: use `client.battle_ranking.get()`.
- `user.get_users_by_country()`: use `user.get_by_country(country_id, auto_items=True)`.

### Internal
- One resource registry: `WareraClient`'s annotations drive the async client, the sync
  shim and the module-level `warera.<resource>` access, so the three can no longer drift.
- Tests: contract tests on 129 recorded live responses check the procedure name, the
  exact input and that no field is lost or stale. `WARERA_LIVE=1` runs the same tests
  against the live API to detect drift (CI runs this daily). Hypothesis property tests
  cover pagination and parameter forwarding. Invariant tests check every procedure is
  documented and tested, every model field is optional, and enums match the spec.
- CI runs on Python 3.10 and 3.13 and checks `ruff format`.

## [0.2.4] — 2026-08-12

### Bug Fixes
- **`war.getById` Schema & Parameter Fix:** The `WarResource` was completely broken: it was incorrectly passing `id` instead of `warId` to the API, and the Pydantic model (`War`) was missing all its nested fields (`attacker`, `defender`, `is_active`, etc.). It has been rewritten to perfectly match the live API's payload structure and successfully parses all objects.
- **`company.getCompanies` ID dropping:** The API returns a page of company ID strings, but `CursorPage.from_raw(..., Company)` discarded every non-dict item, so `get_companies` / `get_by_user` / `collect_by_users` always looked empty. `get_companies` (and `collect_all`) now return those IDs; `get_by_user` and `collect_by_users` hydrate them into full `Company` objects via `get_many`.
- **`worker.getWorkers` empty list:** The API returns `{type, workers: [...]}`, but the client only read `items`/`data`, so `get_workers()` always returned `[]`. It now reads `workers` (with `items`/`data` fallbacks) and maps `user`/`company`/`wage`/`joinedAt` onto the `Worker` model.

### Documentation
- Added MkDocs-based documentation site with GitHub Pages deployment.

### 🛑 Request Cancellation (AbortController)
Added the highly requested ability to cancel in-flight API requests, inspired by Issue #30 in the TS wrapper.

- **`CancellationScope` Context Manager:** Seamlessly wrap API calls in an `async with CancellationScope() as scope:` block. Calling `scope.cancel()` will instantly abort any pending tasks within that scope, throwing an `asyncio.CancelledError`.
- **Pre-flight Batch Pruning:** Cancelled requests are caught *before* they are bundled into network calls by the auto-batching engine. If a user cancels a request while it's still waiting in the 5ms batch queue, it is silently removed, saving bandwidth and rate-limit points.
- **Sync Shim Support:** Cancellation safely traverses the sync/async bridge! The `warera.sync.CancellationScope` can be invoked from any thread, and accurately propagates the signal down to the isolated asyncio daemon thread.

### 💾 Persistent SWR Caching & Data Backends
- **SQLite Support:** Replaced the hardcoded in-memory SWR cache with a pluggable `CacheBackend` interface (`warera.cache_backends`). You can now initialize the client with `SQLiteCacheBackend("cache.db")` to persist API responses across application restarts!

### 📡 Network Telemetry & HTTP Context
- **Telemetry Hooks:** Added a `TelemetryHooks` API. You can pass custom hooks during client initialization to receive granular event metrics like `on_cache_hit(key, is_stale)`.
- **`.env` Auto-loading:** The `HttpSession` explicitly respects `os.environ.get("WARERA_API_KEY")` during instantiation, automatically injecting it into the `x-api-key` header for security.
- **Header Customization:** Fixed the `user-agent` header to correctly broadcast `warera-client` across all network layers, and securely hashes the base36 `rt` retry header for rate-limit transparency.
- **Request Priority Queue:** Internal batching has been split into priority lanes to ensure `HIGH` priority commands jump the queue.

### ⚠️ Parameter Renames (Undocumented in previous PRs)
- **`batch_size` → `max_batch_size`**: The `batch_size` argument was renamed across the board to clarify that it represents a hard-cap limit (enforced at `50` by the server).
  - Affected: `WareraClient(max_batch_size=...)`
  - Affected: `client.batch(max_batch_size=...)`
  - Affected: `warera._batch.fetch_many_by_ids(max_batch_size=...)`

### 🔍 New Resource Endpoints (Undocumented in previous PRs)
Several new resource methods were wired up directly to the TRPC endpoints:
- `client.search.search_mus(query: str)`
- `client.search.search_users(query: str)`
- `client.tournament.get_by_id(tournament_id: str)`
- `client.user.get_users_by_country(country_id: str)`
- `client.region.get_all_list()`
- `client.government.get_by_country_id(country_id: str)`
- `client.company.get_recommended_region_ids_by_item_code(item_code: str)`
- `client.ranking.get_ranking(ranking_type: str, country_id: str | None)`
- `client.battle.get_ranking(battle_id: str)`

### 🏷️ New Enums & Options (Undocumented in previous PRs)
- **New `ItemCode` enum**: A massive `StrEnum` mapping every single in-game item (e.g. `ItemCode.HEAVY_AMMO`, `ItemCode.BOOTS6`, `ItemCode.CONCRETE`, etc.) for strict typing.
- **New `SortBy` & `SortOrder` enums**: Added to standardize market and item sorting.
- **`ArticleType` updates**: Added `MU`, `USER`, and `COUNTRY` feed filters.
- **`RankingType` updates**: Added `USER_SKINS_OWNED` to track the new cosmetic leaderboards.

## [0.2.2] — 2026-06-26

This release patches several critical memory, concurrency, and parsing issues reported in the 3.1 Pro extended audit.

### 🐛 Bug Fixes & Structural Improvements
- **OOM Protection in `sync.py`:** Removed `nest_asyncio` and `loop.run_until_complete`. The synchronous wrapper now spawns a dedicated daemon thread running an isolated event loop. Coroutines are securely dispatched via `run_coroutine_threadsafe`, and async generators (`auto_items=True`) are properly streamed through a thread-safe `Queue` instead of blocking and materializing lists in memory.
- **Cache Memory Limits (`_cache.py`, `_swr.py`):** Added a hard LRU size cap (1000 items) to prevent unbounded memory growth in long-running processes.
- **Auto-batching InvalidStateError (`_http.py`):** The auto-batch fast path now safely checks `fut.done()` before attempting to `set_result`, preventing background tasks from crashing if the caller timed out.
- **Rate-limit Race Conditions (`_http.py`):** The rate-limit tracker now handles out-of-order network responses accurately, preventing false "window refresh" inflations.
- **Strict Dependency Declaration:** Explicitly use standard library `typing.ParamSpec` instead of `typing_extensions` for `_cache.py`.
- **Unhashable Caching (`_cache.py`):** `async_memoize` now safely stringifies unhashable arguments (like lists/dicts) to ensure SWR hits.
- **Robust JS Date Parsing (`_pagination.py`):** Changed the fragile hardcoded `[:24]` string slice to a robust `split(" GMT")[0]` when parsing `cursor` dates.
- **Silent Batch Errors (`_batch.py`):** `fetch_many_by_ids` now correctly distinguishes between missing items (404 Not Found) and real system faults (500s, Rate Limits). Genuine faults are re-raised.
- **URL Encoding:** Fixed implicit bytes-to-string encoding issues in `orjson.dumps()`.
- **Restored `collect_all`:** Removed the deprecation warnings from `collect_all` across all resources. It is highly optimized via `parallel_collect_all` and is fully supported.
- **Async Generator Leaks (`sync.py`):** Added `threading.Event()` and bounded backpressure to the internal thread-safe `Queue` in `_run_async_gen`. If a synchronous caller breaks early out of a paginated loop, the background asyncio thread is immediately cancelled, preventing a severe memory blowout where the thread would silently fetch and stash millions of ghost-records.
- **Hanging Futures in Batching (`_http.py`):** Fixed an edge-case in `_auto_batch_flush` where an inexplicably omitted response index from a batch payload (API anomaly) would cause the corresponding waiting `Future` to never resolve, deadlocking the calling coroutine.
- **Region `active_battle` Typing:** Replaced the loosely typed `dict[str, Any]` on the `Region.active_battle` field with the strict `Battle` Pydantic model for complete IDE autocomplete coverage.
- **Client Cancellation Deadlocks (`_http.py`):** The auto-batch flusher now catches `BaseException` to correctly handle `asyncio.CancelledError`, ensuring pending futures are cleanly excepted and preventing deadlocks during `client.aclose()`.
- **Orphaned Tasks & Daemon Thread Leaks (`sync.py`):** The synchronous generator consumer now explicitly cancels the background asyncio task when broken early. Furthermore, `atexit` is now used to register a graceful `shutdown()` hook that completely terminates the background loop and daemon thread upon process exit, stopping `ssl.SSLSocket` resource leaks.
- **SWR Cache Race Conditions (`_swr.py`):** Duplicate background tasks on simultaneous stale cache misses are now prevented by synchronously assigning the pending task to the `_inflight` dictionary immediately after `loop.create_task()`.
- **True LRU Eviction (`_swr.py`):** Upgraded `SWRCache` from standard dict to `collections.OrderedDict`, utilizing `move_to_end()` to ensure evictions eject the true least-recently-used items instead of the oldest inserted items.
- **Exception Masking in Batch Flush (`_batch.py`):** Added a global exception catch-all in `_flush_chunk`. Unhandled system exceptions (like `httpx.ConnectTimeout`) are now wrapped in `WareraError` and propagated to all unresolved `BatchItem`s gracefully, resolving the cryptic "BatchItem has not been resolved yet" errors.

## [0.2.1] — 2026-06-24

### 🗺️ New Resource: Alliance

- **`client.alliance`** is now a fully wired resource namespace (was missing in 0.2.0).
- **`alliance.get(alliance_id)`** — fetch a single alliance by ID.
- **`alliance.get_many(ids)`** — batch-fetch multiple alliances by ID list.
- **`alliance.get_paginated(...)`** — cursor-paginated alliance listing with full `auto_items=True` and `cursor_end`/`max_pages` support.
- **`alliance.collect_all()`** — convenience wrapper that falls through to `parallel_collect_all`.
- New `Alliance`, `AllianceRankings`, `AllianceRankingEntry`, `AllianceMemberCountry` models, all fully typed.

### 📦 Expanded Model Exports (models `__init__.py`)

Many models introduced in 0.2.0 were not re-exported from the package root. `warera/models/__init__.py` now exports all of them explicitly:

- `BattleLootSummary`, `BattleLootPoolItem`
- `MercenaryContractAuction`, `MercenaryContractAuctionBid`
- `Equipment`, `EquipmentSkills`
- `Tournament`, `TournamentMatch`, `TournamentRound`, `TournamentTeam`, `TournamentRegistered`
- `SearchResult` (companion to the already-exported `SearchResults`)
- `CountryRankings`, `CountryTaxes`, `CountryUnrest`, `CountryStrategicResources`, `CountryStrategicResourceMap`, `CountryStrategicBonuses`
- `Government`, `GovernmentDates`, `GovernmentMember`
- `MilitaryUnit`, `MuRoles`, `MuRankings`, `MuLeveling`, `MuActiveUpgradeLevels`
- `User` sub-models: `UserDates`, `UserLeveling`, `UserPreferences`, `UserRankings`, `UserSkills`, `UserStats`, `RankingDetail`, `SkillDetail`
- `ReprMixin`, `WareraModel` (for downstream subclassing)
- `AllianceMemberCountry`, `AllianceRankingEntry`, `AllianceRankings`



### 🔬 New `async_memoize` Decorator (`_cache.py`)

Added `warera._cache.async_memoize`, an unbounded async memoization decorator with thundering-herd protection (concurrent calls for the same key share the same `Future`). Used internally; not yet part of the public API surface.

### 🌍 `WARERA_MAX_CONCURRENCY` Environment Override

The parallel time-slicing engine in `_pagination.py` now reads `WARERA_MAX_CONCURRENCY` from the environment (default: `500`) so operators can tune peak concurrency without changing code:

```bash
export WARERA_MAX_CONCURRENCY=50   # gentler on rate limits
```

### 🐍 Jupyter / `nest_asyncio` Support in Sync Client

The sync shim (`warera.sync`) now detects when it is called from inside a running event loop (e.g. Jupyter or IPython) and applies `nest_asyncio` if installed, rather than raising a `RuntimeError`. `nest_asyncio` is optional — the shim degrades gracefully to `asyncio.run()` when the library is absent.

### 🧪 Test Suite Expansion

- `test_swr.py` — new dedicated tests for `SWRCache`: basic fetch, stale-while-revalidate background refresh, and concurrent thundering-herd deduplication.
- `test_user_parsing.py` — regression tests for `User.equipped_skin_keys` (dict, not list) and `User.finished_tours` (dict, not list), locking in the 0.2.0 schema fix.
- `test_enhancements.py` — model `__str__` / `__repr__` tests, `ReprMixin` coverage, `CursorPage` iteration and `len()`, `BaseResource.__str__`, `WareraClient.__str__`, and `BatchItem` lifecycle display.
- `test_custom_resources.py` — unit tests for newer resource namespaces: `Alliance`, `Party`, `Election`, `Donation`, `GameStat`, `MuMember`, `Work`, `WorkOffer`, `ItemTrading`, `Company`.

### Bug Fixes & Architecture Parity
- Add missing 32 sub-models to root namespace and `__all__`.
- Implement `invalidate_cache()` across cache-holding resources.
- Correctly bump internal `__version__` variable to `0.2.1`.
- Fix async generator leak in `_SyncResourceProxy` causing failures in synchronous mode with `auto_items=True`.
- Update deprecation message across pagination endpoints.
- Update `EventType.PEACE_AGREEMENT` to camelCase `peaceAgreement`.
- Add test gates to PyPI publishing workflow.
- Update `pyproject.toml` repository links.

## [0.2.0] — 2026-05-27

### ✅ Live-Verified Response Schemas

Every public endpoint was validated field-by-field against live production payloads. All response models are now drift-free — every field the API returns is strictly typed (IDE autocomplete everywhere, no silent `model_extra` data):

- **Fixed `.id` mapping bug**: 11 models (`Article`, `ArticleLite`, `Company`, `Event`, `MilitaryUnit`, `ItemPrice`, `TradingOrder`, `Round`, `SearchResult`, `Upgrade`, `WorkOffer`) re-declared `id` without the `_id` alias, so `.id` was always `None`. The alias now lives once on `WareraModel`, which also gained `version` (`__v`).
- **`Country`** fully retyped from live data: taxes, unrest, strategic resources (+ bonuses), rankings, allies/wars/defensive pacts, non-aggression map, development metrics, etc. (22 new fields).
- **`Region`** fully retyped: biome/climate/position/neighbors, resistance, deposits, upgradesV2 with construction history, etc. (23 new fields).
- **`Battle`** gained typed `attacker`/`defender` sides (`BattleSide` incl. money pool & bounty fields), `stats`, `rounds`, `rounds_to_win`, `type`, timestamps.
- **`Round`** rewritten to the real schema: per-side combat stats with typed `last_hits` (full `Hit` model with weapon/equipment objects) and `live` tick state.
- **`MilitaryUnit`**: typed `roles`, `rankings`, `leveling`, upgrade levels, invested money, mercenary reputation. **`User`**: combat skill modifiers (`ammo_percent`, ...), `preferences`, `orgs`, `epic` case rarity; `UserLite` now exposes the full `dates` object the API actually returns.
- **`Tournament`** no longer crashes on live data (fractional `team_size`, optional qualification flags) and gained match `predecessors`, `won_by`, possible-team ids.
- **`GameConfig`** updated with 60+ live fields: `alliance`, `loot`, `mercenaryContract` (incl. auction + reputation), `subSkinReward`, badge availabilities/cooldowns, law alliance actions, region liberation cooldowns, skill soft caps/overflow, and more.
- `Government.dates`, `PartyEthics.unethical`, `Event.countries`/`priority`, article `slug`/`is_public`, ranking entry `tier`/`user`/`mu`, equipment item stats — all typed.
- **Auth-only endpoints verified with a live API key**: `Transaction` retyped to the real schema (`money`, `quantity`, `seller_id`, `buyer_id`, `transaction_type`, typed `item` object on market transactions), `Upgrade` retyped (status, invested resources, dependant users, upgrade/downgrade timestamps), `TradingOrder.country` added.

### 🔐 Graceful Auth Handling

- **Context-aware 401 errors**: `WareraUnauthorizedError` now tells you *why* — "no API key is configured (set `WARERA_API_KEY` / `warera.set_api_key()`)\" vs "the configured API key was rejected". Inspect `err.api_key_configured` programmatically.
- **`validate_api_key()`**: new on both clients and module-level (`await warera.validate_api_key()`, sync `warera.sync.validate_api_key()`). Returns `True`/`False` without raising; network/server errors still propagate so an outage isn't mistaken for a bad key.
- **`set_api_key(key, validate=True)`** (sync module) validates the key against the server immediately and raises if rejected.
- New `WareraClient.has_api_key` property.
- **Clearer 403s**: `WareraForbiddenError` now explains that some endpoints (work stats, action logs) only return data for the key owner's own account.
- **`on_retry` callback** (parity with the TS wrapper's `onRetry`): `WareraClient(on_retry=fn)` invokes `fn(RetryInfo(attempt, delay_s, error, status_code))` before each retry sleep — ideal for custom metrics/alerting. Callback exceptions are logged and never break the retry loop. `RetryInfo` is exported from the package root.

### 🖨️ Full-Value Printing & Typed User Fields

- **`print(model)` now shows every field and value.** The old `__str__` override (`<User username>`) hid all data; models now use Pydantic's default rendering (`id='…' username='…' leveling=UserLeveling(level=10, …)`). The same applies to `CursorPage` and the plain helper classes (`CompanyProductionBonus`, `RecommendedRegion`, `WageRange`, `WageStats`, `PublicOrdersSummary`) via a new `ReprMixin` that renders every attribute.
- **`User.equipped_skin_keys` / `User.finished_tours` fixed for real-world payloads**: v0.1.x typed these as `list[str]` while the live API returns `dict[str, str]` and `dict[str, bool]`, which made `User.model_validate` raise and forced consumers to monkey-patch the raw response. The dict typings (already corrected in the 0.2 model sync) are now locked in with regression tests — any such monkey patches can be deleted.

### 🔎 Schema Parity Fixes (final 0.2.0 polish)

- **Restored production base URL**: the default `base_url` accidentally pointed at `https://apidev.warera.io/trpc` (a dev mirror) during the 0.2 refactor. It now correctly defaults to `https://api2.warera.io/trpc`, matching the official docs and the TypeScript client.
- **`EventType` enum completed**: added `allianceMemberJoined`, `allianceMemberLeft`, `allianceMemberExcluded`, `defensivePactFormed`, `defensivePactBroken` (now 26 values, in sync with the official OpenAPI spec).
- **`TransactionType` enum completed**: added `countryMoneyTransfer`.
- **New `MercenaryAuctionStatus` enum** (`active`, `won`, `expiredNoBids`, `expiredBattle`, `expiredRound`, `cancelled`, `terminated`) — `mercenary_contract_auction.get_paginated_auctions(status=...)` is now typo-safe.
- **`work_offer.get_paginated` gained the `level` filter** documented in the official spec.
- **Bug fix**: `mercenary_contract_auction.get_paginated_auctions(auto_items=True)` no longer drops an explicitly supplied initial `cursor`.

### 🚀 Major Architectural Updates

- **Global API DX**: You no longer need to instantiate `WareraClient`. Just `import warera` and call methods globally (e.g. `await warera.user.get_by_id("123")`). The client will automatically pick up the `WARERA_API_KEY` environment variable.
- **Item-Level Auto Pagination**: `get_paginated` methods now support `auto_items=True`, which transparently yields individual items across pages instead of raw `CursorPage` objects. *(Note: The old `paginate()` wrapper and `auto_paginate=True` kwarg have been completely removed).*
- **Supercharged Parallel Fetching**: `collect_all()` methods have been completely rewritten to use a parallel time-slicing engine, fetching huge histories concurrently instead of sequentially. The default time slice size has been reduced to `0.2` days globally with a concurrency of `500` to maximize batching efficiency.
- **Internal Batching Engine Fixes**: The internal `BatchSession` engine is now highly resilient against race conditions under extreme concurrent loads.
- **Optimized JSON Serialization**: Replaced standard `.json()` decoding with high-speed `orjson` across the entire HTTP lifecycle, drastically cutting CPU overhead.
- **SWR In-Memory Caching**: Static resources (like `game_config.get()`, `country.get_all()`) are aggressively cached using a Stale-While-Revalidate pattern to eliminate redundant API calls across concurrent coroutines.
- **HTTP/2 Enabled by Default**: All network requests now natively multiplex over HTTP/2, significantly lowering connection overhead latency.
- **Tracing & Logging**: Added standard python `logging` under the `warera` namespace. When enabled, it outputs debug telemetry for batch queue sizes, cache hits/misses, and automatic rate-limit sleeps.
- **Configurable Auto-Batching Delay**: The internal batch delay is now exposed via `auto_batch_delay` (default: 5ms), matching tRPC's `httpBatchLink` configuration. 
- **Middleware Event Hooks**: Exposes native `httpx` event hooks (`event_hooks={"request": [...], "response": [...]}`), acting identically to tRPC Links for custom telemetry injection.
- **Connection Resilience**: Increased default `httpx` timeout from 10s to 30s to prevent premature read timeouts when the server processes massive batches.
- **HTTP Retry Engine**: Natively implements the TypeScript wrapper's `createRetryFetch` engine. Automatically intercepts HTTP errors (`408, 409, 425, 429, 500, 502, 503, 504`) and transient network issues with configurable exponential backoff and uniform random jitter to prevent thundering herd bottlenecks.
- **Strict GameConfig Typing**: Over 75+ nested structures inside `gameConfig.getGameConfig` have been strictly typed (e.g. `GameConfigBadges`, `UpgradeConfigBunkerLevel`). The Pydantic schemas were machine-generated directly from the official TS AST to provide absolute 100% architectural schema parity, dropping the unsafe `dict[str, Any]` typings entirely.

For full details on migrating your code from `v0.1.x`, see the [v0.2.0 Migration Guide](https://github.com/wareraprojects/api-client-py/wiki/Migration-Guide).

## [0.1.9] — 2026-05-26

### New endpoints (1:1 Parity with TypeScript Client)

**BattleLootSummary**
- `client.battle_loot_summary.get_by_battle_and_user(battle_id, user_id)`

**MercenaryContractAuction**
- `client.mercenary_contract_auction.get_paginated_auctions(...)`

**Tournament**
- `client.tournament.get_last_tournament()`
- `client.tournament.get_team_by_id(tournament_team_id)`
- `client.tournament.get_teams_by_tournament(tournament_id)`

### Synchronized Pydantic Models
Massive update to sync all existing models with the latest TRPC schema. Added all missing properties (fully backwards compatible).

## [0.1.8] — 2026-05-10
*(Previous release contents omitted for brevity)*
