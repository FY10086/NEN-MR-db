import io
import unittest
from typing import Tuple

import numpy as np
import pandas as pd
from PIL import Image

from visualization_app.backend.simple_render import (
    render_categorical_plot_png,
    render_expression_density_png,
    render_feature_plot_png,
    render_mr_forest_png,
    render_mr_robustness_png,
    select_robustness_rows,
)


class SimpleRenderTests(unittest.TestCase):
    def setUp(self):
        self.mr_frame = pd.DataFrame(
            [
                {"gene": "RET", "beta": 0.31, "se": 0.08, "pval": 0.001, "fdr": 0.01, "heterogeneity_pval": None, "pleiotropy_pval": None, "mrpresso_pval": None},
                {"gene": "ALK", "beta": -0.12, "se": 0.05, "pval": 0.020, "fdr": 0.03, "heterogeneity_pval": 0.2, "pleiotropy_pval": 0.3, "mrpresso_pval": 0.4},
            ]
        )
        self.coords = np.array([[0.0, 0.1], [1.0, 0.2], [2.0, 0.3], [3.0, 0.4]], dtype=np.float32)
        self.expression = np.array([0.0, 2.0, 0.0, 3.0], dtype=np.float32)
        self.categories = np.array(["lung", "lung", "stomach", "stomach"], dtype=object)
        self.clustered_coords = np.array([[0.0, 0.0], [0.05, 0.05], [0.1, 0.1], [0.15, 0.15]], dtype=np.float32)

    def test_mr_forest_png_is_valid(self):
        payload = render_mr_forest_png(self.mr_frame, width=800, height=480)
        self.assert_png(payload, (800, 480))

    def test_mr_robustness_png_is_valid(self):
        payload = render_mr_robustness_png(self.mr_frame, width=800, height=360)
        self.assert_png(payload, (800, 360))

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
