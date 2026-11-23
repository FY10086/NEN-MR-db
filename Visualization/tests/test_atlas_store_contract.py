import tempfile
import unittest
from pathlib import Path

import h5py
import numpy as np

from visualization_app.backend.atlas_store import AtlasStore


def build_fixture_h5ad(path: Path) -> None:
    with h5py.File(path, "w") as handle:
        x = handle.create_group("X")
        x.attrs["encoding-type"] = "csc_matrix"
        x.attrs["shape"] = np.array([5, 3], dtype=np.int64)
        x.create_dataset("data", data=np.array([1.0, 5.0, 2.0], dtype=np.float32))
        x.create_dataset("indices", data=np.array([0, 2, 1], dtype=np.int64))
        x.create_dataset("indptr", data=np.array([0, 2, 3, 3], dtype=np.int64))

        obs = handle.create_group("obs")
        obs.create_dataset("_index", data=np.array([b"c1", b"c2", b"c3", b"c4", b"c5"]))
        for key, categories, codes in [
            ("organ", [b"lung", b"stomach"], [0, 0, 1, 1, 1]),
            ("status", [b"Tumor", b"Normal"], [0, 1, 0, 1, 0]),
            ("cell_type", [b"NE", b"CD8 T cell", b"Natural killer cell", b"Fibroblast"], [0, 1, 2, 3, 2]),
        ]:
            grp = obs.create_group(key)
            grp.create_dataset("categories", data=np.array(categories))
            grp.create_dataset("codes", data=np.array(codes, dtype=np.int8))

        var = handle.create_group("var")
        var.create_dataset("_index", data=np.array([b"GENE1", b"GENE2", b"GENE3"]))
        var.create_dataset("gene_symbols", data=np.array([b"GENE1", b"GENE2", b"GENE3"]))

        obsm = handle.create_group("obsm")
        obsm.create_dataset(
            "X_umap",
            data=np.array([[0.0, 0.1], [1.0, 0.2], [2.0, 0.3], [3.0, 0.4], [4.0, 0.5]], dtype=np.float32),
        )


class AtlasStoreContractTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.path = Path(self.tmpdir.name) / "fixture.h5ad"
        build_fixture_h5ad(self.path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_obs_categories_decode_to_strings(self):
        store = AtlasStore(self.path)
        frame = store.get_obs_frame()
        self.assertEqual(frame["organ"].tolist(), ["lung", "lung", "stomach", "stomach", "stomach"])
        self.assertEqual(frame["cell_type"].tolist(), ["NE", "CD8 T cell", "Natural killer cell", "Fibroblast", "Natural killer cell"])

    def test_gene_plot_frame_normalizes_nk_to_cd8(self):
        store = AtlasStore(self.path)
        frame = store.get_gene_plot_frame("GENE2", status_column="status", celltype_column="cell_type")
        self.assertEqual(frame["celltype"].tolist(), ["NE", "CD8 T cell", "CD8 T cell", "Fibroblast", "CD8 T cell"])
        self.assertNotIn("Natural killer cell", frame["celltype"].tolist())

    def test_gene_lookup_and_expression_slice(self):
        store = AtlasStore(self.path)
        self.assertEqual(store.lookup_gene("gene2"), 1)
        expression = store.get_gene_expression("GENE2")
        self.assertEqual(expression.tolist(), [0.0, 2.0, 0.0, 0.0, 0.0])

    def test_umap_coords_roundtrip(self):
        store = AtlasStore(self.path)
        coords = store.get_umap_coords()
        self.assertEqual(coords.shape, (5, 2))
        self.assertAlmostEqual(float(coords[2, 0]), 2.0)


if __name__ == "__main__":
    unittest.main()
