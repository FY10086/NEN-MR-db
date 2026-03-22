import io
import unittest
from typing import Tuple

import numpy as np
import pandas as pd
from PIL import Image

from cellxgene.backend.simple_render import (
    render_density_plot_png,
    render_feature_plot_png,
    render_mr_forest_png,
    render_mr_robustness_png,
)


class SimpleRenderTests(unittest.TestCase):
    def setUp(self):
        self.mr_frame = pd.DataFrame(
            [
                {"gene": "RET", "beta": 0.31, "se": 0.08, "pval": 0.001, "fdr": 0.01, "heterogeneity_pval": 0.4, "pleiotropy_pval": 0.7, "mrpresso_pval": 0.8},
                {"gene": "ALK", "beta": -0.12, "se": 0.05, "pval": 0.020, "fdr": 0.03, "heterogeneity_pval": 0.2, "pleiotropy_pval": 0.3, "mrpresso_pval": 0.4},
            ]
        )
        self.coords = np.array([[0.0, 0.1], [1.0, 0.2], [2.0, 0.3], [3.0, 0.4]], dtype=np.float32)
        self.expression = np.array([0.0, 2.0, 0.0, 3.0], dtype=np.float32)
        self.categories = np.array(["lung", "lung", "stomach", "stomach"], dtype=object)

    def test_mr_forest_png_is_valid(self):
        payload = render_mr_forest_png(self.mr_frame, width=800, height=480)
        self.assert_png(payload, (800, 480))

    def test_mr_robustness_png_is_valid(self):
        payload = render_mr_robustness_png(self.mr_frame, width=800, height=360)
        self.assert_png(payload, (800, 360))

    def test_feature_plot_png_is_valid(self):
        payload = render_feature_plot_png(self.coords, self.expression, width=600, height=600)
        self.assert_png(payload, (600, 600))

    def test_density_plot_png_is_valid(self):
        payload = render_density_plot_png(self.coords, self.categories, width=600, height=600)
        self.assert_png(payload, (600, 600))

    def assert_png(self, payload: bytes, size: Tuple[int, int]) -> None:
        image = Image.open(io.BytesIO(payload))
        self.assertEqual(image.format, "PNG")
        self.assertEqual(image.size, size)


if __name__ == "__main__":
    unittest.main()
