## Project Overview
**Name:** Telescope  
**Purpose:** Automate monitoring of Uzbekistan's official legal portal (Lex.uz) and deliver legislative updates through Telegram.  
**Scope:** Telegram bot that scrapes Lex.uz, categorizes new laws by domain, summarizes them using AI, and sends updates to users.  
**Goal:** Save time for legal professionals by automating legal tracking and ensuring accurate, timely awareness of new legislation.

---

## Core Functional Requirements
**Main Features:**  
- Lex.uz scraping & update detection upon user manual request with domain tagging  
- Domain subscription management so users follow only their legal focus areas  
- AI-based summary generation (1–3 concise sentences) with deterministic fallback  
- Telegram notifications that emit per-entry domain prefixes with canonical Lex.uz links and quoted refresh time  
- Lightweight duplicate suppression using recently delivered law ids per user  
- Inline error messaging when scraping or summarization fails  
- Per-user summary language preferences (English default; Russian, Uzbek selectable via /language)  
- AI-powered domain classification when source metadata is missing, ensuring headings align with each summary  

**User Workflow:**
1. `/start` → bot greets user.  
2. `/subscribe <domain>` → user opts into one or more legal domains from the supported list.  
3. `/unsubscribe <domain>` → user removes a domain subscription; `/subscriptions` lists current choices.  
4. `/update` → user triggers a domain-filtered digest using stored preferences (defaults to all if none).  
5. `/latest` → user receives the most recent law in their domains for a quick check.  
6. `/language <english|russian|uzbek>` → user switches summary language.  
7. `/help` → bot lists all available commands and usage hints.  
8. Optional: `/setfrequency <daily|weekly|off>` stores scheduling preference (no auto scheduler yet).  
9. Bot sends domain-prefixed digest entries (summary + canonical link) or a clear no-update / error message.

**Constraints:**
- Local server hosting (no cloud dependencies)  
- English-language interface  
- Single developer prototype (no team dependencies)

---

## System Architecture Outline
**Frontend (User Interface):**  
- Telegram Bot (via `python-telegram-bot`)  
- Text-based interface only (no GUI)

**Backend (Logic & Processing):**  
- **FastAPI** handles bot logic, webhooks, task endpoints, and health/status reporting.  
- **Notification service** formats domain-prefixed digests, applies dedupe rules, and tracks refresh timestamps.  
- **AI summarization module** (OpenAI API prompt-based) generates brief summaries with fallback text when OpenAI API is unavailable.

**Data Layer:**  
- **Scraper module** parses HTML for new laws, extracts domain metadata, canonical ids, publish timestamps, and detail URLs.  
- **Preference store** (SQLite) keeps per-user domain subscriptions, notification frequency, language preference, and last delivered law ids.  
- **Attachment processor** fetches linked PDFs, extracts text via `pdfminer.six`, and falls back to OCR (`pdf2image` + `pytesseract`) when needed.

**Integrations:**  
- **Telegram Bot API** for user communication.  
- **Lex.uz** for source data scraping.

---

## Coding Rules & Style Guide
**Stack:** Python 3.10+, FastAPI, python-telegram-bot, BeautifulSoup4.  
**Naming Conventions:**
- Modules: `snake_case`
- Classes: `PascalCase`
- Functions & variables: `snake_case`
- Constants: `UPPER_CASE`

**Code Style:**
- PEP8 compliant  
- Type hints required  
- Functions ≤ 30 lines preferred  
- Docstrings (Google style)

**Directory Structure:**
```
/telescope
  ├── main.py              # Entry point
  ├── bot/                 # Telegram bot logic
  ├── scraper/             # Lex.uz HTML parser
  ├── ai/                  # Summarization logic
  └── config/              # Settings and environment variables
```

---

## Prototype Tasks Breakdown
1. **Setup** — Initialize Python environment, install dependencies, create directory tree.  
2. **Bot Logic** — Implement `/start` (greeting).  
3. **Trigger & Subscriptions** — Implement `/update`, `/latest`, `/subscribe`, `/unsubscribe`, `/subscriptions`.  
4. **Scraper Module** — Parse Lex.uz HTML for new entries, assign domains, capture ids, timestamps, and canonical URLs.  
5. **Summarization** — Integrate OpenAI ChatCompletion workflow with deterministic fallback text and language preferences.  
6. **Notification System** — Send domain-grouped digests, stamp refresh time, and prevent duplicate deliveries per user.  
7. **Error Handling & Logging** — Surface inline errors to users and persist structured logs under `/logs`.  
8. **Testing** — Verify scraping, subscription filtering, summarization (including language selection), dedupe logic, and notifications.  
9. **Packaging** — Prepare local run command, environment file, and operator README.

---

## AI Summarisation & Classification
- Requires `OPENAI_API_KEY` (and optional `OPENAI_MODEL`) in the environment.  
- Summaries generated via `openai.ChatCompletion` with a deterministic fallback if the API fails.  
- Language preference (`/language`) mapped to English, Russian, or Uzbek instructions before invoking OpenAI.  
- Each summary is classified (OpenAI + keyword fallback) into a legal domain when Lex.uz metadata is absent, so digests display an appropriate heading.  
- PDF attachments are ingested (text extraction + OCR fallback) so summaries remain informative even when no HTML content is available.
- Logs warnings when the OpenAI requests fail so operators can investigate.

## Testing & Validation Criteria
**Module Completion Criteria:**
- **Bot**: Responds correctly to `/start` and manages subscriptions.  
- **Trigger**: `/update` and `/latest` respect stored domains and display refresh timestamp.  
- **Scraper**: Detects updates, tags domains, and exposes canonical ids/timestamps.  
- **AI Summary**: Calls OpenAI with defined system prompt and falls back gracefully on failure.  
- **Notifications**: Avoid duplicate alerts and emit structured error messages when upstream issues occur.  
- **Logging**: Writes JSON or structured text logs under `/logs` for delivered digests and errors.

**Quality Checks:**
- Linting: `flake8` passes.  
- Unit & integration tests: ≥ 80% aggregate coverage, including subscription filtering and dedupe.  
- Manual Telegram session verifying domain subscription flow, digest formatting, and error messaging.

---

## Deployment Notes
**Local Initialization:**
```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

**Testing Commands:**
```
pytest tests/
flake8 .
```

**Local Server Launch:**
- Run FastAPI app on port 8080.  
- Register bot with Telegram BotFather.  
- Set webhook or polling mode.

**Final Review Checklist:**
- ✅ Functional prototype operational with domain-targeted digests  
- ✅ AI summaries generated correctly or fallback invoked  
- ✅ Updates delivered without duplicates and with freshness timestamp  
- ✅ Inline error messages shown for scraping/summarization failures  
- ✅ Logs saved locally under `/logs`

---

## Future Extensions
- Automated scheduling engine honoring `/setfrequency` preferences  
- Persistent data store (SQLite/PostgreSQL) for subscriptions and history  
- Advanced relevance scoring and keyword filters within domains  
- Multi-language interface (English, Russian, Uzbek)

**End of GEMINI.md — Telescope Prototype Specification**
