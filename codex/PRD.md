# 1. Overview
The Lex Document Extraction Service automates retrieval and processing of legal PDFs hosted on `lex.uz`, transforming them into structured text assets with consistent logging and error feedback so downstream analysis teams can trust the captured content.

# 2. Objectives
- Automate end-to-end fetching and text extraction for legal documents referenced by ID.
- Guarantee reliable, structured storage of extracted text for analytics pipelines.
- Surface clear operational telemetry and errors for quick diagnosis and recovery.

# 3. Functional Requirements
1. Accept a single document identifier (numeric or string) through CLI argument, API payload, or job queue message.
2. Validate the identifier (non-empty, allowed characters) and normalize to string form.
3. Construct the download URL `https://lex.uz/pdffile/{id}` and record it in logs.
4. Initiate HTTP(S) request to fetch the PDF, handling redirects and TLS verification.
5. Save the raw PDF to a temporary workspace with a deterministic file name.
6. Determine whether the PDF is text-based or scanned; branch to text extraction or OCR workflow.
7. Extract readable text using the chosen parser/OCR pipeline while preserving basic structure (paragraphs, headers).
8. Persist the extracted text to configured storage (e.g., `.txt` file or database row) with metadata (document ID, timestamp, extraction method).
9. Emit log entries at each major stage (start, download, extraction, storage, finish) capturing status, timings, and file paths.
10. Return a structured response or exit code indicating success or specific failure reason.

# 4. Technical Requirements
**Input/Output Format**
- Input: single document ID supplied as string; optional configuration flags (output path, OCR toggle).
- Output: structured text artifact stored locally; CLI/API response includes status, message, document ID, storage location.

**Tools and Libraries**
- HTTP client: `requests` (Python) or equivalent supporting retries and TLS.
- PDF parsing: `pdfminer.six` for text-based PDFs.
- OCR pipeline: `pytesseract` with Tesseract OCR engine; `pdf2image` + `poppler` for page rasterization.
- Auxiliary: `watchdog` (optional) for monitoring storage directories, `click` or `argparse` for CLI, `sqlite3` or SQLAlchemy for persistence.

**Storage Structure**
- Default local storage path: `data/raw/{id}.pdf` for originals, `data/text/{id}.txt` for extracted content.
- Metadata persistence: SQLite database (`data/metadata.db`) with tables for documents (ID, URLs, timestamps, status, storage paths, extraction method, checksum).
- Configurable via environment variables (`OUTPUT_DIR`, `DB_PATH`, `ENABLE_OCR`).

# 5. Error Handling and Validation
- Reject missing, empty, or malformed IDs before URL construction; return validation error with guidance.
- Retry transient network/DNS failures with exponential backoff; escalate after configurable threshold with descriptive message.
- Detect HTTP errors (4xx/5xx) and record response codes; flag inaccessible PDFs.
- Verify downloaded file integrity (content-type, minimum size); report corrupted or empty PDFs.
- Capture and log exceptions from parsing or OCR with stack trace; mark document status as `FAILED_EXTRACT`.
- Ensure downstream storage operations validate write success; gracefully rollback partial outputs.

# 6. Logging and Monitoring
- Use structured logging (JSON lines) with fields: `timestamp`, `level`, `event`, `document_id`, `status`, `details`, `duration_ms`, `file_path`.
- Persist logs to `logs/extractor.log` and optionally stream to stdout.
- Example entry:
```json
{"timestamp":"2024-03-05T12:45:10Z","level":"INFO","event":"download_complete","document_id":"12345","status":"success","duration_ms":842,"file_path":"data/raw/12345.pdf"}
```
- Expose metrics counters/timers (optional) via Prometheus endpoint: downloads attempted, downloads failed, extraction successes, OCR usage, average processing time.

# 7. Future Extensions
- Automatic summarization or keyword extraction for downstream search indexing.
- Metadata enrichment (e.g., publication date, legal categories) via NLP or rule-based parsing.
- Batch processing mode with job queue integration and concurrency controls.
- Cloud storage integration (S3, GCS) and serverless execution model.
- Multi-language OCR models and adaptive preprocessing for low-quality scans.
