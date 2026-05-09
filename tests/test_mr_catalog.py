import csv
import tempfile
import unittest
from pathlib import Path

from visualization_app.backend.mr_catalog import (
    MRCatalog,
    TraitMRCatalog,
    build_dataset_display_name,
    canonical_cancer_label,
    discover_methods,
)


class MRDisplayNameTests(unittest.TestCase):
    def test_c3_files_map_to_finngen_label(self):
        label = build_dataset_display_name("eQTL_C3_LUNG_NEUROENDO_EXALLC.csv")
        self.assertEqual(label, "finngen-cancertype")

    def test_mix_cancer_maps_to_pan_cancer_label(self):
        label = build_dataset_display_name("eQTL_GCST90477252_Mix_cancer.csv")
        self.assertEqual(label, "GWAScatalog-Pan-cancer")


class MRMethodAndFilterTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tmpdir.name)
        self.dataset_path = self.root / "eQTL_GCST004746_Lung_cancer.csv"
        rows = [
            ["RET", "Inverse variance weighted", 0.001, 0.02, 0.31],
            ["RET", "Weighted median", 0.050, 0.01, 0.25],
            ["ALK", "Wald ratio", 0.400, 0.03, 0.10],
            ["MET", "MR Egger", 0.020, 0.20, 0.05],
        ]
        with self.dataset_path.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["gene", "method", "pval", "fdr", "beta"])
            writer.writerows(rows)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_discover_methods_keeps_wald_ratio(self):
        methods = discover_methods(self.dataset_path)
        self.assertIn("Wald ratio", methods)
        self.assertEqual(methods[0], "Inverse variance weighted")

    def test_query_applies_significance_before_method_filter(self):
        catalog = MRCatalog(self.root)
        result = catalog.query_dataset(
            "eQTL_GCST004746_Lung_cancer.csv",
            significance_mode="fdr",
            significance_threshold=0.03,
            methods=["Weighted median"],
        )
        self.assertEqual(result["row_count"], 1)
        self.assertEqual(result["rows"][0]["gene"], "RET")
        self.assertEqual(result["rows"][0]["method"], "Weighted median")


class TraitMRNormalizationTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tmpdir.name)
        self.dataset_path = self.root / "GCST004746_Lung_cancer_-6.csv"
        rows = [
            [
                "Lung_cancer",
                "C3_SCLC_EXALLC",
                "Lung_cancer -> C3_SCLC_EXALLC",
                "Inverse variance weighted",
                0.003,
                0.02,
                0.31,
                0.20,
                0.12,
                0.48,
            ],
            [
                "AB1_ACTINOMYCOSIS",
                "Lung_cancer",
                "AB1_ACTINOMYCOSIS -> Lung_cancer",
                "Weighted median",
                0.020,
                0.03,
                0.52,
                0.24,
                0.16,
                0.61,
            ],
        ]
        with self.dataset_path.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                [
                    "exposure",
                    "outcome",
                    "direction",
                    "method",
                    "pval",
                    "fdr",
                    "or",
                    "or_lci95",
                    "or_uci95",
                    "beta",
                ]
            )
            writer.writerows(rows)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_canonical_cancer_label_normalizes_dataset_and_trait_tokens(self):
        self.assertEqual(canonical_cancer_label("Lung_cancer_African_American"), "LUNG_CANCER")
        self.assertEqual(canonical_cancer_label("C3_COLORECTAL_NEUROENDO_EXALLC"), "COLORECTAL_CANCER")

    def test_trait_query_adds_feature_and_nen_labels(self):
        catalog = TraitMRCatalog(self.root)
        result = catalog.query_dataset(
            "GCST004746_Lung_cancer",
            significance_mode="none",
            significance_threshold=None,
            methods=["ALL"],
            iv_strength="-6",
        )
        self.assertEqual(result["row_count"], 2)
        first, second = result["rows"]
        self.assertEqual(first["feature"], "SCLC_EXALLC")
        self.assertEqual(first["direction"], "LUNG_CANCER -> SCLC_EXALLC")
        self.assertEqual(first["nen_cancer_type"], "LUNG_CANCER")
        self.assertEqual(first["nen_role"], "exposure")
        self.assertEqual(second["feature"], "ACTINOMYCOSIS")
        self.assertEqual(second["direction"], "ACTINOMYCOSIS -> LUNG_CANCER")
        self.assertEqual(second["nen_role"], "outcome")


if __name__ == "__main__":
    unittest.main()
