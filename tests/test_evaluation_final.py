"""Synthetic edge cases and aggregate regressions."""

import json
import unittest

import numpy as np
import pandas as pd

from scripts import evaluation_final as f
from src.consolidated_evaluation import GRID


def grid():
    rows = []
    for id, (algorithm, weight, fold, hours, configuration, event) in GRID.items():
        for support in ["native", "common"]:
            rows.append(
                dict.fromkeys(f.MET, fold)
                | dict(
                    id=id,
                    algorithm=algorithm,
                    weight=weight,
                    fold=fold,
                    hours=hours,
                    configuration=configuration,
                    event=event,
                    support=support,
                    population=configuration if support == "native" else "intersection",
                    train_n=10,
                    detected=fold - 1,
                )
            )
    return pd.DataFrame(rows)


def sample():
    return grid().iloc[[1, 3]].assign(scope="forecast", scenario="common", scored=5, exposure_s=10)


class EvaluationFinal(unittest.TestCase):
    def test_zero_exposure(self):
        self.assertTrue(np.isnan(f.operational(0, 2, 0, 0, 1)[1]))

    def test_no_episodes(self):
        p, w, r = f.operational(0, 0, 86400, 0, 0)
        self.assertTrue(np.isnan(p) and np.isnan(r))
        self.assertEqual(w, 0)

    def test_missing(self):
        self.assertTrue(np.isnan(f.operational(np.nan, 1, 10, 1, 1)[0]))

    def test_repeats(self):
        self.assertEqual(f.operational(6, 2, 43200, 1, 1), (0.75, 4, 1))

    def test_cost(self):
        self.assertEqual(
            f.burden(sample().assign(workload=2)).minutes_day.tolist(), [2, 2, 10, 10, 20, 20]
        )

    def test_transfer(self):
        t = f.transfer(grid())
        self.assertEqual(len(t), 96)
        self.assertTrue(t.delta_lift.eq(1).all() and t.delta_lead_min.isna().all())

    def test_missing_coordinate(self):
        with self.assertRaises(ValueError):
            f.transfer(grid().iloc[1:])

    def test_bad_pair(self):
        for k, v in [
            ("hours", 6),
            ("population", "other"),
            ("fold", 2),
            ("support", "common"),
            ("event", "F3"),
        ]:
            d = grid()
            d.loc[0, k] = v
            with self.assertRaises(ValueError):
                f.transfer(d)

    def test_runtime(self):
        self.assertEqual(f.divide(1000, 0.25), 4000)
        self.assertEqual(f.divide(0.25 * 1000, 1000), 0.25)
        self.assertEqual(f.relative(4, 2, "batch", "batch"), 2)
        for seconds in [0, -1, None, np.nan]:
            self.assertTrue(np.isnan(f.divide(1, seconds)))

    def test_mixed_interface(self):
        with self.assertRaises(ValueError):
            f.relative(1, 1, "batch", "single")

    def test_equal(self):
        self.assertTrue(f.frontier(sample()).status.eq("frontier").all())

    def test_dominated(self):
        self.assertEqual(
            f.frontier(sample().assign(workload=[1, 2])).status.tolist(), ["frontier", "dominated"]
        )

    def test_tradeoff(self):
        self.assertTrue(
            f.frontier(sample().assign(workload=[1, 2], lift=[1, 2])).status.eq("frontier").all()
        )

    def test_unknown(self):
        self.assertEqual(
            f.frontier(sample().assign(lift=[1, np.nan])).status.tolist(),
            ["no peer", "missing objective"],
        )

    def test_population(self):
        for key in f.GROUP + ["scored", "exposure_s"]:
            with self.assertRaises(ValueError):
                f.frontier(sample().assign(**{key: [1, 2]}))

    def test_unsigned(self):
        base = dict(heldout_access=False, future_data=dict(collected=False))
        doc = json.loads(json.dumps(f.protocol(base)))
        self.assertFalse(doc["approved"])
        self.assertEqual(doc["inherited"], base)
        with self.assertRaises(ValueError):
            f.protocol(dict(base, heldout_access=True))

    def test_evidence(self):
        d = {}
        f.assessment(d.__setitem__, {})
        self.assertEqual(
            d["deployment_readiness"]["stages"]["Independent validation"], "NOT_AVAILABLE"
        )
        self.assertEqual(len(d["acceptance_assessment"]), 12)

    def test_regression(self):
        p = pd.read_csv(f.OUT / "pareto_analysis.csv")
        self.assertEqual(len(p), 224)
        self.assertEqual(p.changed.dropna().tolist(), [False] * 192)
        self.assertEqual(len(pd.read_csv(f.OUT / "transfer_stability.csv")), 48)

    def test_support_delta(self):
        r = pd.read_csv(f.OUT / "robustness_analysis.csv")
        for k in f.MET:
            np.testing.assert_allclose(
                r["delta_" + k], r["common_" + k] - r["native_" + k], atol=1e-10
            )
        self.assertTrue(r.delta_scored.le(0).all())

    def test_strict_rule(self):
        d = pd.read_csv(f.OUT / "score_tie_analysis.csv")
        self.assertTrue(
            (
                d.evaluation_rate
                + d.ties
                / d.id.map(
                    pd.concat(
                        [
                            pd.read_csv(f.OUT / (name + "_decision_matrix.csv"))
                            for name in ["anomaly", "supervised"]
                        ]
                    )
                    .query("scenario in ['native','primary_full']")
                    .set_index("id")
                    .scored
                )
                <= 1.00000001
            ).all()
        )
