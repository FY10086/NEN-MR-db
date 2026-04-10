import unittest
from pathlib import Path


class FrontendContractTests(unittest.TestCase):
    def test_eqtl_workspace_contains_split_views_and_pagination(self):
        html = Path("visualization_app/static/eqtl.html").read_text()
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
            'id="mr-volcano-image"',
            'id="volcano-gene-input"',
            'id="volcano-apply"',
            'id="volcano-reset"',
            'id="forest-gene-input"',
            'id="forest-apply"',
            'id="forest-reset"',
            'id="mr-heatmap-image"',
            'id="heatmap-gene-input"',
            'id="heatmap-apply"',
            'id="heatmap-reset"',
            'id="volcano-download-pdf"',
            'id="forest-download-pdf"',
            'id="heatmap-download-pdf"',
            'id="gene-feature-image"',
            'id="export-png"',
            "MR Forest Plot",
            "MR Sensitivity Analysis",
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)

    def test_index_contains_navigation_portal(self):
        html = Path("visualization_app/static/index.html").read_text()
        required_tokens = [
            "NEN-MRdb",
            "About me",
            "Home",
            "eQTL & SC",
            "Bidirectional Trait Mendelian Randomization",
            'class="portal-nav"',
            'href="/static/eqtl.html"',
            'href="/static/about.html"',
            'href="/static/trait-mr.html"',
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)

    def test_about_page_contains_project_sections(self):
        html = Path("visualization_app/static/about.html").read_text()
        required_tokens = [
            'class="portal-nav"',
            "eQTL & SC",
            "Bidirectional MR",
            "Statistics",
            "Mendelian Randomization",
            "Neuroendocrine Neoplasms Single-Cell Atlas",
            "Contact Us",
            "Dr Lei Tang",
            "Dr Chao Yu",
            "Dr Xiaotian Zhang",
            "Dr Xuedong Wei",
            "News and Update",
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)


if __name__ == "__main__":
    unittest.main()
