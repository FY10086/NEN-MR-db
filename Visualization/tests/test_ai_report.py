import unittest

from visualization_app.backend.ai_report import build_trait_mr_values


class TraitMRAIReportTests(unittest.TestCase):
    def test_trait_export_limits_summary_to_top_risk_and_protective_features(self):
        rows = [
            {
                "feature": "FDR_RISK",
                "exposure": "FDR_RISK",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Inverse variance weighted",
                "nsnp": 12,
                "or": 1.4,
                "pval": 0.001,
                "fdr": 0.01,
            },
            {
                "feature": "NOMINAL_PROTECTIVE",
                "exposure": "NOMINAL_PROTECTIVE",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Inverse variance weighted",
                "nsnp": 8,
                "or": 0.70,
                "pval": 0.02,
                "fdr": 0.80,
            },
            {
                "feature": "NOMINAL_PROTECTIVE",
                "exposure": "NOMINAL_PROTECTIVE",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "MR Egger",
                "nsnp": 3,
                "or": 0.60,
                "pval": 0.04,
                "fdr": 0.90,
            },
            {
                "feature": "EXTREME_OR_NOT_SIGNIFICANT",
                "exposure": "EXTREME_OR_NOT_SIGNIFICANT",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Wald ratio",
                "nsnp": 1,
                "or": 99.0,
                "pval": 0.50,
                "fdr": 0.999,
            },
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

        selected_table = values["trait_mr_result_table_tsv"]
        focus_table = values["trait_mr_discussion_focus_table_tsv"]
        nominal_table = values["nominal_p_feature_table_tsv"]
        self.assertEqual(values["record_count"], 4)
        self.assertEqual(values["fdr_significant_count"], 1)
        self.assertEqual(values["nominal_p_count"], 1)
        self.assertEqual(values["discussion_focus_count"], 2)

        self.assertEqual(selected_table, focus_table)
        self.assertIn("FDR_RISK", focus_table)
        self.assertNotIn("NOMINAL_PROTECTIVE", focus_table)
        self.assertNotIn("EXTREME_OR_NOT_SIGNIFICANT", focus_table)
        self.assertIn("Nominal Protective", nominal_table)
        self.assertIn("protective_direction", nominal_table)
        self.assertIn("Inverse variance weighted", nominal_table)
        self.assertEqual(len(nominal_table.splitlines()) - 1, 1)
        self.assertNotIn("EXTREME_OR_NOT_SIGNIFICANT", nominal_table)
        self.assertIn("clinical_feature_readable_label", focus_table)
        self.assertIn("Trait -> NEN (OR < 1)", nominal_table)
        self.assertIn("smallest P", values["discussion_focus_selection_note"])
        self.assertIn("OR < 1 has 1", values["nominal_group_summary"])
        self.assertIn("not all of them", values["nominal_group_summary"])
        self.assertIn("opposite analysis direction", values["reverse_direction_answer"])
        self.assertNotIn("reverse-direction evidence", values["reverse_direction_answer"])
        self.assertIn("FDR < 0.05", values["discussion_focus_selection_note"])
        self.assertIn("established risk or protective factor", values["discussion_focus_selection_note"])
        self.assertNotIn("EXTREME_OR_NOT_SIGNIFICANT", values["main_result_report"])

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
        self.assertEqual(values["fdr_significant_count"], 12)
        self.assertEqual(len(focus_rows), 12)
        self.assertIn("RISK_12", focus_table)
        self.assertIn("RISK_1", focus_table)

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

    def test_opposite_direction_is_not_called_reverse_mr_for_a_different_pair(self):
        rows = [
            {
                "feature": "SCLC",
                "exposure": "Lung_cancer",
                "outcome": "C3_SCLC_EXALLC",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "exposure",
                "method": "Inverse variance weighted",
                "nsnp": 24,
                "or": 1.48,
                "pval": 1e-8,
                "fdr": 0.0003,
            },
            {
                "feature": "EVER_SMOKER",
                "exposure": "EVER_SMOKER",
                "outcome": "Lung_cancer",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Inverse variance weighted",
                "nsnp": 217,
                "or": 1.55,
                "pval": 1e-7,
                "fdr": 0.001,
            },
            {
                "feature": "NOMINAL_TRAIT",
                "exposure": "NOMINAL_TRAIT",
                "outcome": "Lung_cancer",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Inverse variance weighted",
                "nsnp": 10,
                "or": 1.2,
                "pval": 0.01,
                "fdr": 0.2,
            },
            {
                "feature": "NOMINAL_OUTCOME",
                "exposure": "Lung_cancer",
                "outcome": "NOMINAL_OUTCOME",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "exposure",
                "method": "Inverse variance weighted",
                "nsnp": 10,
                "or": 0.8,
                "pval": 0.02,
                "fdr": 0.3,
            },
        ]
        values = build_trait_mr_values(
            request={"dataset_id": "LUNG_CANCER", "methods": ["ALL"]},
            query={"rows": rows, "dataset_family": "LUNG_CANCER", "dataset_id": "LUNG_CANCER.csv"},
            source_url="/static/trait-mr.html",
        )
        answer = values["reverse_direction_answer"]
        self.assertIn("Top association in the opposite analysis direction", answer)
        self.assertIn("EVER_SMOKER", answer)
        self.assertIn("do not call it reverse-direction evidence", answer)
        self.assertIn("Trait -> NEN (OR > 1)", values["nominal_p_feature_table_tsv"])
        self.assertIn("NEN -> Trait (OR < 1)", values["nominal_p_feature_table_tsv"])
        self.assertIn("OR > 1 has 1", values["nominal_group_summary"])
        self.assertIn("OR < 1 has 1", values["nominal_group_summary"])
        self.assertIn("Not evaluable from a single method", values["method_concordance"])

    def test_export_caps_long_results_and_compares_methods_for_one_pair(self):
        rows = [
            {
                "feature": "TOP",
                "exposure": "TOP",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Inverse variance weighted",
                "nsnp": 10,
                "beta": 0.2,
                "or": 1.2,
                "pval": 1e-6,
                "fdr": 0.001,
            },
            {
                "feature": "TOP",
                "exposure": "TOP",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "MR Egger",
                "nsnp": 10,
                "beta": 0.1,
                "or": 1.1,
                "pval": 0.01,
                "fdr": 0.02,
            },
            {
                "feature": "OTHER",
                "exposure": "OTHER",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Wald ratio",
                "nsnp": 4,
                "beta": -0.4,
                "or": 0.7,
                "pval": 1e-5,
                "fdr": 0.002,
            },
        ]
        rows.extend(
            {
                "feature": f"FDR_{index}",
                "exposure": f"FDR_{index}",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Wald ratio",
                "nsnp": 4,
                "beta": 0.1,
                "or": 1.1,
                "pval": 0.001,
                "fdr": 0.01 + index / 1000,
            }
            for index in range(1, 34)
        )
        rows.extend(
            {
                "feature": f"NOM_GT_{index}",
                "exposure": f"NOM_GT_{index}",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Wald ratio",
                "nsnp": 4,
                "or": 1.05,
                "pval": 0.01,
                "fdr": 0.2 + index / 1000,
            }
            for index in range(1, 26)
        )
        rows.extend(
            {
                "feature": f"NOM_LT_{index}",
                "exposure": f"NOM_LT_{index}",
                "outcome": "LUNG_CANCER",
                "nen_cancer_type": "LUNG_CANCER",
                "nen_role": "outcome",
                "method": "Wald ratio",
                "nsnp": 4,
                "or": 0.95,
                "pval": 0.02,
                "fdr": 0.4 + index / 1000,
            }
            for index in range(1, 4)
        )
        values = build_trait_mr_values(
            request={"dataset_id": "LUNG_CANCER", "methods": ["ALL"]},
            query={"rows": rows, "dataset_family": "LUNG_CANCER", "dataset_id": "LUNG_CANCER.csv"},
            source_url="/static/trait-mr.html",
        )
        focus_rows = values["trait_mr_discussion_focus_table_tsv"].splitlines()[1:]
        nominal_rows = values["nominal_p_feature_table_tsv"].splitlines()[1:]
        self.assertEqual(len(focus_rows), 30)
        self.assertGreater(values["fdr_significant_count"], 30)
        self.assertIn("smallest FDR", values["discussion_focus_selection_note"])
        self.assertIn("NENIA platform", values["discussion_focus_selection_note"])
        self.assertEqual(len(nominal_rows), 23)
        self.assertIn("OR > 1 has 25", values["nominal_group_summary"])
        self.assertIn("lists 20", values["nominal_group_summary"])
        self.assertIn("OR < 1 has 3", values["nominal_group_summary"])
        self.assertEqual(values["method_concordance"], "concordant")
        self.assertNotIn("leave_one_out_available", values)


if __name__ == "__main__":
    unittest.main()
