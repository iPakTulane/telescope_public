# Implementation Backlog

## 1. Intake & Validation (PRD.md §3.1-3.2, §4 Input)
- [x] Provide CLI entry point (`python -m extractor`) with argument parsing for document ID and optional flags (`--output-dir`, `--force-ocr`, `--db-path`, `--log-path`, `--metrics-path`, `--ocr-lang`).
- [x] Implement reusable validation helpers to ensure IDs are non-empty, trimmed, and match allowed character set (`[A-Za-z0-9_-]`); add unit tests for edge cases.
- [x] Capture normalized ID and requested options in a structured request object shared across modules; include OCR preflight checks.

## 2. Download Pipeline (PRD.md §3.3-3.5)
- [x] Build HTTP client wrapper using `requests` with timeout, retry, and TLS verification defaults.
- [x] Create deterministic file naming convention (`data/raw/{id}.pdf`) and ensure directory creation with safe concurrency.
- [x] Persist raw response bytes to disk while validating content-type, size, and checksum; record metadata for logging.

## 3. Document Classification & Extraction (PRD.md §3.6-3.7, §4 Tools)
- [x] Implement heuristic to detect text-based PDFs (e.g., pdfminer text probe) versus scanned images by attempting pdfminer extraction prior to OCR.
- [x] Add text extraction pipeline using `pdfminer.six` that preserves simple layout markers (paragraph breaks, headings).
- [x] Integrate OCR fallback: rasterize with `pdf2image` and run `pytesseract`, exposing configuration for language packs and DPI.
- [ ] Reconcile extracted content from mixed-mode PDFs by combining text and OCR output in page order (future enhancement).

## 4. Persistence & Metadata (PRD.md §3.8, §4 Storage)
- [x] Define storage service to write extracted text artifacts to `data/text/{id}.txt`, ensuring atomic writes.
- [x] Establish SQLite schema (`documents` table) capturing ID, URL, timestamps, status, extraction method, file paths, and checksums.
- [x] Implement repository layer for upserts and status transitions (`PENDING`, `DOWNLOADED`, `EXTRACTED`, `FAILED_*`).

## 5. Logging & Monitoring (PRD.md §3.9, §6)
- [x] Configure structured JSON logging with reusable helper to emit `event`, `status`, durations, and file paths.
- [x] Add performance timing decorators to capture stage durations.
- [x] Emit optional Prometheus-compatible counters/gauges via JSON snapshot metrics (`downloads_total`, `extractions_failed_total`, processing durations).

## 6. Error Handling & Resilience (PRD.md §3.10, §5)
- [x] Implement custom exception hierarchy (`ValidationError`, `DownloadError`, `OCRDependencyMissingError`, `StorageError`, etc.) with user-friendly messages.
- [x] Centralize error handling in the entry point to map exceptions to exit codes/response payloads.
- [x] Add retry/backoff strategy for transient network failures and configurable attempt limits.
- [ ] Ensure cleanup of partial files on failure while retaining diagnostic artifacts when useful.

## 7. Operational Support & Testing (PRD.md §6, §7)
- [ ] Write integration tests covering happy path (text PDF), OCR-only PDF, and mixed-content PDF using fixtures.
- [x] Document external dependencies (Tesseract, Poppler) and provide environment setup scripts or helper scripts.
- [x] Capture Python dependencies in `requirements.txt` for reproducible installs.
- [ ] Outline future enhancements backlog items (summaries, metadata enrichment) in a living roadmap section.
