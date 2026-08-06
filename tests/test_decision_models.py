"""Unit tests for SPK Dosen Pembimbing decision models (AHP & TOPSIS)."""

import unittest
import numpy as np

from models.ahp import compute_ahp_weights, ahp_result
from models.topsis import topsis, rank_dosen


class AHPTests(unittest.TestCase):
    def test_ahp_weights_sum_to_one(self) -> None:
        matrix = [
            [1.0, 3.0, 5.0],
            [1.0 / 3.0, 1.0, 3.0],
            [1.0 / 5.0, 1.0 / 3.0, 1.0],
        ]
        weights, ci, cr, is_consistent = compute_ahp_weights(matrix)
        self.assertAlmostEqual(float(np.sum(weights)), 1.0)
        self.assertTrue(is_consistent)

    def test_ahp_result_dict(self) -> None:
        matrix = [[1.0, 2.0], [0.5, 1.0]]
        res = ahp_result(matrix, ["K1", "K2"])
        self.assertIn("weights", res)
        self.assertIn("K1", res["weights"])
        self.assertTrue(res["is_consistent"])


class TOPSISTests(unittest.TestCase):
    def test_rank_dosen(self) -> None:
        scores = {
            "D01": {"C1": 0.9, "C2": 0.8},
            "D02": {"C1": 0.4, "C2": 0.5},
        }
        weights = {"C1": 0.6, "C2": 0.4}
        keys = ["C1", "C2"]
        df = rank_dosen(scores, weights, keys)
        self.assertEqual(len(df), 2)
        self.assertEqual(df.iloc[0]["dosen_id"], "D01")


if __name__ == "__main__":
    unittest.main()
