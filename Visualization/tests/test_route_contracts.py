import unittest

from visualization_app.backend.mr_catalog import (
    default_organ_for_dataset,
    resolve_celltype_source_column,
)


class RouteContractTests(unittest.TestCase):
    def test_pan_cancer_defaults_to_all(self):
        organ = default_organ_for_dataset("eQTL_GCST90477252_Mix_cancer.csv")
        self.assertEqual(organ, "ALL")

    def test_colorectal_and_rectum_have_no_single_cell_default(self):
        self.assertIsNone(default_organ_for_dataset("eQTL_C3_COLORECTAL_NEUROENDO_EXALLC.csv"))
        self.assertIsNone(default_organ_for_dataset("eQTL_C3_RECTUM_NEUROENDOCRINE_EXALLC.csv"))

    def test_celltype_prefers_runtime_available_column(self):
        self.assertEqual(resolve_celltype_source_column(["cell_type", "status"]), "cell_type")
        self.assertEqual(resolve_celltype_source_column(["celltype_manual", "status"]), "celltype_manual")


if __name__ == "__main__":
    unittest.main()
