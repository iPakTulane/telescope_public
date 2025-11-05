import unittest

from ai.summarizer import SummarizationError, summarize_text


class TestSummarizer(unittest.TestCase):
    """Validation for the OpenAI-backed summarizer fallback flow."""

    def test_summarize_text_uses_openai_when_available(self) -> None:
        summary = summarize_text(
            "Legislation update content here.",
            language="ru",
            _generator=lambda text, language: f"OpenAI summary for {language}: {text[:10]}",
        )
        self.assertTrue(summary.startswith("OpenAI summary for ru"), summary)

    def test_summarize_text_fallback_on_error(self) -> None:
        text = (
            "Sentence one explains the change. "
            "Sentence two highlights key stakeholders. "
            "Sentence three notes timelines. "
            "Sentence four should be trimmed."
        )

        summary = summarize_text(
            text,
            _generator=lambda *_: (_ for _ in ()).throw(SummarizationError("Boom")),
        )
        self.assertIn("Summary unavailable", summary)
        self.assertIn("Sentence one explains the change.", summary)

    def test_summarize_text_empty(self) -> None:
        self.assertEqual(summarize_text(""), "No summary available.")

    def test_summarize_text_cleans_whitespace(self) -> None:
        summary = summarize_text(
            "Line one.\nLine two.\nLine three.\nLine four.",
            _generator=lambda *_: "",
        )
        self.assertIn("Summary unavailable", summary)
        self.assertIn("Line one.", summary)

    def test_summarize_text_respects_language_fallback(self) -> None:
        summary = summarize_text(
            "Это пример. Второе предложение.",
            language="ru",
            _generator=lambda *_: "",
        )
        self.assertIn("Краткое изложение недоступно", summary)


if __name__ == "__main__":
    unittest.main()
