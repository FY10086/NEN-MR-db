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
            'id="gene-status-image"',
            'id="gene-status-compare-image"',
            'id="gene-organ-filter"',
            'id="gene-status-filter"',
            'id="gene-celltype-filter"',
            'id="gene-literature-card"',
            'id="gene-literature-count"',
            'id="gene-literature-toggle"',
            'id="gene-literature-results"',
            'id="gene-feature-download-pdf"',
            'id="gene-status-compare-download-pdf"',
            "MR Volcano Plot",
            "MR Forest Plot",
            "MR Sensitivity Analysis",
            "Atlas Feature Selection Scope",
            "Literature Evidence",
            "Status Comparison",
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)

    def test_eqtl_frontend_marks_known_missing_sc_datasets_unavailable(self):
        js = Path("visualization_app/static/js/app.js").read_text()
        css = Path("visualization_app/static/css/style.css").read_text()
        for token in ["C3_COLORECTAL", "C3_RECTUM", "SC Data -", "sc-unavailable"]:
            with self.subTest(token=token):
                self.assertIn(token, js)
        self.assertIn(".dataset-card.sc-unavailable .dataset-sc-badge.sc-unavailable", css)
        self.assertNotIn(".dataset-sc-badge.sc-unavailable::before", css)
        self.assertNotIn(".dataset-card.sc-unavailable {", css)

    def test_index_contains_navigation_portal(self):
        html = Path("visualization_app/static/index.html").read_text()
        required_tokens = [
            "NEN-MRdb",
            "About me",
            "Download",
            "Home",
            "eQTL & SC",
            "Gene browse",
            "Bidirectional Trait Mendelian Randomization",
            'class="portal-nav"',
            'href="/static/eqtl.html"',
            'href="/static/about.html"',
            'href="/static/download.html"',
            'href="/static/trait-mr.html"',
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)
        self.assertNotIn("615868 Mendelian randomization analyses", html)
        self.assertNotIn("268880 two-sample Mendelian randomization analyses", html)

    def test_download_page_contains_navigation_and_draft_resources(self):
        html = Path("visualization_app/static/download.html").read_text()
        required_tokens = [
            'class="portal-nav"',
            'href="/static/eqtl.html"',
            'href="/static/trait-mr.html"',
            'href="/static/download.html"',
            'href="/static/about.html"',
            'aria-current="page">Download</a>',
            "NEN-MRdb release hub",
            "Current release summary",
            "Recommended downloads",
            "Final atlas organ composition",
            "Atlas composition metric",
            "Choose final atlas format",
            'data-download-modal-trigger="single-cell-final-qs"',
            'data-download-modal-trigger="single-cell-final-h5ad"',
            'data-download-modal hidden',
            "Final filtered single-cell atlas",
            "Organ composition is shown before download",
            "Download final QS",
            "Download final H5AD",
            "Pre-filtered single-cell objects and MR result tables remain in the full release catalog below.",
            "View all release files",
            'data-atlas-metric-button="cells"',
            'data-atlas-metric-button="samples"',
            'data-atlas-organ-list',
            "Processed neuroendocrine neoplasm single-cell atlas",
            'Curation status',
            'Quality-filtered and annotated',
            'Intermediate atlas before final quality filtering',
            '1.18GB',
            "Final filtered object",
            "Pre-filtered object",
            "NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.qs",
            "NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.h5ad",
            "NEN-MRdb_v1_single_cell_atlas_pre_filtered_282494_cells.qs",
            "NEN-MRdb_v1_single_cell_atlas_pre_filtered_282494_cells.h5ad",
            'href="/api/downloads/single-cell-final-qs"',
            'href="/api/downloads/single-cell-final-h5ad"',
            'href="/api/downloads/single-cell-prefiltered-qs"',
            'href="/api/downloads/single-cell-prefiltered-h5ad"',
            "eQTL MR result tables",
            "NEN-MRdb_v1_eqtl_mr_result_tables_csv.zip",
            "NEN-MRdb_v1_eqtl_mr_result_tables.xlsx",
            'href="/api/downloads/mr-eqtl-csv-bundle"',
            'href="/api/downloads/mr-eqtl-xlsx"',
            "10 source CSV files; 615,868 records",
            "Bidirectional trait MR tables",
            "NEN-MRdb_v1_bidirectional_trait_mr_result_tables_csv.zip",
            "NEN-MRdb_v1_bidirectional_trait_mr_result_tables.xlsx",
            'href="/api/downloads/mr-trait-csv-bundle"',
            'href="/api/downloads/mr-trait-xlsx"',
            "20 source CSV files; 268,880 records",
            "UKB Neale Lab summary statistics",
            "FinnGen public results download",
            "FinnGen R12 results browser",
            "Citation & version",
            "Checksums pending",
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)

    def test_about_page_contains_project_sections(self):
        html = Path("visualization_app/static/about.html").read_text()
        required_tokens = [
            'class="portal-nav"',
            "eQTL & SC",
            "Gene browse",
            "Bidirectional MR",
            "Download",
            "Statistics",
            "Mendelian Randomization",
            "6553 GWAS traits",
            "3 data sources: FinnGen R12, GWAS Catalog, UKB Neale",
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

    def test_browse_page_uses_main_gene_dataset_multi_select_and_forest(self):
        html = Path("visualization_app/static/browse.html").read_text()
        js = Path("visualization_app/static/js/browse.js").read_text()
        css = Path("visualization_app/static/css/style.css").read_text()
        required_html = [
            "Gene browse",
            'id="gene-input"',
            'id="dataset-select-all"',
            'id="dataset-reset"',
            'id="dataset-catalog-list"',
            'id="mr-forest-image"',
            'id="forest-download-pdf"',
            "Project Forest Plot",
            "Interpretation figures for the active MR result set",
            "Each row treats the selected gene expression feature as the exposure",
            "In the sensitivity heatmap, values below 0.05 are shown using a distinct highlight color",
        ]
        for token in required_html:
            with self.subTest(token=token):
                self.assertIn(token, html)
        self.assertNotIn("All eQTL datasets", html)
        self.assertNotIn('id="mr-volcano-image"', html)
        self.assertIn("selectedDatasetIds", js)
        self.assertIn('params.set("dataset_ids", datasetIds.join(","))', js)
        self.assertIn("repeat(5, minmax(0, 1fr))", css)

    def test_eqtl_workspace_contains_mr_table_notes(self):
        html = Path("visualization_app/static/eqtl.html").read_text()
        required_tokens = [
            'class="trait-table-notes"',
            "Each row treats a gene expression feature as the exposure",
            "Sensitivity analyses follow the number of instruments",
            "MR-PRESSO global test P values are reported only when nsnp &gt;= 4",
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)

    def test_trait_mr_source_chip_matches_eqtl_neutral_pill(self):
        js = Path("visualization_app/static/js/trait-mr.js").read_text()
        css = Path("visualization_app/static/css/style.css").read_text()
        self.assertIn("class=\"dataset-chip trait-source-chip\"", js)
        self.assertIn("Trait MR neutral source chip, matching eQTL second-row pill format", css)
        self.assertIn("body.trait-mr-page .trait-source-chip", css)
        self.assertIn("background: rgba(255, 255, 255, 0.84) !important", css)
        self.assertIn("border-color: rgba(52, 75, 67, 0.12) !important", css)
        self.assertIn("padding-inline: 10px !important", css)

    def test_trait_mr_page_contains_search_and_results_workspace(self):
        html = Path("visualization_app/static/trait-mr.html").read_text()
        required_tokens = [
            'id="nav-landing"',
            'id="nav-results"',
            'id="dataset-select"',
            'id="iv-strength-select"',
            'id="method-options"',
            'id="run-query"',
            'id="dataset-catalog-list"',
            'id="results-table-body"',
            'id="results-pagination"',
            'class="workspace-hero workspace-hero-tight trait-results-hero"',
            'class="summary-ribbon trait-summary-ribbon"',
            'class="section-card table-card trait-results-table-card"',
            'class="trait-table-notes"',
            'Current filtered bidirectional records',
            'Direction depends on available genetic instruments',
            'Sensitivity analyses follow the number of instruments',
            'id="back-to-search"',
            'id="mr-volcano-image"',
            'id="mr-forest-image"',
            'id="mr-heatmap-image"',
            'id="volcano-gene-input"',
            'id="forest-gene-input"',
            'id="heatmap-gene-input"',
            'id="volcano-apply"',
            'id="forest-apply"',
            'id="heatmap-apply"',
            'id="image-lightbox"',
            'id="lightbox-image"',
            "Bidirectional Trait Mendelian Randomization",
            "MR Volcano Plot",
            "MR Forest Plot",
            "MR Sensitivity Analysis",
            "Highlighted Features",
            "Selected Features",
            "NEN Cancer Type",
        ]
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, html)


if __name__ == "__main__":
    unittest.main()
