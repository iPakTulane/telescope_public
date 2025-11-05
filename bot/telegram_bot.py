from __future__ import annotations

import asyncio
import json
import logging
import os
from collections import defaultdict
from typing import Dict, Iterable, List, Optional, Set, Tuple, cast

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from ai.summarizer import classify_summary_domain, summarize_text
from config.logging_config import setup_logging
from scraper.lex_scraper import ScraperError, get_new_laws
from storage.sqlite_store import PreferenceStore

# Load environment variables
load_dotenv()
setup_logging()
logger = logging.getLogger(__name__)

SUPPORTED_DOMAINS: Set[str] = {
    "general",
    "banking",
    "finance",
    "tax law",
    "economic",
    "corporate",
    "civil",
    "criminal",
    "administrative",
    "health",
    "education",
    "labor",
    "environment",
    "transport",
}

DISPLAY_DOMAIN_ALIAS = {
    "bank": "Banking",
    "banking": "Banking",
    "финансы": "Finance",
    "finance": "Finance",
    "финансовое право": "Finance",
    "tax": "Tax Law",
    "tax law": "Tax Law",
    "налог": "Tax Law",
    "economic": "Economic",
    "эконом": "Economic",
    "corporate": "Corporate",
    "company": "Corporate",
    "civil": "Civil",
    "граждан": "Civil",
    "criminal": "Criminal",
    "уголов": "Criminal",
    "administrative": "Administrative",
    "администр": "Administrative",
    "health": "Health",
    "medical": "Health",
    "education": "Education",
    "school": "Education",
    "labor": "Labor",
    "employment": "Labor",
    "environment": "Environment",
    "ecology": "Environment",
    "transport": "Transport",
    "logistics": "Transport",
    "general": "General",
}

SUPPORTED_LANGUAGES = {
    "en": "en",
    "english": "en",
    "ru": "ru",
    "russian": "ru",
    "uz": "uz",
    "uzbek": "uz",
}

LANGUAGE_LABELS = {
    "en": "English",
    "ru": "Russian",
    "uz": "Uzbek",
}

store = PreferenceStore()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a welcome message with basic guidance."""
    await update.message.reply_text(
        "👋 Hi! I’m Telescope Bot, your legal digest assistant.\n"
        "- Use /update to get the latest law summaries.\n"
        "- Focus on topics with /subscribe <domain>.\n"
        "- Switch summary language with /language <english|russian|uzbek>.\n"
        "- Need more commands? Try /help."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Display available bot commands."""
    help_message = (
        "📘 Core Commands:\n"
        "- /start — Bot introduction.\n"
        "- /subscribe <domain> — Add a domain (e.g., tax, finance) to your profile.\n"
        "- /unsubscribe <domain> — Remove a specific domain from your focus.\n"
        "- /subscriptions — List your current subscriptions.\n"
        "- /update — Get the latest digest for your subscribed domains.\n"
        "- /latest — See the most recent law in your domains.\n"
        "- /setfrequency <daily|weekly|off> — Set how often you get updates.\n"
        "- /language <english|russian|uzbek> — Change summary language.\n"
        "- /help — Display all available commands."
    )
    await update.message.reply_text(help_message)


async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Update or display the user's preferred summary language."""
    chat_id = update.effective_chat.id
    args = context.args or []

    if not args:
        current = LANGUAGE_LABELS.get(_get_user_language(chat_id), "English")
        await update.message.reply_text(
            f"Current summary language: {current}.\n"
            "Use /language <english|russian|uzbek> to change it."
        )
        return

    choice = normalize_language(" ".join(args))
    if choice not in LANGUAGE_LABELS:
        await update.message.reply_text(
            "Unsupported language.\n"
            "Choose one of: English, Russian, Uzbek."
        )
        return

    _set_user_language(chat_id, choice)
    label = LANGUAGE_LABELS[choice]
    await update.message.reply_text(f"Summary language set to {label}.")
    log_event("language_updated", chat_id=chat_id, language=choice)


