As you complete tasks and reference relevant files update this file as our memory to help with future tasks.

## Issues List
- [x] Issue 1: Test suite cannot be executed until `pytest` is installed inside `.venv` (multiple attempts returned `command not found`).
- [x] Issue 2: Test discovery initially failed because `extractor` was not on `PYTHONPATH` during pytest collection (resolved via `tests/conftest.py`).
- [x] Issue 3: Tests initially failed due to missing `requests` runtime dependency required by the downloader (resolved by installing `requests` in `.venv`).
- [x] Issue 4: OCR workflow depends on external binaries (`pdf2image`, `pytesseract`, Poppler, Tesseract) that are not yet provisioned in the environment.
- [ ] Issue 5: Network access to `https://lex.uz` remains restricted, preventing live download validation.
- [x] Issue 6: CLI initially lacked preflight checks for OCR binaries, allowing runs to proceed without required executables (resolved in Task 15).

## Tasks List

## Completed Tasks
- [x] Task 1: Reviewed PRD tool and storage selections; noted external binaries required for OCR stack and confirmed local storage layout fits single-instance deployment (PRD.md:26, PRD.md:32)
- [x] Task 2: Captured implementation backlog mapped to PRD functional sections in `codex/BACKLOG.md` for engineering planning (PRD.md:10, PRD.md:33, PRD.md:46)
- [x] Task 3: Delivered CLI intake + validation flow with structured request object, tests, and usage docs (extractor/cli.py:1, extractor/__main__.py:1, tests/test_cli.py:1, docs/intake.md:1)
- [x] Task 4: Built PDF download and raw file persistence pipeline with validation, retries, tests, and docs (extractor/downloader.py:1, extractor/storage.py:1, tests/test_downloader.py:1, docs/download.md:1)
- [x] Task 5: Implemented text extraction with pdfminer-first strategy, OCR fallback, CLI integration, tests, and documentation (extractor/text.py:1, extractor/__main__.py:1, tests/test_text.py:1, docs/extraction.md:1, docs/intake.md:1)
- [x] Task 6: Persisted extracted text and metadata to storage with SQLite repository, tests, and docs (extractor/storage.py:1, extractor/metadata.py:1, extractor/__main__.py:1, tests/test_storage.py:1, tests/test_metadata.py:1, docs/persistence.md:1)
- [x] Task 7: Implemented structured logging pipeline with CLI flag, JSON log writer, workflow integration, tests, and docs (extractor/logger.py:1, extractor/__main__.py:1, tests/test_logger.py:1, docs/logging.md:1, docs/intake.md:1)
- [x] Task 8: Hardened error handling with shared exceptions, central handling, tests, and documentation (extractor/errors.py:1, extractor/__main__.py:1, extractor/storage.py:1, extractor/metadata.py:1, tests/test_main_errors.py:1, docs/errors.md:1)
- [x] Task 9: Added optional metrics instrumentation with CLI flag, JSON snapshots, pipeline hooks, tests, and documentation (extractor/metrics.py:1, extractor/__main__.py:1, tests/test_metrics.py:1, tests/test_main_metrics.py:1, docs/metrics.md:1, docs/intake.md:1)
- [x] Task 10: Installed Python dependencies in `.venv` and documented setup commands (`pip install pytest pdfminer.six pdf2image pytesseract`) (docs/dependencies.md:1)
- [x] Task 11: Documented Poppler and Tesseract installation steps for macOS, Ubuntu/Debian, and Windows (docs/ocr_setup.md:1, docs/dependencies.md:1)
- [x] Task 12: Re-ran `pytest` with new dependencies; all 31 tests passed (tests/conftest.py:1, tests/test_metadata.py:1)
- [x] Task 13: Documented verification checklist for Poppler and Tesseract binaries (docs/ocr_verification.md:1)
- [x] Task 14: Added cross-platform installation script and linked helper usage in OCR setup docs (scripts/install_ocr_dependencies.sh, docs/ocr_setup.md:1)
- [x] Task 15: Added CLI preflight checks for Poppler/Tesseract with tests and updated docs (extractor/ocr_check.py:1, extractor/cli.py:1, tests/test_cli.py:1, docs/intake.md:1, docs/ocr_verification.md:1)
- [x] Task 16: Captured Python dependencies in `requirements.txt` for reproducible installs (requirements.txt:1)
- [x] Task 17: Added `scripts/check_lex_connectivity.sh` diagnostics script (scripts/check_lex_connectivity.sh:1)
- [x] Task 18: Introduced CLI `--diagnose-network` flag with diagnostics integration and tests (extractor/cli.py:1, extractor/__main__.py:1, tests/test_main_errors.py:1, docs/intake.md:1)
- [x] Task 19: Added network troubleshooting guide and cross-linked diagnostics (`docs/troubleshooting.md:1`, docs/intake.md:1)
- [x] Task 20: Added `LEX_BASE_URL` override with docs and tests (extractor/downloader.py:1, docs/intake.md:1, docs/troubleshooting.md:1)
- [x] Task 21: Enhanced downloader error messages to reference `--diagnose-network` diagnostics (extractor/downloader.py:1, docs/troubleshooting.md:1)
- [x] Task 22: Captured external connectivity diagnostics and documented findings (`docs/troubleshooting.md:1`)
- [x] Task 23: Added proxy/mirror configuration via `LEX_PROXY_URL` and updated troubleshooting guidance (extractor/downloader.py:1, tests/test_downloader.py:1, docs/troubleshooting.md:1)
- [x] Task 24: Added offline cache support using `LEX_OFFLINE_CACHE` with tests and docs (extractor/downloader.py:1, tests/test_downloader.py:1, docs/download.md:1, docs/troubleshooting.md:1)
- [x] Task 25: Documented escalation guidance for network administrators (docs/troubleshooting.md:1)
- [x] Task 26: Reinforced troubleshooting documentation as living source of constraints/workarounds (docs/troubleshooting.md:1)
