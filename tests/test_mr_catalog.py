import csv
import tempfile
import unittest
from pathlib import Path

from visualization_app.backend.mr_catalog import (
    MRCatalog,
    build_dataset_display_name,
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


if __name__ == "__main__":
    unittest.main()
