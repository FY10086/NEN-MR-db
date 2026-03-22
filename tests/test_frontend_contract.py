import unittest
from pathlib import Path


class FrontendContractTests(unittest.TestCase):
    def test_index_contains_mvp_sections(self):
        html = Path("cellxgene/static/index.html").read_text()
        required_tokens = [
            'id="dataset-select"',
            'id="method-options"',
            'id="significance-mode"',
            'id="results-section"',
            'id="mr-forest-image"',
            'id="gene-detail-section"',
            'id="gene-feature-image"',
            'id="gene-density-image"',
            'id="export-png"',
            'id="export-pdf"',
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)


if __name__ == "__main__":
    unittest.main()
