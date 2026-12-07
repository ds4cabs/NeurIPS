import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "papers.js"
INDEX_PATH = ROOT / "index.html"


def load_papers():
    text = DATA_PATH.read_text(encoding="utf-8")
    match = re.fullmatch(r"window\.NEURIPS_PAPERS\s*=\s*(.*);\s*", text, re.DOTALL)
    if not match:
        raise AssertionError("data/papers.js must assign one JSON array to window.NEURIPS_PAPERS")
    return json.loads(match.group(1))


class PaperDataTests(unittest.TestCase):
    def test_dataset_has_711_unique_complete_records(self):
        papers = load_papers()
        self.assertEqual(len(papers), 711)
        self.assertEqual(len({paper["id"] for paper in papers}), 711)
        for paper in papers:
            for field in ("id", "title", "display_title", "url", "area", "institutions", "selection_basis"):
                self.assertIn(field, paper)
            self.assertTrue(paper["title"].strip())
            self.assertNotIn("$", paper["display_title"])
            self.assertNotIn(r"\mathrm", paper["display_title"])
            self.assertTrue(paper["url"].startswith("https://neurips.cc/virtual/2026/"))
            self.assertIsInstance(paper["institutions"], list)
            self.assertIn(paper["selection_basis"], {"AI for Science & Neuro area", "Biomedical title filter"})

    def test_page_exposes_search_and_filter_controls(self):
        html = INDEX_PATH.read_text(encoding="utf-8")
        for selector in (
            'id="searchInput"',
            'id="areaFilter"',
            'id="institutionFilter"',
            'id="selectionFilter"',
            'id="sortSelect"',
            'id="results"',
            'id="emptyState"',
            'id="resultCount"',
        ):
            self.assertIn(selector, html)
        self.assertIn('src="data/papers.js"', html)
        self.assertIn('aria-live="polite"', html)


if __name__ == "__main__":
    unittest.main()
