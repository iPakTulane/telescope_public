# Telescope Prototype Operator Guide

## Overview
Telescope is a Telegram-first assistant that tracks new legislation on Lex.uz, enriches it with AI summaries, and delivers domain-filtered digests to subscribed users. This document explains how to prepare the environment, launch the prototype, and validate the core flows during MVP development.

## Prerequisites
- Python 3.10 or newer
- `pip` available on your PATH
- Telegram Bot token stored in `.env`
- OpenAI API key (for AI summarisation) stored in `.env`
- Optional: `python3 -m venv` for virtual environment management

## Setup
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Populate `.env` with your API credentials:
```bash
TELEGRAM_TOKEN=your-telegram-token-here
OPENAI_API_KEY=your-openai-api-key
# Optional override if you prefer a different OpenAI model
# OPENAI_MODEL=gpt-4o-mini
```

A local SQLite database (`telescope.db`) is created automatically to persist user subscriptions, language preferences, and delivered law history.

## Running the Prototype
Use the helper script to launch FastAPI and the polling Telegram bot:
```bash
./scripts/run_local.sh
```

The API exposes a health endpoint at `http://localhost:8080/` and runs the Telegram bot in polling mode. Ensure the bot token is valid and the bot is not connected elsewhere.

## Core Commands (MVP Target)
| Command | Purpose | Notes |
|---------|---------|-------|
| `/start` | Greets the user and explains available commands | Implemented |
| `/help` | Lists all supported commands with brief guidance | Implemented |
| `/subscribe <domain>` | Adds a domain (e.g., `tax`, `finance`) to the user profile | Implemented |
| `/unsubscribe <domain>` | Removes a domain from the profile | Implemented |
| `/subscriptions` | Lists current domain subscriptions | Implemented |
| `/update` | Sends the latest digest for subscribed domains | Implemented |
| `/latest` | Returns the most recent law in subscribed domains | Implemented |
| `/language <english|russian|uzbek>` | Sets preferred summary language (default English) | Implemented |
| `/setfrequency <daily|weekly|off>` | Stores notification frequency preference | Placeholder for future scheduler |

## Testing & Validation
Run linting and unit tests:
```bash
pytest tests/
flake8 .
```
Recommended manual checks:
- Trigger `/start`, `/help`, `/update`, `/subscriptions`, `/language` in Telegram.
- Inspect `/logs` for request/response metadata and error reports.

## Troubleshooting
- **Bot not responding:** verify the token in `.env`, ensure the bot is not connected via webhook elsewhere.
- **Scraper errors:** check connectivity to `https://lex.uz/uz/` and review `logs/` for stack traces.
- **AI Summaries & Domains:** confirm `OPENAI_API_KEY` is set and reachable; check logs for `OpenAI summarization failed` warnings indicating fallback mode. Domain headings come from Lex.uz metadata or OpenAI classification of the summary—if items remain `GENERAL`, inspect the raw summary text and classifier logs before adjusting heuristics.

## Next Steps
- Implement domain-aware scraping and subscription storage.
- Refine AI-based summarisation quality using OpenAI API responses while keeping deterministic fallback copy. 
- Persist structured logs under `/logs` and ensure error messages surface to end users.
- Finalise integration tests covering subscription filtering and duplicate suppression.
