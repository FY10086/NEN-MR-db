import unittest

from visualization_app.backend.ai_report import build_trait_mr_values


class TraitMRAIReportTests(unittest.TestCase):
    def test_trait_export_limits_summary_to_top_risk_and_protective_features(self):
        rows = []
        for index, odds in enumerate([0.10, 0.20, 0.30, 0.40, 0.50, 0.60], start=1):
            rows.append(
                {
                    "feature": f"LOW_{index}",
                    "exposure": f"LOW_{index}",
                    "outcome": "LUNG_CANCER",
                    "nen_cancer_type": "LUNG_CANCER",
                    "nen_role": "outcome",
                    "method": "Wald ratio",
                    "nsnp": 1,
                    "or": odds,
                    "pval": 0.001,
                    "fdr": 0.01,
                }
            )
        for index, odds in enumerate([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], start=1):
            rows.append(
                {
                    "feature": f"HIGH_{index}",
                    "exposure": "LUNG_CANCER",
                    "outcome": f"HIGH_{index}",
                    "nen_cancer_type": "LUNG_CANCER",
                    "nen_role": "exposure",
                    "method": "Wald ratio",
                    "nsnp": 1,
                    "or": odds,
                    "pval": 0.001,
                    "fdr": 0.01,
                }
            )
        rows.append(
            {
                "feature": "NOT_SIGNIFICANT",
                "exposure": "NOT_SIGNIFICANT",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Wald ratio",
                "nsnp": 1,
                "or": 99.0,
                "pval": 0.50,
                "fdr": 0.50,
            }
        )

        values = build_trait_mr_values(
            request={
                "dataset_id": "LUNG_CANCER",
                "iv_strength": "-6",
                "significance_mode": "none",
                "significance_threshold": None,
                "methods": ["ALL"],
            },
            query={"rows": rows, "dataset_family": "LUNG_CANCER", "dataset_id": "LUNG_CANCER_-6.csv"},
            source_url="/static/trait-mr.html",
        )

        selected_table = values["trait_mr_result_table_tsv"]
        focus_table = values["trait_mr_discussion_focus_table_tsv"]
        self.assertEqual(values["record_count"], 13)
        self.assertEqual(values["representative_result_count"], 10)
        self.assertEqual(values["discussion_focus_count"], 10)

        self.assertEqual(selected_table, focus_table)
        self.assertIn("LOW_1", selected_table)
        self.assertIn("LOW_5", selected_table)
        self.assertNotIn("LOW_6", selected_table)
        self.assertIn("HIGH_6", selected_table)
        self.assertIn("HIGH_3", selected_table)
        self.assertNotIn("HIGH_2", selected_table)
        self.assertNotIn("HIGH_1", selected_table)
        self.assertIn("NOT_SIGNIFICANT", selected_table)
        self.assertIn("discussion_focus_group", selected_table)
        self.assertIn("clinical_feature_readable_label", selected_table)
        self.assertIn("clinical_feature_raw_label", selected_table)
        self.assertIn("clinical_feature_source", selected_table)
        self.assertIn("clinical_feature_interpretation_note", selected_table)
        self.assertIn("protective_or_lt_1_lowest", selected_table)
        self.assertIn("risk_or_gt_1_highest", selected_table)
        self.assertIn("OR < 1", values["discussion_focus_selection_note"])
        self.assertIn("OR > 1", values["discussion_focus_selection_note"])
        self.assertIn("does not export the full Bidirectional MR table", values["discussion_focus_selection_note"])

    def test_trait_export_keeps_only_available_risk_direction_top_five(self):
        rows = [
            {
                "feature": f"RISK_{index}",
                "exposure": f"RISK_{index}",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Wald ratio",
                "nsnp": 1,
                "or": odds,
                "pval": 0.001,
                "fdr": 0.01,
            }
            for index, odds in enumerate([1.10, 1.20, 1.30, 1.40, 1.50, 1.60, 1.70, 1.80, 1.90, 2.00, 2.10, 2.20], start=1)
        ]

        values = build_trait_mr_values(
            request={
                "dataset_id": "LUNG_CANCER",
                "iv_strength": "-6",
                "significance_mode": "none",
                "significance_threshold": None,
                "methods": ["ALL"],
            },
            query={"rows": rows, "dataset_family": "LUNG_CANCER", "dataset_id": "LUNG_CANCER_-6.csv"},
            source_url="/static/trait-mr.html",
        )

        focus_table = values["trait_mr_discussion_focus_table_tsv"]
        focus_rows = focus_table.splitlines()[1:]
        self.assertEqual(values["discussion_focus_count"], 5)
        self.assertEqual(len(focus_rows), 5)
        self.assertIn("RISK_12", focus_table)
        self.assertIn("RISK_8", focus_table)
        self.assertNotIn("RISK_7", focus_table)

    def test_trait_export_adds_ukb_and_finngen_feature_source_guidance(self):
        rows = [
            {
                "feature": "H25 Senile cataract",
                "exposure": "Diagnoses - main ICD10: H25 Senile cataract",
                "outcome": "C3_LUNG_NEUROENDO_EXALLC",
                "nen_cancer_type": "C3_LUNG_NEUROENDO_EXALLC",
                "nen_role": "outcome",
                "method": "Wald ratio",
                "nsnp": 1,
                "or": 2.0,
                "pval": 0.001,
                "fdr": 0.01,
            },
            {
                "feature": "THYMUSDISNAS",
                "exposure": "Lung_cancer",
                "outcome": "E4_THYMUSDISNAS",
                "nen_cancer_type": "Lung_cancer",
                "nen_role": "exposure",
                "method": "Wald ratio",
                "nsnp": 1,
                "or": 0.5,
                "pval": 0.001,
                "fdr": 0.01,
            },
        ]

        values = build_trait_mr_values(
            request={
                "dataset_id": "C3_LUNG_NEUROENDO_EXALLC",
                "iv_strength": "1e-06",
                "significance_mode": "none",
                "significance_threshold": None,
                "methods": ["ALL"],
            },
            query={
                "rows": rows,
                "dataset_family": "C3_LUNG_NEUROENDO_EXALLC",
                "dataset_id": "C3_LUNG_NEUROENDO_EXALLC_1e-06.csv",
            },
            source_url="/static/trait-mr.html",
        )

        focus_table = values["trait_mr_discussion_focus_table_tsv"]
        self.assertIn("Diagnoses - main ICD10: H25 Senile cataract", focus_table)
        self.assertIn("Senile cataract (main ICD10, ICD10 H25, UK Biobank)", focus_table)
        self.assertIn("UK Biobank / UKB Neale clinical phenotype", focus_table)
        self.assertIn("E4_THYMUSDISNAS", focus_table)
        self.assertIn("Disease of thymus, other/unspecified", focus_table)
        self.assertIn("FinnGen phenotype label", focus_table)


if __name__ == "__main__":
    unittest.main()