async def subscribe_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Register the requested domain for the user."""
    chat_id = update.effective_chat.id
    domain_input = " ".join(context.args).strip() if context.args else ""

    if not domain_input:
        await update.message.reply_text(
            "Please specify a domain, e.g. /subscribe corporate. "
            f"Popular domains: {format_domain_list(SUPPORTED_DOMAINS)}."
        )
        return

    domain_key = normalize_domain(domain_input)
    domains = _get_user_domains(chat_id)

    if domain_key in domains:
        message = f"You're already subscribed to {format_domain(domain_key)}."
    else:
        _add_subscription(chat_id, domain_key)
        message = f"Subscribed to {format_domain(domain_key)} updates."
        if domain_key not in SUPPORTED_DOMAINS:
            message += " (custom domain)"

    current_domains = _get_user_domains(chat_id)
    message += subscription_status_suffix(current_domains)
    await update.message.reply_text(message)
    log_event(
        "subscription_added",
        chat_id=chat_id,
        domain=domain_key,
        subscriptions=sorted(current_domains),
    )


async def unsubscribe_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Remove a domain subscription for the user."""
    chat_id = update.effective_chat.id
    domain_input = " ".join(context.args).strip() if context.args else ""

    if not domain_input:
        await update.message.reply_text(
            "Please specify which domain to remove, e.g. /unsubscribe corporate."
        )
        return

    domain_key = normalize_domain(domain_input)
    domains = _get_user_domains(chat_id)

    if domain_key not in domains:
        await update.message.reply_text(
            f"You're not subscribed to {format_domain(domain_key)}."
            + subscription_status_suffix(domains)
        )
        return

    _remove_subscription(chat_id, domain_key)
    domains = _get_user_domains(chat_id)
    await update.message.reply_text(
        f"Removed {format_domain(domain_key)} from your subscriptions."
        + subscription_status_suffix(domains)
    )
    log_event(
        "subscription_removed",
        chat_id=chat_id,
        domain=domain_key,
        subscriptions=sorted(domains),
    )


async def subscriptions_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Display the user's current domain subscriptions."""
    chat_id = update.effective_chat.id
    domains = _get_user_domains(chat_id)

    if not domains:
        await update.message.reply_text(
            "You are not subscribed to any domains yet. "
            "Use /subscribe <domain> to focus on the topics you care about."
        )
        return

    await update.message.reply_text(
        "You currently follow: " + format_domain_list(domains)
    )


async def latest_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Deliver the newest law that matches the user's domain filters."""
    chat_id = update.effective_chat.id
    await update.message.reply_text("Fetching the latest update...")

    try:
        new_laws = get_new_laws()
    except ScraperError as err:
        log_event("scraper_unavailable", chat_id=chat_id, error=str(err))
        await update.message.reply_text(
            "Lex.uz is currently unavailable. Please try again later."
        )
        return
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Unexpected error in /latest for chat %s", chat_id)
        log_event("latest_failed", chat_id=chat_id, error=str(exc))
        await update.message.reply_text(
            "Something went wrong while retrieving updates. Please try again later."
        )
        return

    domains = _get_user_domains(chat_id)
    language = _get_user_language(chat_id)
    processed_laws = [_prepare_law_entry(law, language) for law in new_laws]
    delivered_ids = _get_delivered_ids(chat_id)
    law = _first_unseen_law(processed_laws, domains, delivered_ids)
    if not new_laws:
        await update.message.reply_text("No new laws available from Lex.uz right now.")
        return
    if not law:
        await update.message.reply_text(
            "No recent laws match your subscriptions. Try /subscribe to add more domains."
        )
        return

    law_id = law.get("id")
    new_ids = {law_id} if law_id else set()
    message = format_law_digest([law], new_ids=new_ids, language=language, include_index=False)
    await update.message.reply_text(message)
    if law_id:
        _add_delivered_ids(chat_id, {law_id})
    log_event(
        "latest_delivered",
        chat_id=chat_id,
        delivered_ids=[law_id] if law_id else [],
        domains=list(domains),
        language=language,
    )


