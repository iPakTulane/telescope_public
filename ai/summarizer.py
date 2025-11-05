from __future__ import annotations

import logging
import os
import re
import textwrap
from typing import Callable, Optional

logger = logging.getLogger(__name__)


BASE_SYSTEM_PROMPT = textwrap.dedent(
    """\
    You generate concise (1-3 sentence) summaries for legislative updates.
    Focus on the core change, effects, and effective timing when available.
    Avoid bullet points, markdown, or hyperlinks.
    """
)

LANGUAGE_SYSTEM_SUFFIX = {
    "en": "Respond in English.",
    "ru": "Отвечай исключительно на русском языке.",
    "uz": "Javoblarni faqat o'zbek tilida yozing.",
}

LANGUAGE_INSTRUCTIONS = {
    "en": "Summarize the following text in English.",
    "ru": "Сделай краткое резюме следующего текста на русском языке.",
    "uz": "Quyidagi matnni o'zbek tilida qisqa mazmun qilib yozing.",
}

FALLBACK_MESSAGES = {
    "en": "Summary unavailable. Original excerpt: {excerpt}",
    "ru": "Краткое изложение недоступно. Исходный фрагмент: {excerpt}",
    "uz": "Qisqa mazmun mavjud emas. Asl parcha: {excerpt}",
}

CLASSIFICATION_LABELS = [
    "General",
    "Banking",
    "Finance",
    "Tax Law",
    "Economic",
    "Corporate",
    "Civil",
    "Criminal",
    "Administrative",
    "Health",
    "Education",
    "Labor",
    "Environment",
    "Transport",
]

CLASSIFICATION_ALIAS = {
    "bank": "Banking",
    "banking": "Banking",
    "финансы": "Finance",
    "finance": "Finance",
    "budget": "Finance",
    "налог": "Tax Law",
    "tax": "Tax Law",
    "налоговый": "Tax Law",
    "эконом": "Economic",
    "industry": "Economic",
    "corporate": "Corporate",
    "компания": "Corporate",
    "civil": "Civil",
    "граждан": "Civil",
    "criminal": "Criminal",
    "уголов": "Criminal",
    "administrative": "Administrative",
    "администр": "Administrative",
    "health": "Health",
    "медицин": "Health",
    "education": "Education",
    "образован": "Education",
    "labor": "Labor",
    "employment": "Labor",
    "труд": "Labor",
    "environment": "Environment",
    "эколог": "Environment",
    "transport": "Transport",
    "транспорт": "Transport",
}

CLASSIFICATION_KEYWORDS = {
    "Banking": ["bank", "banking", "credit institution"],
    "Finance": ["finance", "budget", "financial", "investment"],
    "Tax Law": ["tax", "duty", "customs"],
    "Economic": ["industry", "economic", "development"],
    "Corporate": ["company", "corporate", "enterprise"],
    "Civil": ["civil", "property", "contract"],
    "Criminal": ["criminal", "crime", "penal"],
    "Administrative": ["administrative", "procedure", "compliance"],
    "Health": ["health", "medical", "pharm"],
    "Education": ["education", "school", "university"],
    "Labor": ["labor", "employment", "worker", "trade union"],
    "Environment": ["environment", "ecology", "environmental"],
    "Transport": ["transport", "logistics", "traffic"],
}

CLASSIFICATION_SYSTEM_PROMPT = textwrap.dedent(
    """\
    You classify legislative updates into legal domains. Respond with EXACTLY one label from this list:
    {labels}
    Reply with only the label text, nothing else.
    """
).format(labels=", ".join(CLASSIFICATION_LABELS))

SummaryGenerator = Callable[[str, str], str]


class SummarizationError(RuntimeError):
    """Raised when the OpenAI API cannot produce a summary."""


def summarize_text(text: str, language: str = "en", *, _generator: Optional[SummaryGenerator] = None) -> str:
    """Generate a concise summary for the supplied text using OpenAI with fallback.

    Args:
        text: Raw text to summarize.
        language: ISO-like language code (`en`, `ru`, `uz`).
        _generator: Injectable callable (used for testing) that returns a summary.

    Returns:
        A summary string between one and three sentences, or a fallback message if
        the OpenAI API is unavailable.
    """
    cleaned = _clean_input(text)
    language_code = language if language in LANGUAGE_INSTRUCTIONS else "en"
    if not cleaned:
        return {
            "ru": "Краткое изложение недоступно.",
            "uz": "Qisqa mazmun mavjud emas.",
        }.get(language_code, "No summary available.")
    generator = _generator or _generate_with_openai
    try:
        summary = generator(cleaned, language_code)
        summary = _normalize_summary(summary)
        if summary:
            return summary
    except SummarizationError as exc:
        logger.warning("OpenAI summarization failed: %s", exc)
    except Exception as exc:  # pylint: disable=broad-except
        logger.warning("Unexpected summarization error: %s", exc)

    return _fallback_summary(cleaned, language_code)


