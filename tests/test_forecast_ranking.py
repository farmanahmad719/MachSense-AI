import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.forecast_ranking import (
    SETS,
    check,
    weights,
    ranking,
    score,
    fit_one,
    reload_pair,
    verify,
    mask,
)
from scripts.verify_targets import source


class TestDevelopment(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(43)
        self.x = pd.DataFrame(rng.normal(size=(500, 6)), columns=SETS["A"])
        self.x["H1"] = 4.0
        self.y = (self.x.TP2 > 1).astype(int).to_numpy()
        self.v = self.x.iloc[:50] + 10

    def test_boundary_and_horizon(self):
        end = pd.Timestamp("2020-05-01")
        d = pd.DataFrame(
            dict(
                timestamp=end - pd.to_timedelta([6, 5, 4, 3, 1], unit="h"),
                failure_label=[0, 0, 1, 0, 0],
                failure_within_1h=[0, 1, 1, np.nan, 0],
                failure_within_6h=1,
            )
        )
        self.assertEqual(mask(d, 1, end).tolist(), [True, True, False, False, False])
        self.assertFalse(mask(d, 6, end).any())

    def test_contract(self):
        for names in [
            SETS["A"][::-1],
            SETS["A"] + ["failure_within_1h"],
            SETS["A"] + ["anomaly_score"],
        ]:
            with self.assertRaises(ValueError):
                check(self.x, names)
        for bad in [np.nan, np.inf, -np.inf]:
            with self.assertRaises(ValueError):
                check(self.x.assign(H1=bad), SETS["A"])

    def test_weights(self):
        self.assertEqual(weights([0, 0, 0, 1]), ({0: 2 / 3, 1: 2.0}, 3.0))
        with self.assertRaises(ValueError):
            weights([0, 0])

    def test_metrics(self):
        r = ranking(np.array([1, 0, 1, 0]), np.array([4, 3, 2, 1]))
        self.assertAlmostEqual(r["ap"], 5 / 6)
        self.assertEqual(r["auc"], 0.75)
        self.assertAlmostEqual(r["lift"], 1 / 3)
        self.assertIsNone(ranking(np.zeros(3), np.ones(3))["auc"])

    def test_scale_and_orientation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            row = {}
            fit_one("LR", "B", self.x, self.y, self.v, path, row)
            m, z = reload_pair("LR", path)
            np.testing.assert_allclose(z.mean_, self.x.mean())
            self.assertEqual(z.scale_[1], 1)
            m.classes_ = m.classes_[::-1]
            with self.assertRaises(ValueError):
                score("LR", m, z, self.v, SETS["A"])

    def test_reproducibility_and_parity(self):
        for alg in ["RF", "XGB", "LR"]:
            scores = []
            for _ in range(2):
                with tempfile.TemporaryDirectory() as tmp:
                    row = {}
                    scores.append(fit_one(alg, "U", self.x, self.y, self.x, Path(tmp), row))
                    self.assertTrue(row["parity"])
                    self.assertGreater(ranking(self.y, scores[-1])["auc"], 0.9)
            np.testing.assert_allclose(*scores, rtol=1e-12, atol=1e-12)

    def test_development_only(self):
        for split in ["test", "../test", "holdout"]:
            with self.assertRaises(PermissionError):
                source(split, "processed")

    def test_evidence(self):
        self.assertEqual(verify()["archives"], 9)
