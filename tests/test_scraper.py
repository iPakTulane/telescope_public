import unittest
from typing import List
from unittest.mock import MagicMock, patch

import requests

from scraper.lex_scraper import ScraperError, get_new_laws


class TestScraper(unittest.TestCase):
    """Unit tests for the Lex.uz scraper module."""

    @patch("scraper.lex_scraper.requests.get")
    def test_get_new_laws_success(self, mock_get: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = """
        <html>
            <body>
                <div class="dd-table__main">
                    <tr class="dd-table__main-item" data-category-name="Банковское дело">
                        <td><a class="lx_link" href="/docs/123">Test Law 1</a></td>
                        <td class="dd-table__date"><time datetime="2024-05-01">01.05.2024</time></td>
                        <td><span class="badge badge-pill badge-nine">Summary 1</span></td>
                    </tr>
                </div>
            </body>
        </html>
        """
        mock_get.return_value = mock_response

        new_laws: List[dict] = get_new_laws()
        self.assertEqual(len(new_laws), 1)

        law = new_laws[0]
        self.assertEqual(law["id"], "123")
        self.assertEqual(law["title"], "Test Law 1")
        self.assertEqual(law["link"], "https://lex.uz/docs/123")
        self.assertEqual(law["detail_url"], "https://lex.uz/docs/123")
        self.assertEqual(law["summary"], "Summary 1")
        self.assertEqual(law["domain"], "Banking")
        self.assertEqual(law["published_at"], "2024-05-01")

    @patch("scraper.lex_scraper.requests.get")
    def test_get_new_laws_missing_metadata(self, mock_get: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = """
        <html>
            <body>
                <div class="dd-table__main">
                    <tr class="dd-table__main-item">
                        <td><a class="lx_link" href="/docs/ABC-456">Test Law 2</a></td>
                        <td><span class="badge badge-pill badge-nine">Summary 2</span></td>
                    </tr>
                </div>
            </body>
        </html>
        """
        mock_get.return_value = mock_response

        new_laws: List[dict] = get_new_laws()
        self.assertEqual(len(new_laws), 1)

        law = new_laws[0]
        self.assertEqual(law["id"], "456")
        self.assertEqual(law["domain"], "General")
        self.assertIsNone(law["published_at"])

    @patch("scraper.lex_scraper.requests.get")
    def test_get_new_laws_heading_domain(self, mock_get: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = """
        <html>
            <body>
                <div class="dd-table__main">
                    <div class="dd-table__main-head">Финансы и бюджет</div>
                    <tr class="dd-table__main-item">
                        <td><a class="lx_link" href="/docs/789">Test Law 3</a></td>
                        <td><span class="badge badge-pill badge-nine">Summary 3</span></td>
                    </tr>
                </div>
            </body>
        </html>
        """
        mock_get.return_value = mock_response

        new_laws: List[dict] = get_new_laws()
        self.assertEqual(len(new_laws), 1)

        law = new_laws[0]
        self.assertEqual(law["domain"], "Finance")

    @patch("scraper.lex_scraper.requests.get")
    def test_get_new_laws_http_error(self, mock_get: MagicMock) -> None:
        mock_get.side_effect = requests.exceptions.RequestException("HTTP Error")
        with self.assertRaises(ScraperError):
            get_new_laws()


if __name__ == "__main__":
    unittest.main()