def classify_summary_domain(
    summary: str,
    language: str = "en",
    *,
    _classifier: Optional[Callable[[str, str], str]] = None,
) -> Optional[str]:
    """Determine the legal domain for a summary using OpenAI with keyword fallback."""
    cleaned = _clean_input(summary)
    if not cleaned:
        return None

    language_code = language if language in LANGUAGE_INSTRUCTIONS else "en"
    classifier = _classifier or _classify_with_openai
    try:
        label = classifier(cleaned, language_code)
        normalized = _normalize_domain_label(label)
        if normalized:
            return normalized
    except SummarizationError as exc:
        logger.warning("OpenAI classification failed: %s", exc)
    except Exception as exc:  # pylint: disable=broad-except
        logger.warning("Unexpected classification error: %s", exc)

    return _keyword_classification(cleaned)


def _generate_with_openai(text: str, language: str) -> str:
    """Invoke the OpenAI ChatCompletion API and return the summary text."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise SummarizationError("OPENAI_API_KEY is not configured.")

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    language_instruction = LANGUAGE_INSTRUCTIONS.get(language, LANGUAGE_INSTRUCTIONS["en"])
    system_content = f"{BASE_SYSTEM_PROMPT} {LANGUAGE_SYSTEM_SUFFIX.get(language, LANGUAGE_SYSTEM_SUFFIX['en'])}"

    try:
        from openai import OpenAI  # type: ignore

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_content},
                {"role": "user", "content": f"{language_instruction}\n\n{text}"},
            ],
            max_tokens=200,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except ModuleNotFoundError as exc:
        raise SummarizationError("openai package is not installed.") from exc
    except AttributeError:
        # Fall back to legacy API if the installed version still supports openai.ChatCompletion
        try:
            import openai  # type: ignore

            openai.api_key = api_key
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": f"{language_instruction}\n\n{text}"},
                ],
                max_tokens=200,
                temperature=0.3,
            )
            return response["choices"][0]["message"]["content"].strip()
        except Exception as legacy_exc:  # pylint: disable=broad-except
            raise SummarizationError(str(legacy_exc)) from legacy_exc
    except Exception as exc:  # pylint: disable=broad-except
        raise SummarizationError(str(exc)) from exc



def _fallback_summary(text: str, language: str) -> str:
    """Return a deterministic fallback summary localized to the chosen language."""
    excerpt = text[:200].strip()
    if not excerpt:
        return {
            "ru": "Краткое изложение недоступно.",
            "uz": "Qisqa mazmun mavjud emas.",
        }.get(language, "No summary available.")

    template = FALLBACK_MESSAGES.get(language, FALLBACK_MESSAGES["en"])
    return template.format(excerpt=excerpt)


def _split_sentences(text: str) -> list[str]:
    """Naively split text into sentences for fallback summarization."""
    pattern = re.compile(r"(?<=[.!?])\s+")
    candidates = pattern.split(text)
    sentences: list[str] = []
    for candidate in candidates:
        stripped = candidate.strip()
        if stripped:
            sentences.append(stripped)
    return sentences


def _normalize_summary(summary: str) -> str:
    """Normalize whitespace and length of the OpenAI response."""
    cleaned = _clean_input(summary)
    if not cleaned:
        return ""

    sentences = _split_sentences(cleaned)
    if not sentences:
        return ""

    trimmed = sentences[:3]
    normalized = " ".join(trimmed)
    return normalized.strip()


def _clean_input(text: Optional[str]) -> str:
    """Return a trimmed string for safe downstream processing."""
    if text is None:
        return ""
    return text.replace("\n", " ").strip()


def _classify_with_openai(summary: str, language: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise SummarizationError("OPENAI_API_KEY is not configured.")

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    try:
        from openai import OpenAI  # type: ignore

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": CLASSIFICATION_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Summary:\n{summary}\nLanguage: {language}\nLabel:",
                },
            ],
            max_tokens=20,
            temperature=0,
        )
        return response.choices[0].message.content.strip()
    except ModuleNotFoundError as exc:
        raise SummarizationError("openai package is not installed.") from exc
    except AttributeError:
        try:
            import openai  # type: ignore

            openai.api_key = api_key
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": CLASSIFICATION_SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Summary:\n{summary}\nLanguage: {language}\nLabel:",
                    },
                ],
                max_tokens=20,
                temperature=0,
            )
            return response["choices"][0]["message"]["content"].strip()
        except Exception as legacy_exc:  # pylint: disable=broad-except
            raise SummarizationError(str(legacy_exc)) from legacy_exc
    except Exception as exc:  # pylint: disable=broad-except
        raise SummarizationError(str(exc)) from exc


def _keyword_classification(summary: str) -> Optional[str]:
    lowered = summary.lower()
    for label, keywords in CLASSIFICATION_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return label
    for keyword, label in CLASSIFICATION_ALIAS.items():
        if keyword in lowered:
            return label
    return None


def _normalize_domain_label(label: str) -> Optional[str]:
    cleaned = _clean_input(label)
    if not cleaned:
        return None
    key = cleaned.lower()
    if key in CLASSIFICATION_ALIAS:
        return CLASSIFICATION_ALIAS[key]
    if cleaned.title() in CLASSIFICATION_LABELS:
        return cleaned.title()
    return None


__all__ = ["summarize_text", "classify_summary_domain", "SummarizationError"]