async def update_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a digest of updates filtered by the user's subscribed domains."""
    chat_id = update.effective_chat.id
    await update.message.reply_text("Checking for updates...")

    try:
        new_laws = get_new_laws()
    except ScraperError as err:
        log_event("scraper_unavailable", chat_id=chat_id, error=str(err))
        await update.message.reply_text(
            "Lex.uz is currently unavailable. Please try again later."
        )
        return
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Unexpected error in /update for chat %s", chat_id)
        log_event("update_failed", chat_id=chat_id, error=str(exc))
        await update.message.reply_text(
            "Something went wrong while retrieving updates. Please try again later."
        )
        return

    if not new_laws:
        await update.message.reply_text("No new laws found.")
        log_event("update_empty_feed", chat_id=chat_id, domains=_get_user_domains(chat_id))
        return

    domains = _get_user_domains(chat_id)
    language = _get_user_language(chat_id)
    processed_laws = [_prepare_law_entry(law, language) for law in new_laws]
    delivered_ids = _get_delivered_ids(chat_id)
    filtered = _filter_laws_by_domains(processed_laws, domains)

    if not filtered:
        await update.message.reply_text(
            "No new laws found for your subscriptions. "
            "Use /subscribe <domain> to broaden your feed."
        )
        log_event("update_no_matches", chat_id=chat_id, domains=list(domains))
        return

    unseen_laws, new_ids = _filter_unseen_laws(filtered, delivered_ids)

    if not unseen_laws:
        await update.message.reply_text(
            "No new laws since your last update. Try again later or adjust your subscriptions."
        )
        log_event("update_no_new", chat_id=chat_id, domains=list(domains))
        return

    message = format_law_digest(unseen_laws, new_ids, language)
    await update.message.reply_text(message)

    _add_delivered_ids(
        chat_id,
        {law.get("id") for law in unseen_laws if law.get("id")},
    )
    log_event(
        "update_delivered",
        chat_id=chat_id,
        delivered_ids=list(new_ids),
        domains=list(domains),
        language=language,
        count=len(unseen_laws),
    )


def format_law_digest(
    laws: List[Dict[str, Optional[str]]],
    new_ids: Set[Optional[str]],
    language: str,
    include_index: bool = True,
) -> str:
    """Build a structured digest with domain prefixes for each entry."""
    processed: Dict[str, List[Dict[str, Optional[str]]]] = defaultdict(list)

    for law in laws:
        display_domain = law.get("__display_domain") or _normalize_display_domain(law.get("domain"))
        summary_text = law.get("__summary") or _generate_summary(law, language)

        law_copy = dict(law)
        law_copy["__display_domain"] = display_domain
        law_copy["__summary"] = summary_text
        law_copy["__normalized_domain"] = normalize_domain(display_domain)
        processed[display_domain.upper()].append(law_copy)

    entries: List[str] = []
    counter = 1
    for domain_label in sorted(processed.keys()):
        for law in processed[domain_label]:
            prefix = f"{counter}. " if include_index else "- "
            summary_text = law["__summary"]

            headline = f"{prefix}{domain_label} • {summary_text}".strip()

            link = _normalize_lex_link(
                law.get("link") or law.get("detail_url"), law.get("id")
            )

            entry_lines = [headline]
            if link:
                entry_lines.append(f"Link: {link}")

            entries.append("\n".join(entry_lines))
            counter += 1

    return "\n\n".join(entries)


def _filter_laws_by_domains(
    laws: List[Dict[str, Optional[str]]], domains: Set[str]
) -> List[Dict[str, Optional[str]]]:
    """Filter laws so only subscribed domains remain."""
    if not domains:
        return laws

    normalized_domains = {normalize_domain(domain) for domain in domains}
    filtered: List[Dict[str, Optional[str]]] = []
    for law in laws:
        law_domain = law.get("__normalized_domain")
        if not law_domain:
            law_domain = normalize_domain(law.get("domain") or "general")
        if law_domain in normalized_domains:
            filtered.append(law)

    return filtered


def _filter_unseen_laws(
    laws: List[Dict[str, Optional[str]]], delivered_ids: Set[str]
) -> Tuple[List[Dict[str, Optional[str]]], Set[Optional[str]]]:
    """Split laws into unseen entries and the identifiers considered new."""
    unseen: List[Dict[str, Optional[str]]] = []
    new_ids: Set[Optional[str]] = set()
    for law in laws:
        law_id = law.get("id")
        if law_id and law_id in delivered_ids:
            continue
        unseen.append(law)
        if law_id:
            new_ids.add(law_id)
    return unseen, new_ids


def _first_unseen_law(
    laws: List[Dict[str, Optional[str]]],
    domains: Set[str],
    delivered_ids: Set[str],
) -> Optional[Dict[str, Optional[str]]]:
    """Return the first unseen law matching the user's domain set."""
    filtered = _filter_laws_by_domains(laws, domains)
    for law in filtered:
        law_id = law.get("id")
        if law_id and law_id in delivered_ids:
            continue
        return law
    return None


def normalize_domain(domain: str) -> str:
    """Normalize a domain string for comparison and storage."""
    normalized = _normalize_display_domain(domain)
    return normalized.lower()


