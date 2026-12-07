import csv
import tempfile
import unittest
from pathlib import Path

from visualization_app.backend.mr_catalog import (
    MRCatalog,
    TraitMRCatalog,
    build_dataset_display_name,
    build_trait_dataset_display_name,
    canonical_cancer_label,
    default_organ_for_dataset,
    discover_methods,
    split_trait_dataset_filename,
)


class MRDisplayNameTests(unittest.TestCase):
    def test_c3_files_map_to_finngen_label(self):
        label = build_dataset_display_name("eQTL_C3_LUNG_NEUROENDO_EXALLC.csv")
        self.assertEqual(label, "FinnGen Lung NENs")
        self.assertEqual(build_dataset_display_name("eQTL_C3_COLORECTAL_NEUROENDO_EXALLC.csv"), "FinnGen Colorectal NENs")
        self.assertEqual(build_dataset_display_name("eQTL_C3_RECTUM_NEUROENDOCRINE_EXALLC.csv"), "FinnGen Rectal NENs")
        self.assertEqual(build_dataset_display_name("eQTL_GCST004746_Lung_cancer.csv"), "GWAS Small-cell lung cancer")
        self.assertEqual(
            build_dataset_display_name("eQTL_GCST90624810_Lung_cancer_African_American.csv"),
            "GWAS Small-cell lung cancer (African American)",
        )

    def test_mix_cancer_maps_to_pan_cancer_label(self):
        label = build_dataset_display_name("eQTL_GCST90477252_Mix_cancer.csv")
        self.assertEqual(label, "GWAS Pan-NENs")

    def test_colorectal_and_rectum_have_no_single_cell_default_organ(self):
        self.assertIsNone(default_organ_for_dataset("eQTL_C3_COLORECTAL_NEUROENDO_EXALLC.csv"))
        self.assertIsNone(default_organ_for_dataset("eQTL_C3_RECTUM_NEUROENDOCRINE_EXALLC.csv"))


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

    def test_gene_browse_ranks_across_datasets_by_fdr_then_pval(self):
        pancreas = self.root / "eQTL_C3_PANCREAS_NEUROENDOCRINE_EXALLC.csv"
        colorectal = self.root / "eQTL_C3_COLORECTAL_NEUROENDO_EXALLC.csv"
        header = ["gene", "method", "pval", "fdr", "beta", "outcome"]
        with colorectal.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerow(["ORAI2", "Inverse variance weighted", 0.2, 0.99, -0.1, "C3_COLORECTAL_NEUROENDO_EXALLC"])
        with pancreas.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerow(["ORAI2", "Inverse variance weighted", 1.3e-6, 0.009, 0.4, "C3_PANCREAS_NEUROENDOCRINE_EXALLC"])

        result = MRCatalog(self.root).query_gene_across_datasets("ORAI2", None, "none", None, ["ALL"])

        self.assertEqual(result["rows"][0]["nen_cancer_type"], "Pancreatic NENs")
        self.assertEqual(result["rows"][1]["nen_cancer_type"], "Colorectal NENs")

    def test_gene_browse_keeps_missing_numbers_json_safe_after_sort(self):
        lung = self.root / "eQTL_GCST004746_Lung_cancer.csv"
        stomach = self.root / "eQTL_C3_STOMACH_NEUROENDOCRINE_EXALLC.csv"
        header = ["gene", "method", "pval", "fdr", "beta", "heterogeneity_pval"]
        with lung.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerow(["TP53", "Wald ratio", 0.2, 0.4, 0.1, ""])
        with stomach.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerow(["TP53", "Wald ratio", 0.1, 0.2, 0.3, 0.5])

        result = MRCatalog(self.root).query_gene_across_datasets("TP53", None, "none", None, ["ALL"])

        self.assertIsNone(result["rows"][1]["heterogeneity_pval"])
        self.assertEqual(result["rows"][0]["heterogeneity_pval"], 0.5)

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
        self.assertEqual(canonical_cancer_label("C3_RECTUM_NEUROENDOCRINE_EXALLC"), "RECTUM_CANCER")
        self.assertEqual(canonical_cancer_label("eQTL_C3_RECTUM_NEUROENDOCRINE_EXALLC.csv"), "RECTUM_CANCER")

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
        self.assertEqual(first["direction"], "Small-cell lung cancer -> SCLC_EXALLC")
        self.assertEqual(first["nen_cancer_type"], "Small-cell lung cancer")
        self.assertEqual(first["nen_role"], "exposure")
        self.assertEqual(second["feature"], "ACTINOMYCOSIS")
        self.assertEqual(second["direction"], "ACTINOMYCOSIS -> Small-cell lung cancer")
        self.assertEqual(second["nen_role"], "outcome")

    def test_finngen_ukb_files_group_by_scientific_notation_threshold(self):
        extra_tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(extra_tmpdir.cleanup)
        extra_root = Path(extra_tmpdir.name)
        extra_dataset = extra_root / "C3_LUNG_NEUROENDO_EXALLC_1e-06.csv"
        with extra_dataset.open("w", newline="") as handle:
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
            writer.writerow(["Food weight", "C3_LUNG_NEUROENDO_EXALLC", "Food weight -> C3_LUNG_NEUROENDO_EXALLC", "Wald ratio", 0.2, 0.8, 1.2, 1.0, 1.4, 0.18])

        self.assertEqual(
            split_trait_dataset_filename(extra_dataset.name),
            ("C3_LUNG_NEUROENDO_EXALLC", "1e-06"),
        )
        self.assertEqual(build_trait_dataset_display_name(extra_dataset.name), "Lung NENs")

        catalog = TraitMRCatalog(self.root, [extra_root])
        listed = catalog.list_datasets()
        datasets = {dataset["dataset_id"]: dataset for dataset in listed}
        self.assertEqual(listed[0]["dataset_id"], "C3_LUNG_NEUROENDO_EXALLC")
        self.assertIn("C3_LUNG_NEUROENDO_EXALLC", datasets)
        self.assertEqual(datasets["C3_LUNG_NEUROENDO_EXALLC"]["iv_strength_options"], ["1e-06"])

        result = catalog.query_dataset(
            "C3_LUNG_NEUROENDO_EXALLC",
            significance_mode="none",
            significance_threshold=None,
            methods=["ALL"],
            iv_strength="1e-06",
        )
        self.assertEqual(result["dataset_id"], "C3_LUNG_NEUROENDO_EXALLC_1e-06.csv")
        self.assertEqual(result["dataset_family"], "C3_LUNG_NEUROENDO_EXALLC")
        self.assertEqual(result["rows"][0]["feature"], "FOOD WEIGHT")
        self.assertEqual(result["rows"][0]["nen_role"], "outcome")
        self.assertEqual(result["rows"][0]["direction"], "FOOD WEIGHT -> Lung NENs")


if __name__ == "__main__":
    unittest.main()
