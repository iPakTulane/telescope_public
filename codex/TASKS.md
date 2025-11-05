# Knowledge Base Features Implementation
As you complete tasks and reference relevant files update this file as our memory to help with future tasks.

## Status Emojis
Use the following emojis to visually represent the task status:
[🟢] — Completed
[🟡] — In Progress
[🔴] — Not Ready

## Completed Tasks
- [🟢] Task 26 — Exposed reusable PDF extraction helper (`scraper/lex_scraper.py`, `scraper/pdf_text_extractor.py`, `tests/test_pdf_text_extractor.py`)
- [🟢] Task 25 — Refined OCR defaults and documentation (`scraper/lex_scraper.py`, `config/.env.defaults`, `README.md`, `docs/ocr_setup.md`)
- [🟢] Task 24 — Added configurable PyMuPDF/pdfplumber extraction before pdfminer/OCR (`scraper/lex_scraper.py`, `tests/test_scraper.py`, `README.md`)
- [🟢] Task 23 — Consolidated PDF fetch headers in network config (`config/network_config.py`, `scraper/lex_scraper.py`, `tests/test_scraper.py`, `config/.env.defaults`, `README.md`)
- [🟢] Task 22 — Switched PDF fetches to canonical pdffile endpoint with referer handling (`scraper/lex_scraper.py`, `tests/test_scraper.py`)
- [🟢] Task 21 — Tuned Lex.uz scraper retry/backoff defaults and documented override guidance (`config/.env.defaults`, `README.md`, `docs/lexuz_runbook.md`)
- [🟢] Task 20 — PDF cache lifecycle tooling added (`storage/sqlite_store.py`, `storage/pdf_cache.py`, `scripts/clear_pdf_cache.py`, `tests/test_pdf_cache.py`, `README.md`)
- [🟢] Task 19 — Documented Poppler/Tesseract OCR setup and configuration (`docs/ocr_setup.md`, `README.md`)
- [🟢] Task 18 — Scraper validation workflow documented with log scanner (`docs/scraper_validation.md`, `scripts/check_pdf_logs.py`, `README.md`)
- [🟢] Task 17 — Automated Lex.uz preflight probe in run script (`scripts/run_local.sh`, `README.md`)
- [🟢] Task 16 — Documented TLS asset installation for Lex.uz proxies and mutual TLS (`docs/lexuz_network_setup.md`)
- [🟢] Task 15 — Lex.uz outbound access checklist documented and proxy credentials configuration captured (`docs/lexuz_network_setup.md`, `README.md`)
- [🟢] Task 14 — Operational runbook for Lex.uz connectivity published (`docs/lexuz_runbook.md`, `README.md`)
- [🟢] Task 13 — Hardened Telegram bot networking with proxy/TLS controls and logging (`config/telegram_network.py`, `bot/telegram_bot.py`, `tests/test_telegram_network.py`, `README.md`)
- [🟢] Task 12 — Reliable Lex.uz connectivity with configurable proxy/TLS options and external health check probe (`config/network_config.py`, `scraper/lex_scraper.py`, `scripts/lexuz_health_check.py`, `README.md`, `tests/test_scraper.py`)
- [🟢] Task 11 — Re-ran automated tests after packaging fix, all suites passing (`venv/bin/python -m pytest tests`)
- [🟢] Task 10 — Added `__init__.py` packages for bot, ai, scraper, and storage modules to unblock pytest imports (`bot/__init__.py`, `ai/__init__.py`, `scraper/__init__.py`, `storage/__init__.py`)
- [🟢] Task 1 — Core structure and dependencies established (`requirements.txt`, `main.py`, `bot/`, `scraper/`, `ai/`, `config/`)
- [🟢] Task 2 — `/start` greeting live (`bot/telegram_bot.py:23`)
- [🟢] Task 9 — Packaging assets ready: `.env`, operator guide, and local run script (`README.md`, `scripts/run_local.sh`)
- [🟢] Task 4 — Scraper enriches laws with domains, canonical ids, timestamps, and detail URLs (`scraper/lex_scraper.py`)
- [🟢] Task 3 — Subscription commands wired with domain filtering (`bot/telegram_bot.py`)
- [🟢] Task 6 — Digest formatter outputs domain-prefixed summaries and suppresses duplicates (`bot/telegram_bot.py`)
- [🟢] Task 5 — OpenAI summarisation hooked in with deterministic fallback (`ai/summarizer.py`)
- [🟢] Task 7 — Inline error messaging + structured logging to `/logs/app.log` (`bot/telegram_bot.py`, `config/logging_config.py`)
- [🟢] Task 8 — Automated tests cover domain filters, dedupe, error surfaces (`tests/test_bot.py`, `tests/test_scraper.py`)
- [🟢] Command catalogue published via `/help` with updated welcome prompt (`bot/telegram_bot.py`, `tests/test_bot.py`)
- [🟢] Language preferences via `/language` with OpenAI-powered summaries in English, Russian, or Uzbek (`bot/telegram_bot.py`, `ai/summarizer.py`, `tests/test_bot.py`)
- [🟢] Domain classification layer infers headings when Lex.uz metadata is missing (`scraper/lex_scraper.py`, `ai/summarizer.py`, `bot/telegram_bot.py`, `tests/test_scraper.py`, `tests/test_bot.py`)
- [🟢] Persistent preference store using SQLite to retain subscriptions, languages, delivered law IDs (`storage/sqlite_store.py`, `bot/telegram_bot.py`, `tests/test_bot.py`)
- [🟢] PDF ingestion with OCR fallback keeps summaries informative for attachment-only documents (`scraper/lex_scraper.py`, `tests/test_scraper.py`, `requirements.txt`, `README.md`)
- [🟢] Cached PDF excerpts to avoid reprocessing and respect Lex.uz load limits (`storage/pdf_cache.py`, `storage/sqlite_store.py`, `scraper/lex_scraper.py`, `tests/test_pdf_cache.py`)
- [🟢] Task 27 — Wrapped extractor pipeline into importable ingestion service (`services/pdf_ingester.py`, `services/__init__.py`)
- [🟢] Task 28 — Configured shared PDF/text storage and document cache metadata (`config/storage_config.py`, `services/pdf_ingester.py`, `storage/sqlite_store.py`)
- [🟢] Task 29 — Bot summarization prefers cached full-text excerpts with badge fallback (`bot/telegram_bot.py`)
- [🟢] Task 30 — Prefetch PDF ingestion off the event loop (`bot/telegram_bot.py`)
- [🟢] Task 30-1 — Prefetch now scheduled asynchronously to keep Telegram loop responsive (`bot/telegram_bot.py`)
- [🟢] Task 31 — Extractor logs/metrics surfaced via logging + FastAPI (`services/pdf_ingester.py`, `services/ingestion_context.py`, `main.py`, `bot/telegram_bot.py`)
- [🟢] Task 32 — Added ingestion unit tests covering cache hits and download failures (`tests/test_pdf_ingester.py`)
- [🟢] Task 33 — Added ingestion integration test validating metadata/cache persistence (`tests/test_pdf_ingester_integration.py`)
- [🟢] Task 34 — Updated docs with ingestion workflow and storage/metrics guidance (`README.md`, `extractor/docs/intake.md`, `extractor/docs/persistence.md`)
- [🟢] Task 35 — Maintenance script clears cached PDFs/text and resets metadata (`scripts/clear_ingestion_cache.py`, `storage/sqlite_store.py`, `extractor/extractor/metadata.py`, `README.md`)
- [🟢] Task 36 — Reinstated OCR dependency check in ingestion service with coverage (`services/pdf_ingester.py`, `tests/test_pdf_ingester.py`)
- [🟢] Task 37 — Add checksum-based validation when serving cache hits to ensure raw/text artifacts are still intact (`services/pdf_ingester.py`, `tests/test_pdf_ingester.py`)
- [🟢] Task 38 — Async cached text loading with background thread offload and caching (`bot/telegram_bot.py`)
- [🟢] Task 39 — Prefetch throttled with configurable batch size (`bot/telegram_bot.py`)
- [🟢] Task 40 — Prefetch tasks cancelled during shutdown (`bot/telegram_bot.py`, `main.py`)
- [🟢] Task 41 — Cached metrics snapshot avoids redundant flushes (`services/ingestion_context.py`, `README.md`)
- [🟢] Task 42 — Hardened ingestion tests with isolated temp dirs/fixtures (`tests/test_pdf_ingester.py`)
- [🟢] Task 43 — Real extraction integration test with fixture PDF and dependency guarding (`tests/test_pdf_ingester_integration.py`, `tests/fixtures/integration.pdf`)
- [🟢] Task 44 — Documented prefetch monitoring/cleanup steps for operators (`README.md`)
- [🟢] Task 45 — Coordinated ingestion/storage locks to prevent cache clears racing active runs (`services/ingestion_lock.py`, `services/pdf_ingester.py`, `services/ingestion_context.py`, `scripts/clear_ingestion_cache.py`, `tests/test_pdf_ingester.py`)
- [🟢] Task 46 — Bounded cached text map with LRU eviction and TTL safeguards (`bot/telegram_bot.py`, `tests/test_bot.py`)
- [🟢] Task 47 — Prefetch metrics surfaced via shared collector (queue depth, inflight, outcomes) (`bot/telegram_bot.py`, `services/ingestion_context.py`, `extractor/extractor/metrics.py`, `tests/test_ingestion_context.py`, `tests/test_bot.py`)
- [🟢] Task 48 — Prefetch cancellation tolerates stopped loops and reports cancellations distinctly (`bot/telegram_bot.py`, `services/ingestion_context.py`, `extractor/extractor/metrics.py`, `tests/test_ingestion_context.py`, `tests/test_bot.py`)

