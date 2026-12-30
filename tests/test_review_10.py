import unittest
import numpy as np
from scripts.development_diagnostics import inspect_scores


class ScoreTests(unittest.TestCase):
    def test_constant(self):
        r, p = inspect_scores(np.array([1, 0, 0, 0]), np.zeros(4))
        self.assertEqual((r["ap_check"], r["auc_check"], r["largest"]), (0.25, 0.5, 4))
        self.assertTrue(r["constant"])

    def test_exact_and_rounded(self):
        r, _ = inspect_scores(np.array([0, 1, 0]), np.array([0.0, 0.00001, 0.00001]))
        self.assertEqual((r["distinct"], r["rounded4_distinct"], r["mode_pos"]), (2, 1, 1))

    def test_tie_order(self):
        for y in [[0, 1, 0], [1, 0, 0]]:
            r, p = inspect_scores(np.array(y), np.array([0.0, 0.0, 1.0]))
            self.assertAlmostEqual(r["ap_check"], 1 / 3)
            self.assertAlmostEqual(r["auc_check"], 0.25)

    def test_contribution(self):
        r, p = inspect_scores(np.array([1, 0, 1, 0]), np.array([1.0, 2.0, 3.0, 4.0]))
        np.testing.assert_allclose(p, [0.5, 0.5])
        self.assertAlmostEqual(p.mean(), r["ap_check"])

    def test_invalid(self):
        for y, s in [([0, 1], [0, np.nan]), ([1, 1], [1, 2]), ([0, 1], [1])]:
            with self.assertRaises(ValueError):
                inspect_scores(np.array(y), np.array(s))
