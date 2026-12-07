import unittest

from visualization_app.backend.api import DOWNLOAD_RESOURCES


class DownloadContractTests(unittest.TestCase):
    def test_final_downloads_use_canonical_public_objects(self):
        self.assertTrue(
            str(DOWNLOAD_RESOURCES["single-cell-final-qs"]).endswith(
                "download_counts_v1_76samples/NENIA_v1_final.qs"
            )
        )
        self.assertTrue(
            str(DOWNLOAD_RESOURCES["single-cell-final-h5ad"]).endswith(
                "download_counts_v1_76samples/NENIA_v1_final.h5ad"
            )
        )

    def test_intermediate_downloads_use_canonical_qc_objects(self):
        self.assertTrue(
            str(DOWNLOAD_RESOURCES["single-cell-intermediate-qs"]).endswith(
                "download_counts_v1_76samples/NENIA_v1_input.qs"
            )
        )
        self.assertTrue(
            str(DOWNLOAD_RESOURCES["single-cell-intermediate-h5ad"]).endswith(
                "download_counts_v1_76samples/NENIA_v1_input.h5ad"
            )
        )

    def test_legacy_prefiltered_routes_alias_intermediate_objects(self):
        self.assertEqual(
            DOWNLOAD_RESOURCES["single-cell-prefiltered-qs"],
            DOWNLOAD_RESOURCES["single-cell-intermediate-qs"],
        )
        self.assertEqual(
            DOWNLOAD_RESOURCES["single-cell-prefiltered-h5ad"],
            DOWNLOAD_RESOURCES["single-cell-intermediate-h5ad"],
        )


if __name__ == "__main__":
    unittest.main()
