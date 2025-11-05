from __future__ import annotations

import re
import logging
from typing import Dict, List, Optional, Union
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup, Tag

LEX_UZ_URL = "https://lex.uz/uz/"
LEX_UZ_BASE = "https://lex.uz/"
_DOMAIN_ATTR_CANDIDATES = (
    "data-domain",
    "data-category",
    "data-category-name",
    "data-branch",
    "data-direction",
    "data-section",
    "data-subject",
    "data-topic",
)
_DOMAIN_CLASS_CANDIDATES = [
    ("span", "dd-table__main-subject"),
    ("span", "dd-table__main-subtitle"),
    ("span", "dd-table__subj"),
    ("span", "dd-table__main-category"),
    ("span", "dd-table__main-branch"),
    ("span", "dd-table__main-direction"),
    ("span", "dd-table__main-theme"),
    ("td", "dd-table__main-subject"),
    ("td", "dd-table__main-subtitle"),
    ("td", "dd-table__subj"),
    ("td", "dd-table__main-category"),
    ("td", "dd-table__main-branch"),
    ("td", "dd-table__main-direction"),
]
_DOMAIN_HEADING_CANDIDATES = [
    ("div", "dd-table__main-head"),
    ("div", "dd-table__main-heading"),
    ("div", "dd-table__main-title"),
    ("tr", "dd-table__main-title"),
]
_SUMMARY_CLASS_MARKERS = ["badge-nine", "badge-warning", "badge"]

_DOMAIN_ALIAS_MAP = {
    "bank": "Banking",
    "banking": "Banking",
    "банковское дело": "Banking",
    "банк": "Banking",
    "финансы": "Finance",
    "finance": "Finance",
    "финансовое право": "Finance",
    "налоги": "Tax Law",
    "налог": "Tax Law",
    "налоговое право": "Tax Law",
    "tax": "Tax",
    "tax law": "Tax Law",
    "экономика": "Economic",
    "economic": "Economic",
    "здравоохранение": "Health",
    "health": "Health",
    "образование": "Education",
    "education": "Education",
    "труд": "Labor",
    "трудовое право": "Labor",
    "labor": "Labor",
    "экология": "Environment",
    "environment": "Environment",
    "транспорт": "Transport",
    "transport": "Transport",
    "общие": "General",
    "general": "General",
}

logger = logging.getLogger(__name__)


class ScraperError(RuntimeError):
    """Represents failures while fetching or parsing Lex.uz updates."""


def get_new_laws() -> List[Dict[str, Optional[str]]]:
    """Fetch and parse the Lex.uz latest laws table with domain metadata."""
    try:
        response = requests.get(LEX_UZ_URL, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as err:
        logger.error("Failed to fetch Lex.uz content: %s", err)
        raise ScraperError("Unable to reach Lex.uz") from err

    soup = BeautifulSoup(response.text, "html.parser")
    news_section = soup.find("div", class_="dd-table__main")
    if not isinstance(news_section, Tag):
        logger.warning("Lex.uz response missing expected news section")
        return []

    new_laws: List[Dict[str, Optional[str]]] = []
    for item in news_section.find_all("tr", class_="dd-table__main-item"):
        title_link_tag = item.find("a", class_="lx_link")
        summary_tag = _find_summary_tag(item)

        if not title_link_tag or not summary_tag:
            continue

        raw_link = title_link_tag.get("href", "") or ""
        if raw_link.startswith("http"):
            absolute_link = raw_link
        else:
            absolute_link = urljoin(LEX_UZ_BASE, raw_link.lstrip("/"))
        canonical_id = _extract_canonical_id(absolute_link)
        new_laws.append(
            {
                "id": canonical_id,
                "title": title_link_tag.get_text(strip=True),
                "link": absolute_link,
                "detail_url": absolute_link,
                "summary": summary_tag.get_text(strip=True),
                "domain": _extract_domain(item),
                "published_at": _extract_published_at(item),
            }
        )

    return new_laws


def _find_summary_tag(row: Tag) -> Optional[Tag]:
    """Locate the summary badge within a table row."""
    for marker in _SUMMARY_CLASS_MARKERS:
        summary_tag = row.find(
            "span",
            class_=lambda css_classes, m=marker: _class_contains(css_classes, m),
        )
        if summary_tag:
            return summary_tag
    return None


def _extract_domain(row: Tag) -> str:
    """Derive the legal domain label from row metadata."""
    for attr in _DOMAIN_ATTR_CANDIDATES:
        value = row.get(attr, "").strip()
        if value:
            normalized = _normalize_domain_label(value)
            if normalized:
                return normalized

    for tag_name, class_name in _DOMAIN_CLASS_CANDIDATES:
        domain_tag = row.find(tag_name, class_=class_name)
        if domain_tag and domain_tag.get_text(strip=True):
            normalized = _normalize_domain_label(domain_tag.get_text(strip=True))
            if normalized:
                return normalized

    for tag_name, class_name in _DOMAIN_HEADING_CANDIDATES:
        heading = row.find_previous(tag_name, class_=class_name)
        if heading and heading.get_text(strip=True):
            normalized = _normalize_domain_label(heading.get_text(strip=True))
            if normalized:
                return normalized

    return "General"


def _extract_published_at(row: Tag) -> Optional[str]:
    """Pull the publication timestamp (ISO format when available)."""
    time_tag = row.find("time")
    if time_tag:
        datetime_attr = time_tag.get("datetime", "").strip()
        if datetime_attr:
            return datetime_attr
        text = time_tag.get_text(strip=True)
        if text:
            return text

    date_candidates = [
        ("span", "dd-table__date"),
        ("td", "dd-table__date"),
        ("div", "dd-table__date"),
    ]
    for tag_name, class_name in date_candidates:
        tag = row.find(tag_name, class_=class_name)
        if tag and tag.get_text(strip=True):
            return tag.get_text(strip=True)

    return None


def _extract_canonical_id(url: str) -> Optional[str]:
    """Extract the canonical document identifier from the URL path."""
    if not url:
        return None

    path = urlparse(url).path
    segments = [segment for segment in path.split("/") if segment]
    for segment in reversed(segments):
        match = re.search(r"\d+", segment)
        if match:
            return match.group(0)
    return segments[-1] if segments else None


def _class_contains(
    class_attr: Optional[Union[List[str], str]], marker: str
) -> bool:
    """Check whether a class attribute contains a specific marker."""
    if not class_attr or not marker:
        return False
    if isinstance(class_attr, list):
        return any(marker in value for value in class_attr if value)
    return marker in class_attr


def _normalize_domain_label(raw: str) -> str:
    """Normalize source domain strings into consistent English labels."""
    cleaned = raw.strip()
    if not cleaned:
        return "General"

    simplified = re.sub(r"[\s\-/]+", " ", cleaned.lower())
    simplified = re.sub(r"[^\w\s]", "", simplified).strip()
    if not simplified:
        return "General"

    candidates = [simplified]
    first_token = simplified.split(" ", 1)[0]
    if first_token and first_token != simplified:
        candidates.append(first_token)

    for candidate in candidates:
        if candidate in _DOMAIN_ALIAS_MAP:
            return _DOMAIN_ALIAS_MAP[candidate]

    return cleaned.title()
