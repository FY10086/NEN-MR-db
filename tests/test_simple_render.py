import io
import unittest
from typing import Tuple

import numpy as np
import pandas as pd
from PIL import Image

from visualization_app.backend.mr_render import (
    _forest_point_color,
    _heatmap_cell_style,
    render_mr_forest_png,
    render_mr_heatmap_png,
    render_mr_robustness_png,
    render_mr_volcano_png,
    select_forest_rows,
    select_robustness_rows,
)
from visualization_app.backend.single_cell_render import (
    render_categorical_plot_png,
    render_expression_density_png,
    render_feature_plot_png,
)


class SimpleRenderTests(unittest.TestCase):
    def setUp(self):
        self.mr_frame = pd.DataFrame(
            [
                {"gene": "RET", "beta": 0.31, "se": 0.08, "or": 1.36, "or_lci95": 1.16, "or_uci95": 1.61, "pval": 0.001, "fdr": 0.01, "heterogeneity_pval": None, "pleiotropy_pval": None, "mrpresso_pval": None},
                {"gene": "ALK", "beta": -0.12, "se": 0.05, "or": 0.89, "or_lci95": 0.81, "or_uci95": 0.99, "pval": 0.020, "fdr": 0.03, "heterogeneity_pval": 0.2, "pleiotropy_pval": 0.3, "mrpresso_pval": 0.4},
            ]
        )
        self.coords = np.array([[0.0, 0.1], [1.0, 0.2], [2.0, 0.3], [3.0, 0.4]], dtype=np.float32)
        self.expression = np.array([0.0, 2.0, 0.0, 3.0], dtype=np.float32)
        self.categories = np.array(["lung", "lung", "stomach", "stomach"], dtype=object)
        self.clustered_coords = np.array([[0.0, 0.0], [0.05, 0.05], [0.1, 0.1], [0.15, 0.15]], dtype=np.float32)

    def test_mr_forest_png_is_valid(self):
        payload = render_mr_forest_png(self.mr_frame, width=800, height=480)
        self.assert_png(payload, (800, 480))

    def test_mr_volcano_png_is_valid(self):
        payload = render_mr_volcano_png(self.mr_frame, width=800, height=480, highlight_genes=["RET"])
        self.assert_png(payload, (800, 480))

    def test_select_forest_rows_supports_gene_subset_and_or_order(self):
        selected = select_forest_rows(self.mr_frame, genes=["RET", "ALK"])
        self.assertEqual(selected["gene"].tolist(), ["ALK", "RET"])

    def test_select_forest_rows_keeps_one_row_per_gene(self):
        frame = pd.DataFrame(
            [
                {"gene": "RET", "method": "Inverse variance weighted", "pval": 0.001, "fdr": 0.01, "or": 1.36, "or_lci95": 1.16, "or_uci95": 1.61},
                {"gene": "RET", "method": "MR Egger", "pval": 0.020, "fdr": 0.03, "or": 1.20, "or_lci95": 1.02, "or_uci95": 1.42},
                {"gene": "ALK", "method": "Wald ratio", "pval": 0.010, "fdr": 0.02, "or": 0.89, "or_lci95": 0.81, "or_uci95": 0.99},
            ]
        )
        selected = select_forest_rows(frame, genes=["RET", "ALK"])
        self.assertEqual(len(selected), 2)
        self.assertEqual(selected[selected["gene"] == "RET"].iloc[0]["method"], "Inverse variance weighted")

    def test_select_forest_rows_separates_point_and_row_color_logic(self):
        frame = pd.DataFrame(
            [
                {"gene": "SIGLOW", "pval": 0.001, "fdr": 0.01, "or": 0.84, "or_lci95": 0.74, "or_uci95": 0.93},
                {"gene": "SIGHIGH", "pval": 0.002, "fdr": 0.02, "or": 1.24, "or_lci95": 1.11, "or_uci95": 1.39},
                {"gene": "NSLOW", "pval": 0.003, "fdr": 0.20, "or": 0.91, "or_lci95": 0.85, "or_uci95": 0.98},
                {"gene": "NSHIGH", "pval": 0.004, "fdr": 0.30, "or": 1.17, "or_lci95": 1.05, "or_uci95": 1.31},
            ]
        )
        selected = select_forest_rows(frame, genes=["SIGLOW", "SIGHIGH", "NSLOW", "NSHIGH"])
        rows = {row["gene"]: row for _, row in selected.iterrows()}

        self.assertEqual(rows["SIGLOW"]["_forest_fdr_group"], "FDR < 0.05")
        self.assertEqual(rows["SIGHIGH"]["_forest_fdr_group"], "FDR < 0.05")
        self.assertEqual(rows["NSLOW"]["_forest_fdr_group"], "FDR >= 0.05")
        self.assertEqual(rows["NSHIGH"]["_forest_fdr_group"], "FDR >= 0.05")
        self.assertEqual(rows["SIGLOW"]["_forest_or_group"], "OR <= 1")
        self.assertEqual(rows["NSLOW"]["_forest_or_group"], "OR <= 1")
        self.assertEqual(rows["SIGHIGH"]["_forest_or_group"], "OR > 1")
        self.assertEqual(rows["NSHIGH"]["_forest_or_group"], "OR > 1")
        self.assertEqual(rows["SIGLOW"]["_forest_row_fill"], rows["NSLOW"]["_forest_row_fill"])
        self.assertEqual(rows["SIGHIGH"]["_forest_row_fill"], rows["NSHIGH"]["_forest_row_fill"])
        self.assertEqual(rows["SIGLOW"]["_forest_row_fill"], "#dbe9e1")
        self.assertEqual(rows["SIGHIGH"]["_forest_row_fill"], "#efe2cf")
        self.assertEqual(_forest_point_color(rows["SIGLOW"]), _forest_point_color(rows["SIGHIGH"]))
        self.assertEqual(_forest_point_color(rows["NSLOW"]), _forest_point_color(rows["NSHIGH"]))
        self.assertEqual(_forest_point_color(rows["SIGLOW"]), "#c23b3b")
        self.assertEqual(_forest_point_color(rows["NSLOW"]), "#9aa0a6")
        self.assertNotEqual(_forest_point_color(rows["SIGLOW"]), _forest_point_color(rows["NSLOW"]))

    def test_heatmap_cell_style_uses_grey_threshold_rules(self):
        self.assertEqual(_heatmap_cell_style("pval", 0.20)[0], "#a8adb3")
        self.assertEqual(_heatmap_cell_style("fdr", 0.30)[0], "#a8adb3")
        self.assertEqual(_heatmap_cell_style("heterogeneity_pval", 0.01)[0], "#a8adb3")
        self.assertEqual(_heatmap_cell_style("pleiotropy_pval", 0.02)[0], "#a8adb3")
        self.assertEqual(_heatmap_cell_style("mrpresso_pval", 0.03)[0], "#a8adb3")
        self.assertNotEqual(_heatmap_cell_style("pval", 0.01)[0], "#a8adb3")
        self.assertNotEqual(_heatmap_cell_style("heterogeneity_pval", 0.40)[0], "#a8adb3")

    def test_mr_robustness_png_is_valid(self):
        payload = render_mr_robustness_png(self.mr_frame, width=800, height=360)
        self.assert_png(payload, (800, 360))

    def test_mr_heatmap_png_is_valid(self):
        payload = render_mr_heatmap_png(self.mr_frame, width=900, height=540, genes=["RET", "ALK"])
        self.assert_png(payload, (900, 540))

    def test_select_robustness_rows_limits_to_top_signal(self):
        frame = pd.DataFrame(
            [
                {"gene": f"G{idx}", "pval": 0.001 + idx * 0.001, "fdr": 0.01 + idx * 0.01}
                for idx in range(16)
            ]
        )
        selected = select_robustness_rows(frame, limit=8)
        self.assertEqual(len(selected), 8)
        self.assertEqual(selected.iloc[0]["gene"], "G0")
        self.assertEqual(selected.iloc[-1]["gene"], "G7")

    def test_feature_plot_png_is_valid(self):
        payload = render_feature_plot_png(self.coords, self.expression, width=600, height=600)
        self.assert_png(payload, (600, 600))

    def test_expression_density_plot_png_is_valid(self):
        payload = render_expression_density_png(self.coords, self.expression, width=600, height=600)
        self.assert_png(payload, (600, 600))

    def test_categorical_plot_png_includes_legend(self):
        payload = render_categorical_plot_png(
            self.clustered_coords,
            self.categories,
            title="Organ View",
            legend_title="Organ",
            width=640,
            height=640,
        )
        self.assert_png(payload, (640, 640))
        image = Image.open(io.BytesIO(payload)).convert("RGB")
        legend_crop = image.crop((450, 60, 632, 220))
        colors = legend_crop.getcolors(maxcolors=1000000)
        self.assertIsNotNone(colors)
        self.assertGreater(len(colors), 3)

    def assert_png(self, payload: bytes, size: Tuple[int, int]) -> None:
        image = Image.open(io.BytesIO(payload))
        self.assertEqual(image.format, "PNG")
        self.assertEqual(image.size, size)


if __name__ == "__main__":
    unittest.main()
