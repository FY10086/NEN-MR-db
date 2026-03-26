import unittest
from pathlib import Path


class FrontendContractTests(unittest.TestCase):
    def test_index_contains_split_views_and_pagination(self):
        html = Path("visualization_app/static/index.html").read_text()
        required_tokens = [
            'id="landing-view"',
            'id="results-view"',
            'id="gene-view"',
            'id="dataset-select"',
            'id="method-options"',
            'id="results-pagination"',
            'id="page-prev"',
            'id="page-next"',
            'id="page-indicator"',
            'id="back-to-search"',
            'id="back-to-results"',
            'id="gene-feature-image"',
            'id="export-png"',
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)


if __name__ == "__main__":
    unittest.main()