## Issues List
- [ ] Issue 2 — `services/pdf_ingester.py:134` trusts cached file paths without checksum validation, risking reuse of stale or tampered artifacts.
- [🟢] Issue 3 — Resolved by loading cached text via `asyncio.to_thread` with caching (`bot/telegram_bot.py`).
- [🟢] Issue 4 — Prefetch now throttled via semaphore-limited batches (`bot/telegram_bot.py`).
- [🟢] Issue 5 — Prefetch cancellation wired into shutdown (`bot/telegram_bot.py`, `main.py`).
- [ ] Issue 6 — `/metrics` endpoint writes metrics to disk on every request, which could inflate I/O without caching snapshots.
- [🟢] Issue 7 — Ingestion tests now use isolated temp directories (`tests/test_pdf_ingester.py`).
- [ ] Issue 8 — `tests/test_pdf_ingester_integration.py` uses mocked extract/download, limiting coverage of real OCR/pdfminer paths.
- [ ] Issue 9 — Operator docs mention prefetching but do not describe how to inspect/clear `PREFETCH_TASKS`, leaving ops without guidance.
- [ ] Issue 10 — `scripts/clear_ingestion_cache.py` removes metrics unconditionally, so concurrent ingestion runs could lose counters mid-flight.
- [ ] Issue 11 — `services/pdf_ingester.py:150` reads entire PDFs into memory to compute checksums; large files may cause transient spikes.
- [🟢] Issue 12 — `_cached_text_map` bounded via LRU/TTL caching (`bot/telegram_bot.py`, `tests/test_bot.py`).
- [ ] Issue 13 — Prefetch semaphore size is global; simultaneous `/update` commands may still queue too many tasks without visibility.
- [ ] Issue 14 — Shutdown cancellation relies on `asyncio.run_coroutine_threadsafe`; if the loop stops first, remaining tasks may not flush.
- [ ] Issue 15 — `services/ingestion_context.py:21` casts `TELESCOPE_METRICS_TTL` directly to float; invalid values will crash import.
- [ ] Issue 16 — Ingestion tests rely on env overrides for document storage; other suites may miss this requirement.
- [ ] Issue 17 — `scripts/clear_ingestion_cache.py` now exits without JSON summary when the ingestion lock times out, breaking tooling that parses the script output.
- [ ] Issue 18 — `TELESCOPE_TEXT_CACHE_SIZE` enforces a minimum of 1 and `TELESCOPE_TEXT_CACHE_TTL=0` disables expiry, leaving no way to turn off cached text without code changes.
- [🟢] Issue 19 — Prefetch cancellations tracked separately from failures (`services/ingestion_context.py`, `bot/telegram_bot.py`)
- [ ] Issue 20 — `prefetch_force_cancel` increments cancellations by pending+inflight, so totals can exceed `prefetch_requested_total`.

