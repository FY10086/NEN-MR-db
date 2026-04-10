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

        self.h5ad_path = self.root / "atlas.h5ad"
        build_fixture_h5ad(self.h5ad_path)

        os.environ["SCMR_RESULTS_ROOT"] = str(self.results_root)
        os.environ["SCMR_H5AD_PATH"] = str(self.h5ad_path)

        module = importlib.import_module("visualization_app.backend.api")
        self.api = importlib.reload(module)
        self.client = TestClient(self.api.app)

    def tearDown(self):
        self.tmpdir.cleanup()
        os.environ.pop("SCMR_RESULTS_ROOT", None)
        os.environ.pop("SCMR_H5AD_PATH", None)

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
        self.assertEqual(payload["celltype_source_column"], "celltype_manual")

        image_response = self.client.get("/api/gene/GENE2/plots/feature.png")
        self.assertEqual(image_response.status_code, 200)
        image = Image.open(io.BytesIO(image_response.content))
        self.assertEqual(image.format, "PNG")

        export_png = self.client.get("/api/gene/GENE2/export.png")
        self.assertEqual(export_png.status_code, 200)
        export_image = Image.open(io.BytesIO(export_png.content))
        self.assertEqual(export_image.format, "PNG")

        export_pdf = self.client.get("/api/gene/GENE2/export.pdf")
        self.assertEqual(export_pdf.status_code, 200)
        self.assertEqual(export_pdf.headers["content-type"], "application/pdf")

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


if __name__ == "__main__":
    unittest.main()
