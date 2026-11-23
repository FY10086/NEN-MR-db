import csv
import importlib
import io
import os
import tempfile
import unittest
from pathlib import Path

import h5py
import numpy as np
from openpyxl import load_workbook
from PIL import Image
from fastapi.testclient import TestClient


def build_fixture_h5ad(path: Path) -> None:
    with h5py.File(path, "w") as handle:
        x = handle.create_group("X")
        x.attrs["encoding-type"] = "csc_matrix"
        x.attrs["shape"] = np.array([5, 3], dtype=np.int64)
        x.create_dataset("data", data=np.array([1.0, 5.0, 2.0], dtype=np.float32))
        x.create_dataset("indices", data=np.array([0, 2, 1], dtype=np.int64))
        x.create_dataset("indptr", data=np.array([0, 2, 3, 3], dtype=np.int64))

        obs = handle.create_group("obs")
        obs.create_dataset("_index", data=np.array([b"c1", b"c2", b"c3", b"c4", b"c5"]))
        for key, categories, codes in [
            ("organ", [b"lung", b"stomach"], [0, 0, 1, 1, 1]),
            ("status", [b"Tumor", b"Normal"], [0, 1, 0, 1, 0]),
            ("cell_type", [b"NE", b"CD8 T cell", b"Natural killer cell", b"Fibroblast"], [0, 1, 2, 3, 2]),
        ]:
            grp = obs.create_group(key)
            grp.create_dataset("categories", data=np.array(categories))
            grp.create_dataset("codes", data=np.array(codes, dtype=np.int8))

        var = handle.create_group("var")
        var.create_dataset("_index", data=np.array([b"GENE1", b"GENE2", b"GENE3"]))
        var.create_dataset("gene_symbols", data=np.array([b"GENE1", b"GENE2", b"GENE3"]))

        obsm = handle.create_group("obsm")
        obsm.create_dataset(
            "X_umap",
            data=np.array([[0.0, 0.1], [1.0, 0.2], [2.0, 0.3], [3.0, 0.4], [4.0, 0.5]], dtype=np.float32),
        )


def build_legacy_fixture_h5ad(path: Path) -> None:
    with h5py.File(path, "w") as handle:
        x = handle.create_group("X")
        x.attrs["encoding-type"] = "csc_matrix"
        x.attrs["shape"] = np.array([4, 3], dtype=np.int64)
        x.create_dataset("data", data=np.array([1.0, 5.0, 2.0], dtype=np.float32))
        x.create_dataset("indices", data=np.array([0, 2, 1], dtype=np.int64))
        x.create_dataset("indptr", data=np.array([0, 2, 3, 3], dtype=np.int64))

        obs = handle.create_group("obs")
        obs.create_dataset("_index", data=np.array([b"c1", b"c2", b"c3", b"c4"]))
        for key, categories, codes in [
            ("organ", [b"lung", b"stomach"], [0, 0, 1, 1]),
            ("condition_group", [b"NET", b"Normal"], [0, 1, 0, 1]),
            ("celltype_manual", [b"NE", b"Fibroblast"], [0, 1, 0, 1]),
        ]:
            grp = obs.create_group(key)
            grp.create_dataset("categories", data=np.array(categories))
            grp.create_dataset("codes", data=np.array(codes, dtype=np.int8))

        var = handle.create_group("var")
        var.create_dataset("_index", data=np.array([b"GENE1", b"GENE2", b"GENE3"]))
        var.create_dataset("gene_symbols", data=np.array([b"GENE1", b"GENE2", b"GENE3"]))

        obsm = handle.create_group("obsm")
        obsm.create_dataset("X_umap", data=np.array([[0.0, 0.1], [1.0, 0.2], [2.0, 0.3], [3.0, 0.4]], dtype=np.float32))


class APISmokeTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tmpdir.name)
        self.results_root = self.root / "results"
        self.results_root.mkdir()
        self.dataset_path = self.results_root / "eQTL_GCST90477252_Mix_cancer.csv"
        with self.dataset_path.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                [
                    "gene",
                    "method",
                    "pval",
                    "fdr",
                    "beta",
                    "se",
                    "or",
                    "or_lci95",
                    "or_uci95",
                    "heterogeneity_pval",
                    "pleiotropy_pval",
                    "mrpresso_pval",
                    "nsnp",
                    "outcome",
                ]
            )
            writer.writerow(["GENE2", "Wald ratio", 0.001, 0.01, 0.31, 0.08, 1.36, 1.16, 1.61, "", "", "", 1, "Pan-cancer"])

        source_methods = self.results_root / "eQTL_GCST004746_Lung_cancer.csv"
        source_methods.write_text(self.dataset_path.read_text())

        self.trait_results_root = self.root / "trait-results"
        self.trait_results_root.mkdir()
        trait_columns = [
            "exposure",
            "outcome",
            "sample_exposure",
            "sample_outcome",
            "direction",
            "method",
            "nsnp",
            "beta",
            "se",
            "pval",
            "fdr",
            "or",
            "or_lci95",
            "or_uci95",
            "heterogeneity_pval",
            "pleiotropy_pval",
            "mrpresso_pval",
        ]
        for filename, pval, fdr in [
            ("GCST004746_Lung_cancer_-6.csv", 0.002, 0.01),
            ("GCST004746_Lung_cancer_-8.csv", 0.007, 0.03),
        ]:
            with (self.trait_results_root / filename).open("w", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(trait_columns)
                writer.writerow(
                    [
                        "Lung_cancer",
                        "AB1_ACTINOMYCOSIS",
                        24108,
                        439172,
                        "Lung_cancer -> AB1_ACTINOMYCOSIS",
                        "Inverse variance weighted",
                        24,
                        0.31,
                        0.08,
                        pval,
                        fdr,
                        1.36,
                        1.16,
                        1.61,
                        0.33,
                        0.41,
                        0.55,
                    ]
                )

        self.h5ad_path = self.root / "atlas.h5ad"
        build_fixture_h5ad(self.h5ad_path)

        os.environ["SCMR_RESULTS_ROOT"] = str(self.results_root)
        os.environ["SCMR_TRAIT_RESULTS_ROOT"] = str(self.trait_results_root)
        os.environ["SCMR_H5AD_PATH"] = str(self.h5ad_path)

        module = importlib.import_module("visualization_app.backend.api")
        self.api = importlib.reload(module)
        self.client_cm = TestClient(self.api.app)
        self.client = self.client_cm.__enter__()

    def tearDown(self):
        self.client_cm.__exit__(None, None, None)
        self.tmpdir.cleanup()
        os.environ.pop("SCMR_RESULTS_ROOT", None)
        os.environ.pop("SCMR_TRAIT_RESULTS_ROOT", None)
        os.environ.pop("SCMR_H5AD_PATH", None)

    def test_download_resource_uses_whitelist_and_attachment_filename(self):
        download_file = self.root / "download-fixture.qs"
        download_file.write_bytes(b"fixture-download")
        self.api.DOWNLOAD_RESOURCES["single-cell-final-qs"] = download_file
        self.api.DOWNLOAD_FILENAMES["single-cell-final-qs"] = "fixture-atlas.qs"

        response = self.client.get("/api/downloads/single-cell-final-qs")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"fixture-download")
        self.assertIn("fixture-atlas.qs", response.headers["content-disposition"])

        missing = self.client.get("/api/downloads/not-in-whitelist")
        self.assertEqual(missing.status_code, 404)

    def test_mr_query_and_methods(self):
        methods = self.client.get("/api/mr/methods")
        self.assertEqual(methods.status_code, 200)
        self.assertIn("Wald ratio", methods.json()["methods"])

        response = self.client.post(
            "/api/mr/query",
            json={
                "dataset_id": "eQTL_GCST90477252_Mix_cancer.csv",
                "significance_mode": "fdr",
                "significance_threshold": 0.05,
                "methods": ["ALL"],
            },
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["row_count"], 1)
        self.assertEqual(payload["default_organ"], "ALL")
        self.assertIsNone(payload["rows"][0]["heterogeneity_pval"])
        self.assertIsNone(payload["rows"][0]["pleiotropy_pval"])
        self.assertIsNone(payload["rows"][0]["mrpresso_pval"])

    def test_gene_context_and_plots(self):
        context = self.client.get("/api/gene/GENE2/context", params={"dataset_id": "eQTL_GCST90477252_Mix_cancer.csv"})
        self.assertEqual(context.status_code, 200)
        payload = context.json()
        self.assertEqual(payload["default_organ"], "ALL")
        self.assertTrue(payload["gene_available"])
        self.assertEqual(payload["celltype_source_column"], "cell_type")
        self.assertEqual(payload["status_source_column"], "status")
        self.assertEqual(payload["status_options"], ["Normal", "Tumor"])
        self.assertIn("CD8 T cell", payload["celltype_options"])
        self.assertNotIn("Natural killer cell", payload["celltype_options"])

        missing_context = self.client.get("/api/gene/NOT_A_GENE/context", params={"dataset_id": "eQTL_GCST90477252_Mix_cancer.csv"})
        self.assertEqual(missing_context.status_code, 200)
        missing_payload = missing_context.json()
        self.assertFalse(missing_payload["gene_available"])
        self.assertEqual(missing_payload["organ_options"], [])

        image_response = self.client.get("/api/gene/GENE2/plots/feature.png")
        self.assertEqual(image_response.status_code, 200)
        image = Image.open(io.BytesIO(image_response.content))
        self.assertEqual(image.format, "PNG")

        density_response = self.client.get("/api/gene/GENE2/plots/density.png")
        self.assertEqual(density_response.status_code, 200)
        density_image = Image.open(io.BytesIO(density_response.content))
        self.assertEqual(density_image.format, "PNG")

        status_response = self.client.get("/api/gene/GENE2/plots/status.png", params=[("organ", "lung"), ("organ", "stomach")])
        self.assertEqual(status_response.status_code, 200)
        status_image = Image.open(io.BytesIO(status_response.content))
        self.assertEqual(status_image.format, "PNG")

        celltype_response = self.client.get("/api/gene/GENE2/plots/celltype.png", params=[("celltype", "NE"), ("celltype", "Fibroblast")])
        self.assertEqual(celltype_response.status_code, 200)
        celltype_image = Image.open(io.BytesIO(celltype_response.content))
        self.assertEqual(celltype_image.format, "PNG")

        cd8_celltype_response = self.client.get("/api/gene/GENE2/plots/celltype.png", params=[("celltype", "CD8 T cell")])
        self.assertEqual(cd8_celltype_response.status_code, 200)
        cd8_celltype_image = Image.open(io.BytesIO(cd8_celltype_response.content))
        self.assertEqual(cd8_celltype_image.format, "PNG")

        status_compare_pdf = self.client.get("/api/gene/GENE2/plots/status_compare.pdf", params=[("celltype", "NE"), ("celltype", "Fibroblast")])
        self.assertEqual(status_compare_pdf.status_code, 200)
        self.assertEqual(status_compare_pdf.headers["content-type"], "application/pdf")

        status_compare_png = self.client.get(
            "/api/gene/GENE2/plots/status_compare.png",
            params=[("organ", "lung"), ("organ", "stomach"), ("status", "Tumor"), ("celltype", "NE")],
        )
        self.assertEqual(status_compare_png.status_code, 200)
        compare_image = Image.open(io.BytesIO(status_compare_png.content))
        self.assertEqual(compare_image.format, "PNG")

        export_png = self.client.get("/api/gene/GENE2/export.png")
        self.assertEqual(export_png.status_code, 200)
        export_image = Image.open(io.BytesIO(export_png.content))
        self.assertEqual(export_image.format, "PNG")

        export_pdf = self.client.get("/api/gene/GENE2/export.pdf")
        self.assertEqual(export_pdf.status_code, 200)
        self.assertEqual(export_pdf.headers["content-type"], "application/pdf")

    def test_gene_literature_uses_europe_pmc_payload(self):
        self.api._gene_literature_cache.clear()
        self.api._fetch_europe_pmc_literature = lambda query, gene: {
            "count": 2,
            "source": "Europe PMC",
            "articles": [
                {
                    "pmid": "123",
                    "pmcid": "PMC123",
                    "doi": "10.1000/example",
                    "title": "Neuroendocrine GENE2 study",
                    "journal": "Example Journal",
                    "year": "2025",
                    "authors": ["A Author", "B Author"],
                    "url": "https://europepmc.org/article/MED/123",
                    "source": "Europe PMC",
                }
            ],
        }

        response = self.client.get("/api/gene/GENE2/literature")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["gene"], "GENE2")
        self.assertEqual(payload["query"], "Neuroendocrine AND GENE2")
        self.assertEqual(payload["count"], 2)
        self.assertEqual(payload["source"], "Europe PMC")
        self.assertEqual(payload["articles"][0]["pmid"], "123")
        self.assertEqual(payload["articles"][0]["pmcid"], "PMC123")
        self.assertEqual(payload["articles"][0]["doi"], "10.1000/example")
        self.assertEqual(payload["articles"][0]["journal"], "Example Journal")
        self.assertEqual(payload["articles"][0]["year"], "2025")
        self.assertIn("europepmc.org/article/MED/123", payload["articles"][0]["url"])
        self.assertFalse(payload["error"])

    def test_gene_literature_falls_back_to_crossref(self):
        self.api._gene_literature_cache.clear()
        self.api._fetch_europe_pmc_literature = lambda query, gene: (_ for _ in ()).throw(RuntimeError("network unavailable"))
        self.api._fetch_crossref_literature = lambda query, gene: {
            "count": 1,
            "source": "Crossref",
            "articles": [
                {
                    "pmid": "",
                    "pmcid": "",
                    "doi": "10.1000/crossref",
                    "title": "GENE2 crossref article",
                    "journal": "Fallback Journal",
                    "year": "2024",
                    "authors": [],
                    "url": "https://doi.org/10.1000/crossref",
                    "source": "Crossref",
                }
            ],
        }

        response = self.client.get("/api/gene/GENE2/literature")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["source"], "Crossref")
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["articles"][0]["doi"], "10.1000/crossref")

    def test_gene_literature_degrades_when_literature_sources_fail(self):
        self.api._gene_literature_cache.clear()
        self.api._fetch_europe_pmc_literature = lambda query, gene: (_ for _ in ()).throw(RuntimeError("network unavailable"))
        self.api._fetch_crossref_literature = lambda query, gene: (_ for _ in ()).throw(RuntimeError("network unavailable"))

        response = self.client.get("/api/gene/GENE2/literature")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIsNone(payload["count"])
        self.assertEqual(payload["articles"], [])
        self.assertEqual(payload["source"], "Manual search")
        self.assertIn("could not be completed", payload["error"])
        self.assertIn("Neuroendocrine+AND+GENE2", payload["pubmed_url"])

    def test_gene_literature_filter_requires_gene_and_nen_in_title_or_abstract(self):
        items = [
            {
                "title": "PACS-1 controls regulated secretion",
                "abstractText": "This neuroendocrine cell study tracks ACTH trafficking.",
            },
            {
                "title": "PACS-1 controls regulated secretion",
                "abstractText": "This endocrine study tracks ACTH trafficking.",
                "journalTitle": "Neuroendocrine Reports",
            },
            {
                "title": "Neuroendocrine tumor marker review",
                "abstractText": "This article does not mention the selected gene.",
                "doi": "10.1000/PACS1",
            },
        ]

        filtered = self.api._filter_literature_items_for_gene_and_nen(items, "PACS1")

        self.assertEqual(filtered, items[:1])

    def test_gene_context_supports_legacy_status_column(self):
        legacy_h5ad_path = self.root / "atlas_legacy.h5ad"
        build_legacy_fixture_h5ad(legacy_h5ad_path)
        os.environ["SCMR_H5AD_PATH"] = str(legacy_h5ad_path)

        module = importlib.reload(self.api)
        with TestClient(module.app) as client:
            context = client.get("/api/gene/GENE2/context", params={"dataset_id": "eQTL_GCST90477252_Mix_cancer.csv"})
            self.assertEqual(context.status_code, 200)
            payload = context.json()
            self.assertEqual(payload["celltype_source_column"], "celltype_manual")
            self.assertEqual(payload["status_source_column"], "condition_group")
            self.assertEqual(payload["status_options"], ["NET", "Normal"])

    def test_excel_export(self):
        response = self.client.get(
            "/api/mr/export.xlsx",
            params={
                "dataset_id": "eQTL_GCST90477252_Mix_cancer.csv",
                "significance_mode": "fdr",
                "significance_threshold": 0.05,
                "methods": "ALL",
            },
        )
        self.assertEqual(response.status_code, 200)
        workbook = load_workbook(io.BytesIO(response.content))
        self.assertEqual(workbook.active["A2"].value, "GENE2")

    def test_robustness_plot_tolerates_missing_metrics(self):
        response = self.client.get(
            "/api/mr/plots/heatmap.png",
            params={
                "dataset_id": "eQTL_GCST90477252_Mix_cancer.csv",
                "significance_mode": "fdr",
                "significance_threshold": 0.05,
                "methods": "ALL",
            },
        )
        self.assertEqual(response.status_code, 200)
        image = Image.open(io.BytesIO(response.content))
        self.assertEqual(image.format, "PNG")

    def test_volcano_plot_and_pdf_export(self):
        png_response = self.client.get(
            "/api/mr/plots/volcano.png",
            params={
                "dataset_id": "eQTL_GCST90477252_Mix_cancer.csv",
                "significance_mode": "fdr",
                "significance_threshold": 0.05,
                "methods": "ALL",
                "highlight_genes": "GENE2",
            },
        )
        self.assertEqual(png_response.status_code, 200)
        png_image = Image.open(io.BytesIO(png_response.content))
        self.assertEqual(png_image.format, "PNG")

        pdf_response = self.client.get(
            "/api/mr/plots/volcano.pdf",
            params={
                "dataset_id": "eQTL_GCST90477252_Mix_cancer.csv",
                "significance_mode": "fdr",
                "significance_threshold": 0.05,
                "methods": "ALL",
                "highlight_genes": "GENE2",
            },
        )
        self.assertEqual(pdf_response.status_code, 200)
        self.assertEqual(pdf_response.headers["content-type"], "application/pdf")

    def test_forest_plot_accepts_gene_subset(self):
        response = self.client.get(
            "/api/mr/plots/forest.png",
            params={
                "dataset_id": "eQTL_GCST90477252_Mix_cancer.csv",
                "significance_mode": "fdr",
                "significance_threshold": 0.05,
                "methods": "ALL",
                "genes": "GENE2",
            },
        )
        self.assertEqual(response.status_code, 200)
        image = Image.open(io.BytesIO(response.content))
        self.assertEqual(image.format, "PNG")

    def test_none_mode_hrefs_do_not_include_empty_threshold(self):
        response = self.client.post(
            "/api/mr/query",
            json={
                "dataset_id": "eQTL_GCST90477252_Mix_cancer.csv",
                "significance_mode": "none",
                "significance_threshold": None,
                "methods": ["ALL"],
            },
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertNotIn("significance_threshold=", payload["forest_plot_href"])
        self.assertNotIn("significance_threshold=", payload["robustness_plot_href"])
        self.assertNotIn("significance_threshold=", payload["excel_href"])
        self.assertNotIn("significance_threshold=", payload["volcano_plot_href"])
        self.assertNotIn("significance_threshold=", payload["heatmap_plot_href"])

        forest_response = self.client.get(payload["forest_plot_href"])
        self.assertEqual(forest_response.status_code, 200)
        image = Image.open(io.BytesIO(forest_response.content))
        self.assertEqual(image.format, "PNG")

    def test_trait_mr_query_and_exports(self):
        datasets = self.client.get("/api/trait-mr/datasets")
        self.assertEqual(datasets.status_code, 200)
        dataset_payload = datasets.json()["datasets"]
        self.assertEqual(dataset_payload[0]["dataset_id"], "GCST004746_Lung_cancer")
        self.assertEqual(dataset_payload[0]["iv_strength_options"], ["-8", "-6"])

        methods = self.client.get("/api/trait-mr/methods")
        self.assertEqual(methods.status_code, 200)
        self.assertIn("Inverse variance weighted", methods.json()["methods"])

        response = self.client.post(
            "/api/trait-mr/query",
            json={
                "dataset_id": "GCST004746_Lung_cancer",
                "iv_strength": "-6",
                "significance_mode": "fdr",
                "significance_threshold": 0.05,
                "methods": ["ALL"],
            },
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["row_count"], 1)
        self.assertEqual(payload["dataset_id"], "GCST004746_Lung_cancer_-6.csv")
        self.assertEqual(payload["dataset_family"], "GCST004746_Lung_cancer")
        self.assertEqual(payload["iv_strength"], "-6")
        self.assertEqual(payload["rows"][0]["direction"], "Lung_cancer -> AB1_ACTINOMYCOSIS")
        self.assertIn("iv_strength=-6", payload["forest_plot_href"])

        export_response = self.client.get(
            "/api/trait-mr/export.xlsx",
            params={
                "dataset_id": "GCST004746_Lung_cancer",
                "iv_strength": "-6",
                "significance_mode": "fdr",
                "significance_threshold": 0.05,
                "methods": "ALL",
            },
        )
        self.assertEqual(export_response.status_code, 200)
        workbook = load_workbook(io.BytesIO(export_response.content))
        self.assertEqual(workbook.active["E2"].value, "Lung_cancer -> AB1_ACTINOMYCOSIS")

    def test_trait_mr_plots_render(self):
        for endpoint in [
            "/api/trait-mr/plots/forest.png",
            "/api/trait-mr/plots/volcano.png",
            "/api/trait-mr/plots/heatmap.png",
        ]:
            with self.subTest(endpoint=endpoint):
                response = self.client.get(
                    endpoint,
                    params={
                        "dataset_id": "GCST004746_Lung_cancer",
                        "iv_strength": "-6",
                        "significance_mode": "fdr",
                        "significance_threshold": 0.05,
                        "methods": "ALL",
                    },
                )
                self.assertEqual(response.status_code, 200)
                image = Image.open(io.BytesIO(response.content))
                self.assertEqual(image.format, "PNG")


if __name__ == "__main__":
    unittest.main()
