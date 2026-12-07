import re
import unittest
from pathlib import Path


STATIC_ROOT = Path("visualization_app/static")
PAGE_FILES = (
    "index.html",
    "eqtl.html",
    "browse.html",
    "trait-mr.html",
    "download.html",
    "help.html",
    "about.html",
)
CANONICAL_ROUTES = ("/", "/eqtl", "/browse", "/trait-mr", "/download", "/help", "/about")
LEGACY_PAGE_PATTERN = re.compile(
    r'href="/static/(?:index|eqtl|browse|trait-mr|download|help|about)\.html"'
)


class CleanPageUrlTests(unittest.TestCase):
    def test_page_navigation_uses_only_canonical_routes(self):
        for filename in PAGE_FILES:
            html = (STATIC_ROOT / filename).read_text()
            with self.subTest(filename=filename):
                self.assertIsNone(LEGACY_PAGE_PATTERN.search(html))
                for route in CANONICAL_ROUTES:
                    self.assertIn(f'href="{route}"', html)

    def test_backend_exposes_every_canonical_page(self):
        source = Path("visualization_app/backend/api.py").read_text()
        for route in CANONICAL_ROUTES:
            with self.subTest(route=route):
                self.assertIn(f'@app.get("{route}")', source)

    def test_backend_redirects_legacy_html_pages(self):
        source = Path("visualization_app/backend/api.py").read_text()
        self.assertIn("LEGACY_PAGE_REDIRECTS", source)
        self.assertIn('"/static/index.html": "/"', source)
        self.assertIn('"/static/download.html": "/download"', source)
        self.assertIn("RedirectResponse", source)

    def test_generated_report_sources_use_canonical_pages(self):
        source = Path("visualization_app/backend/api.py").read_text()
        self.assertNotIn('source_url="/static/', source)
        for route in ("/eqtl", "/browse", "/trait-mr"):
            with self.subTest(route=route):
                self.assertIn(f'source_url="{route}"', source)


if __name__ == "__main__":
    unittest.main()
