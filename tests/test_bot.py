import asyncio
import unittest
from types import SimpleNamespace
from typing import List
from unittest.mock import AsyncMock, MagicMock, patch

import bot.telegram_bot as telegram_bot
from scraper.lex_scraper import ScraperError
from storage.sqlite_store import PreferenceStore


def _make_update(chat_id: int) -> SimpleNamespace:
    """Create a lightweight Update surrogate for testing."""
    return SimpleNamespace(
        effective_chat=SimpleNamespace(id=chat_id),
        message=SimpleNamespace(reply_text=AsyncMock()),
    )


def _make_context(args: List[str]) -> SimpleNamespace:
    """Create a lightweight Context surrogate for testing."""
    return SimpleNamespace(args=args)


class TestBotCommands(unittest.TestCase):
    """Unit tests for Telegram command handlers."""

    def setUp(self) -> None:
        try:
            telegram_bot.store.close()
        except Exception:
            pass
        telegram_bot.store = PreferenceStore(db_path=":memory:")

    def test_subscribe_command_adds_domain(self) -> None:
        update = _make_update(chat_id=100)
        context = _make_context(["tax", "law"])

        asyncio.run(telegram_bot.subscribe_command(update, context))

        self.assertIn(
            "tax law", telegram_bot.store.get_domains(100)
        )
        update.message.reply_text.assert_awaited()

    def test_help_command_lists_core_commands(self) -> None:
        update = _make_update(chat_id=150)
        context = _make_context([])

        asyncio.run(telegram_bot.help_command(update, context))

        update.message.reply_text.assert_awaited()
        message = update.message.reply_text.await_args.args[0]
        self.assertIn("/start", message)
        self.assertIn("/subscribe", message)
        self.assertIn("/language", message)
        self.assertIn("/help", message)

    def test_unsubscribe_command_handles_missing(self) -> None:
        update = _make_update(chat_id=200)
        context = _make_context(["finance"])

        asyncio.run(telegram_bot.unsubscribe_command(update, context))

        update.message.reply_text.assert_awaited()
        self.assertTrue(update.message.reply_text.await_args_list)
        message = update.message.reply_text.await_args_list[-1].args[0]
        self.assertIn("not subscribed", message.lower())

    def test_language_command_sets_preference(self) -> None:
        update = _make_update(chat_id=250)
        context = _make_context(["Russian"])

        asyncio.run(telegram_bot.language_command(update, context))

        self.assertEqual(telegram_bot.store.get_language(250), "ru")
        update.message.reply_text.assert_awaited()

    def test_language_command_reports_current(self) -> None:
        update = _make_update(chat_id=260)
        telegram_bot.store.set_language(260, "uz")
        context = _make_context([])

        asyncio.run(telegram_bot.language_command(update, context))

        update.message.reply_text.assert_awaited()
        message = update.message.reply_text.await_args.args[0]
        self.assertIn("Uzbek", message)

    @patch("bot.telegram_bot.get_new_laws")
    @patch("bot.telegram_bot.summarize_text")
    def test_update_command_filters_domains(
        self,
        mock_summarize: MagicMock,
        mock_get_new_laws: MagicMock,
    ) -> None:
        update = _make_update(chat_id=300)
        context = _make_context([])

        telegram_bot.store.add_subscription(300, "tax law")
        mock_get_new_laws.return_value = [
            {
                "id": "1",
                "title": "Tax Reform Act",
                "summary": "Tax summary",
                "link": "http://example.com/tax",
                "domain": "Tax Law",
                "published_at": "2024-05-01",
            },
            {
                "id": "2",
                "title": "Health Reform",
                "summary": "Health summary",
                "link": "http://example.com/health",
                "domain": "Health",
                "published_at": "2024-05-02",
            },
        ]
        mock_summarize.side_effect = lambda text, language='en', **_: f"{text} digest ({language})."

        asyncio.run(telegram_bot.update_command(update, context))

        self.assertGreaterEqual(len(update.message.reply_text.await_args_list), 2)
        digest = update.message.reply_text.await_args_list[-1].args[0]
        self.assertIn("1. TAX LAW • Tax summary digest (en).", digest)
        self.assertIn("Link: http://example.com/tax", digest)
        self.assertNotIn("Health Reform", digest)
        self.assertIn("1", telegram_bot.store.get_delivered_ids(300))

        # Second call with same payload should yield no new updates.
        asyncio.run(telegram_bot.update_command(update, context))
        message = update.message.reply_text.await_args_list[-1].args[0]
        self.assertIn("no new laws since your last update", message.lower())

    @patch("bot.telegram_bot.get_new_laws")
    def test_update_command_handles_scraper_error(
        self, mock_get_new_laws: MagicMock
    ) -> None:
        update = _make_update(chat_id=350)
        context = _make_context([])

        mock_get_new_laws.side_effect = ScraperError("network down")

        asyncio.run(telegram_bot.update_command(update, context))

        self.assertGreaterEqual(len(update.message.reply_text.await_args_list), 2)
        message = update.message.reply_text.await_args_list[-1].args[0]
        self.assertIn("currently unavailable", message.lower())

    @patch("bot.telegram_bot.summarize_text")
    @patch("bot.telegram_bot.log_event")
    @patch("bot.telegram_bot.get_new_laws")
    def test_update_command_logs_delivery(
        self,
        mock_get_new_laws: MagicMock,
        mock_log_event: MagicMock,
        mock_summarize: MagicMock,
    ) -> None:
        update = _make_update(chat_id=360)
        context = _make_context([])
        telegram_bot.store.reset()
        mock_get_new_laws.return_value = [
            {
                "id": "10",
                "title": "Finance Update",
                "summary": "Finance summary",
                "link": "http://example.com/finance",
                "domain": "Finance",
                "published_at": "2024-05-03",
            }
        ]
        mock_summarize.return_value = "Finance summary digest."

        asyncio.run(telegram_bot.update_command(update, context))

        self.assertGreaterEqual(len(update.message.reply_text.await_args_list), 2)
        mock_log_event.assert_any_call(
            "update_delivered",
            chat_id=360,
            delivered_ids=["10"],
            domains=[],
            language="en",
            count=1,
        )

    @patch("bot.telegram_bot.classify_summary_domain")
    @patch("bot.telegram_bot.get_new_laws")
    @patch("bot.telegram_bot.summarize_text")
    def test_update_command_respects_language_preference(
        self,
        mock_summarize: MagicMock,
        mock_get_new_laws: MagicMock,
        mock_classify: MagicMock,
    ) -> None:
        update = _make_update(chat_id=380)
        context = _make_context([])
        telegram_bot.store.set_language(380, "ru")
        mock_get_new_laws.return_value = [
            {
                "id": "11",
                "title": "Budget Law",
                "summary": "Budget summary",
                "link": "http://example.com/budget",
                "domain": "Finance",
            }
        ]
        mock_summarize.side_effect = lambda text, language='en', **_: f"{language}:{text}"
        mock_classify.return_value = "Finance"

        asyncio.run(telegram_bot.update_command(update, context))

        mock_summarize.assert_called()
        used_language = mock_summarize.call_args.kwargs.get("language") or mock_summarize.call_args.args[1]
        self.assertEqual(used_language, "ru")
        mock_classify.assert_not_called()

    @patch("bot.telegram_bot.classify_summary_domain")
    @patch("bot.telegram_bot.get_new_laws")
    @patch("bot.telegram_bot.summarize_text")
    def test_update_command_classifies_when_domain_general(
        self,
        mock_summarize: MagicMock,
        mock_get_new_laws: MagicMock,
        mock_classify: MagicMock,
    ) -> None:
        update = _make_update(chat_id=390)
        context = _make_context([])
        telegram_bot.store.reset()
        mock_get_new_laws.return_value = [
            {
                "id": "21",
                "title": "New Energy Regulation",
                "summary": "Energy efficiency standards",
                "link": "http://example.com/energy",
                "domain": "General",
            }
        ]
        mock_summarize.return_value = "Energy summary"
        mock_classify.return_value = "Environment"

        asyncio.run(telegram_bot.update_command(update, context))

        digest = update.message.reply_text.await_args_list[-1].args[0]
        self.assertIn("ENVIRONMENT", digest)
        mock_classify.assert_called_once()

    @patch("bot.telegram_bot.log_event")
    @patch("bot.telegram_bot.get_new_laws")
    def test_update_command_empty_feed(
        self,
        mock_get_new_laws: MagicMock,
        mock_log_event: MagicMock,
    ) -> None:
        update = _make_update(chat_id=370)
        context = _make_context([])
        telegram_bot.store.add_subscription(370, "general")
        mock_get_new_laws.return_value = []

        asyncio.run(telegram_bot.update_command(update, context))

        self.assertGreaterEqual(len(update.message.reply_text.await_args_list), 2)
        message = update.message.reply_text.await_args_list[-1].args[0]
        self.assertIn("no new laws found", message.lower())
        mock_log_event.assert_any_call(
            "update_empty_feed",
            chat_id=370,
            domains={"general"},
        )

    @patch("bot.telegram_bot.get_new_laws")
    def test_latest_command_no_matching_domains(
        self, mock_get_new_laws: MagicMock
    ) -> None:
        update = _make_update(chat_id=400)
        context = _make_context([])

        telegram_bot.store.add_subscription(400, "finance")
        mock_get_new_laws.return_value = [
            {
                "id": "1",
                "title": "Tax Law Update",
                "summary": "",
                "link": "http://example.com/tax",
                "domain": "Tax Law",
            }
        ]

        asyncio.run(telegram_bot.latest_command(update, context))

        # First call is "Fetching the latest update..."
        self.assertGreaterEqual(len(update.message.reply_text.await_args_list), 2)
        message = update.message.reply_text.await_args_list[-1].args[0]
        self.assertIn("no recent laws match", message.lower())

    @patch("bot.telegram_bot.log_event")
    @patch("bot.telegram_bot.get_new_laws")
    def test_latest_command_handles_scraper_error(
        self,
        mock_get_new_laws: MagicMock,
        mock_log_event: MagicMock,
    ) -> None:
        update = _make_update(chat_id=450)
        context = _make_context([])
        mock_get_new_laws.side_effect = ScraperError("timeout")

        asyncio.run(telegram_bot.latest_command(update, context))

        self.assertGreaterEqual(len(update.message.reply_text.await_args_list), 2)
        message = update.message.reply_text.await_args_list[-1].args[0]
        self.assertIn("currently unavailable", message.lower())
        mock_log_event.assert_any_call(
            "scraper_unavailable", chat_id=450, error="timeout"
        )


if __name__ == "__main__":
    unittest.main()