## Tasks List
- [🟢] Task 46 — Add LRU/expiry to cached text map to bound memory usage.
- [🟢] Task 47 — Expose prefetch queue depth/metrics to monitor throttled batches and detect congestion.
- [🟢] Task 48 — Ensure prefetch cancellations tolerate stopped loops (e.g., background threads completed).
- [🔴] Task 49 — Harden metrics TTL parsing with fallback/default logging.
- [🔴] Task 50 — Add shared test helper/fixture to configure `TELESCOPE_DOCUMENT_STORAGE`.
- [🔴] Task 51 — Preserve structured cache-clear summary output even when lock acquisition fails.
- [🔴] Task 52 — Document ingestion locking and `TELESCOPE_CACHE_CLEAR_TIMEOUT` usage for operators (`README.md`, ops docs).
- [🔴] Task 53 — Document cached text LRU/TTL controls (`TELESCOPE_TEXT_CACHE_SIZE`, `TELESCOPE_TEXT_CACHE_TTL`) in operator guides.
- [🔴] Task 54 — Allow operators to disable cached text outright (support zero-sized cache or TTL-driven opt-out).
- [🔴] Task 55 — Document newly exposed prefetch metrics and recommended alert thresholds (`README.md`, ops docs).
- [🟢] Task 56 — Treat prefetch cancellations separately from failures so metrics stay accurate during shutdown.
- [🔴] Task 57 — Reconcile `prefetch_force_cancel` accounting so cancellations never exceed requests and align per-task metrics.
