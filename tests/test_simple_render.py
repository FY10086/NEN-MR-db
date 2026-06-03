import io
import subprocess
import unittest
from typing import Tuple
from unittest import mock

import numpy as np
import pandas as pd
from PIL import Image

from visualization_app.backend import render_core
from visualization_app.backend.mr_forest_render import FOREST_DEFAULT_OR_MAX, _resolve_forest_axis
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
    render_single_cell_density_figure,
    render_single_cell_feature_figure,
    render_single_cell_status_compare_figure,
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

    def test_default_forest_rows_exclude_wide_ci_records(self):
        frame = pd.DataFrame(
            [
                {"gene": "TIGHT", "pval": 0.001, "fdr": 0.01, "or": 1.2, "or_lci95": 0.8, "or_uci95": 2.4},
                {"gene": "WIDE", "pval": 0.002, "fdr": 0.02, "or": 1.4, "or_lci95": 0.7, "or_uci95": FOREST_DEFAULT_OR_MAX + 0.1},
            ]
        )

        default_selected = select_forest_rows(frame)
        custom_selected = select_forest_rows(frame, genes=["TIGHT", "WIDE"])

        self.assertEqual(default_selected["gene"].tolist(), ["TIGHT"])
        self.assertEqual(custom_selected["gene"].tolist(), ["TIGHT", "WIDE"])

    def test_forest_axis_caps_default_or_range(self):
        frame = pd.DataFrame(
            [
                {"gene": "WIDE", "pval": 0.001, "fdr": 0.01, "or": 1.4, "or_lci95": 0.7, "or_uci95": 120.0},
            ]
        )
        selected = select_forest_rows(frame, genes=["WIDE"])

        _axis_min, axis_max = _resolve_forest_axis(selected)

        self.assertEqual(axis_max, FOREST_DEFAULT_OR_MAX)

    def test_heatmap_cell_style_keeps_mr_threshold_failures_grey(self):
        self.assertEqual(_heatmap_cell_style("pval", 0.20)[0], "#a8adb3")
        self.assertEqual(_heatmap_cell_style("fdr", 0.30)[0], "#a8adb3")
        self.assertNotEqual(_heatmap_cell_style("pval", 0.01)[0], "#a8adb3")
        self.assertNotEqual(_heatmap_cell_style("fdr", 0.01)[0], "#a8adb3")

    def test_heatmap_robustness_values_below_point_zero_five_use_highlight_fill(self):
        self.assertEqual(_heatmap_cell_style("heterogeneity_pval", 0.01)[0], "#ccb28a")
        self.assertEqual(_heatmap_cell_style("pleiotropy_pval", 0.02)[0], "#ccb28a")
        self.assertEqual(_heatmap_cell_style("mrpresso_pval", 0.03)[0], "#ccb28a")

    def test_heatmap_robustness_values_above_point_zero_five_use_continuous_scale(self):
        self.assertNotEqual(_heatmap_cell_style("heterogeneity_pval", 0.07)[0], "#ccb28a")
        self.assertNotEqual(_heatmap_cell_style("heterogeneity_pval", 0.07)[0], "#a8adb3")
        self.assertNotEqual(_heatmap_cell_style("heterogeneity_pval", 0.40)[0], "#ccb28a")

    def test_mr_robustness_png_is_valid(self):
        payload = render_mr_robustness_png(self.mr_frame, width=800, height=360)
        self.assert_png(payload, (800, 360))

    def test_mr_heatmap_png_is_valid(self):
        payload = render_mr_heatmap_png(self.mr_frame, width=900, height=540, genes=["RET", "ALK"])
        self.assert_png(payload, (900, 540))

    def test_mr_forest_png_falls_back_when_r_renderer_times_out(self):
        with mock.patch(
            "visualization_app.backend.render_core.subprocess.run",
            side_effect=subprocess.TimeoutExpired(cmd=["Rscript"], timeout=8),
        ):
            payload = render_mr_forest_png(self.mr_frame, width=800, height=480)
        self.assert_png(payload, (800, 480))

    def test_mr_heatmap_png_falls_back_when_r_renderer_times_out(self):
        with mock.patch(
            "visualization_app.backend.render_core.subprocess.run",
            side_effect=subprocess.TimeoutExpired(cmd=["Rscript"], timeout=8),
        ):
            payload = render_mr_heatmap_png(self.mr_frame, width=900, height=540, genes=["RET", "ALK"])
        self.assert_png(payload, (900, 540))

    def test_render_r_figure_uses_temp_script_file(self):
        export = pd.DataFrame([{"value": 1}])

        def fake_run(cmd, **kwargs):
            self.assertEqual(cmd[0], "Rscript")
            self.assertTrue(cmd[1].endswith(".R"))
            self.assertNotEqual(cmd[1], "-e")
            with open(cmd[1], "r", encoding="utf-8") as handle:
                self.assertIn("cat('ok')", handle.read())
            with open(cmd[3], "wb") as handle:
                handle.write(b"fake-image")
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

        with mock.patch("visualization_app.backend.render_core.subprocess.run", side_effect=fake_run):
            payload = render_core._render_r_figure(
                export,
                "cat('ok')\n",
                width=200,
                height=100,
                fmt="png",
                title="Title",
                subtitle="",
                prefix="test_r_render_",
            )
        self.assertEqual(payload, b"fake-image")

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

    def test_single_cell_feature_figure_is_valid(self):
        frame = pd.DataFrame(
            {
                "umap_1": self.coords[:, 0],
                "umap_2": self.coords[:, 1],
                "expression": self.expression,
            }
        )
        payload = render_single_cell_feature_figure(frame, gene="RET", width=640, height=480)
        self.assert_png(payload, (640, 480))

    def test_single_cell_density_figure_is_valid(self):
        frame = pd.DataFrame(
            {
                "umap_1": self.coords[:, 0],
                "umap_2": self.coords[:, 1],
                "expression": self.expression,
            }
        )
        payload = render_single_cell_density_figure(frame, gene="RET", width=640, height=480)
        self.assert_png(payload, (640, 480))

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

    def test_selected_categorical_figure_is_valid(self):
        frame = pd.DataFrame(
            [
                {"umap_1": 0.0, "umap_2": 0.0, "organ": "Lung"},
                {"umap_1": 0.2, "umap_2": 0.1, "organ": "Lung"},
                {"umap_1": 0.4, "umap_2": 0.3, "organ": "Lung"},
            ]
        )
        from visualization_app.backend.single_cell_render import render_single_cell_categorical_figure

        payload = render_single_cell_categorical_figure(
            frame,
            group_key="organ",
            group_label="Organ",
            plot_title="Organ View",
            selected_value="Lung",
            width=920,
            height=760,
        )
        image = Image.open(io.BytesIO(payload))
        self.assertEqual(image.format, "PNG")
        self.assertEqual(image.size[1], 760)
        self.assertGreaterEqual(image.size[0], 919)
        self.assertLessEqual(image.size[0], 920)

    def test_status_compare_figure_is_valid(self):
        frame = pd.DataFrame(
            [
                {"status": "Tumor", "expression": 8.0},
                {"status": "Tumor", "expression": 6.4},
                {"status": "Tumor", "expression": 0.0},
                {"status": "Normal", "expression": 1.6},
                {"status": "Normal", "expression": 0.8},
                {"status": "Normal", "expression": 0.0},
            ]
        )
        payload = render_single_cell_status_compare_figure(frame, gene="RET", width=920, height=760)
        image = Image.open(io.BytesIO(payload))
        self.assertEqual(image.format, "PNG")
        self.assertEqual(image.size[1], 760)

        self.assertGreaterEqual(image.size[0], 919)
        self.assertLessEqual(image.size[0], 920)

    def assert_png(self, payload: bytes, size: Tuple[int, int]) -> None:
        image = Image.open(io.BytesIO(payload))
        self.assertEqual(image.format, "PNG")
        self.assertEqual(image.size, size)


if __name__ == "__main__":
    unittest.main()