def normalize_language(language: str) -> str:
    """Normalize a language string to its internal code."""
    key = language.strip().lower()
    return SUPPORTED_LANGUAGES.get(key, "")


def format_domain(domain: str) -> str:
    """Return a human-friendly domain label."""
    return _normalize_display_domain(domain)


def format_domain_list(domains: Iterable[str]) -> str:
    """Render a comma-separated list of domain labels."""
    return ", ".join(sorted(format_domain(domain) for domain in domains))


def subscription_status_suffix(domains: Set[str]) -> str:
    """Provide a status statement reflecting the user's domain list."""
    if not domains:
        return "\nYou currently receive updates from all domains."
    return "\nCurrent subscriptions: " + format_domain_list(domains)


def _get_user_domains(chat_id: int) -> Set[str]:
    return store.get_domains(chat_id)


def _add_subscription(chat_id: int, domain: str) -> None:
    store.add_subscription(chat_id, domain)


def _remove_subscription(chat_id: int, domain: str) -> None:
    store.remove_subscription(chat_id, domain)


def _get_delivered_ids(chat_id: int) -> Set[str]:
    return store.get_delivered_ids(chat_id)


def _add_delivered_ids(chat_id: int, law_ids: Iterable[str]) -> None:
    store.add_delivered_ids(chat_id, law_ids)


def _get_user_language(chat_id: int) -> str:
    return store.get_language(chat_id)


def _set_user_language(chat_id: int, language: str) -> None:
    store.set_language(chat_id, language)


def log_event(event: str, **fields: object) -> None:
    """Emit a structured log line for operational events."""
    payload = {"event": event}
    for key, value in fields.items():
        if isinstance(value, set):
            payload[key] = sorted(value)
        elif isinstance(value, list):
            payload[key] = value
        else:
            payload[key] = value
    logger.info(json.dumps(payload))


def _normalize_lex_link(link: Optional[str], law_id: Optional[str] = None) -> Optional[str]:
    """Ensure Lex.uz links point to canonical locale-neutral URLs."""
    if not link:
        return None
    if "lex.uz" not in link:
        return link
    if law_id and law_id.isdigit():
        return f"https://lex.uz/docs/{law_id}"
    sanitized = link.replace("https://lex.uz/uz/", "https://lex.uz/")
    sanitized = sanitized.replace("/-", "/")
    return sanitized


def _fallback_title(language: str) -> str:
    """Provide a localized fallback title when no summary or title exists."""
    return {
        "ru": "Законодательное обновление доступно.",
        "uz": "Qonunchilik yangiligi mavjud.",
    }.get(language, "Legislative update available.")


def _normalize_display_domain(raw: Optional[str]) -> str:
    if not raw:
        return "General"
    cleaned = raw.strip()
    if not cleaned:
        return "General"
    key = cleaned.lower()
    if key in DISPLAY_DOMAIN_ALIAS:
        return DISPLAY_DOMAIN_ALIAS[key]
    return cleaned.title()


def _prepare_law_entry(law: Dict[str, Optional[str]], language: str) -> Dict[str, Optional[str]]:
    law_copy = dict(law)
    summary_text = _generate_summary(law_copy, language)
    display_domain = _normalize_display_domain(law_copy.get("domain"))
    if display_domain.lower() == "general":
        classified = classify_summary_domain(summary_text, language=language)
        display_domain = _normalize_display_domain(classified)

    law_copy["__summary"] = summary_text
    law_copy["__display_domain"] = display_domain
    law_copy["__normalized_domain"] = normalize_domain(display_domain)
    return law_copy


def _generate_summary(law: Dict[str, Optional[str]], language: str) -> str:
    summary_source = (law.get("summary") or "").strip()
    summary = summarize_text(summary_source, language=language) if summary_source else ""

    if not summary or summary.lower() == "no summary available.":
        summary = law.get("title") or _fallback_title(language)

    return summary.strip()


def run_bot() -> None:
    """Start the bot."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    application = Application.builder().token(os.getenv("TELEGRAM_TOKEN")).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("language", language_command))
    application.add_handler(CommandHandler("subscribe", subscribe_command))
    application.add_handler(CommandHandler("unsubscribe", unsubscribe_command))
    application.add_handler(CommandHandler("subscriptions", subscriptions_command))
    application.add_handler(CommandHandler("latest", latest_command))
    application.add_handler(CommandHandler("update", update_command))

    application.run_polling(close_loop=False, stop_signals=None)


if __name__ == "__main__":
    run_bot()
