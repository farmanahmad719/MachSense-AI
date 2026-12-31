"""Synthetic and sealed development explanation regression tests."""

import json
import numpy as np
import pandas as pd
import unittest
from scripts.validate_notebooks import validate
from scripts.xai_review import csv, rank
from scripts.xai_samples import LOCAL, OUT, books, digest, guard, ready, source
from src import failure_inference as frozen, pca_detector as pca, state_aware as state
from src.explainability import (
    Explainer,
    OLD,
    R,
    ROOT,
    TOL,
    _registry,
    check,
    family,
    groups,
    rf_values,
    zscore,
)


class Methods(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Explainer("Global")
        cls.z = cls.g.m
        cls.x = cls.z.Mean.to_frame().T
        cls.st = Explainer("State")
        cls.sx = cls.x.assign(**dict.fromkeys(state.DIGITAL, 0))
        cls.records = sum(
            [json.loads((LOCAL / f"cases{i}.json").read_bytes()) for i in range(1, 4)], []
        )

    def test_registry(self):
        self.assertEqual(len(_registry()), 104)
        for f in ["LR", "RF", "XGB"]:
            self.assertEqual(sum(r["kind"] == f for r in _registry().values()), 32)

    def test_invalid_digest(self):
        with self.assertRaises(ValueError):
            frozen.checked(OLD / "artifact_verification.json", "0" * 64)

    def test_guard(self):
        for path in [
            ROOT / "data/processed/test.parquet",
            R / "heldout_evaluation/anything.csv",
            ROOT / "data/raw/input.csv",
        ]:
            with self.assertRaises(PermissionError):
                guard("open", (path,))
        with self.assertRaises(PermissionError):
            source("processed", "test")

    def test_z(self):
        np.testing.assert_array_equal(
            zscore(np.array([1, 3]), np.array([3, 1]), np.ones(2)), [-2, 2]
        )
        self.assertEqual(self.g.local(self.x.iloc[0])["dominant_sensors"], ["TP2"])

    def test_scale(self):
        for sd in [0.0, np.nan, -1.0]:
            with self.assertRaises(ValueError):
                zscore(np.ones(1), np.zeros(1), np.array([sd]))

    def test_order(self):
        self.assertFalse(self.g.batch(self.x.iloc[:, ::-1])[0]["explanation_available"])

    def test_missing(self):
        row = self.g.batch(self.x.assign(TP2=np.nan))[0]
        self.assertIsNone(row["score"])
        self.assertIsNone(row["alert_active"])
        self.assertIsNone(row["feature_contributions"])

    def test_unsupported(self):
        self.assertFalse(self.g.batch(self.x, method="invented")[0]["explanation_available"])

    def test_encoding(self):
        self.assertEqual(str(state.encode(self.sx.assign(COMP=1, MPG=1)).iloc[0]), "100100")

    def test_invalid_digital(self):
        x = self.sx.assign(COMP=7)
        self.assertEqual(self.st.conditional(x)[0].fallback_reason.iloc[0], "invalid_digital")
        self.assertEqual(self.st.score(x)[0], self.g.score(self.x)[0])

    def test_unseen_rare(self):
        for cond, reason in [
            (self.st.m["count"][:64] == 0, "unseen_reference"),
            ((self.st.m["count"][:64] > 0) & ~self.st.m["supported"][:64], "rare"),
        ]:
            code = np.flatnonzero(cond)[0]
            x = self.x.assign(**dict(zip(state.DIGITAL, map(int, state.STATES[code]))))
            self.assertEqual(self.st.conditional(x)[0].fallback_reason.iloc[0], reason)

    def test_channel_fallback(self):
        t = pd.MultiIndex.from_product(
            [state.STATES, state.ANALOG], names=["state", "sensor"]
        ).to_frame(index=False)
        t = t.assign(count=2000, supported=True, valid=True, mean=5.0, std=1.0)
        t.loc[0, "std"] = 0
        lookup = state.lookup(t, self.z, 1e-6)
        self.assertEqual(lookup["fallback"][0], 1)
        self.assertEqual(lookup["mean"][0, 0], self.z.Mean.iloc[0])

    def test_max_reconstruction(self):
        for r in self.records:
            if r["model_id"] in ["State", "Global"]:
                self.assertAlmostEqual(
                    r["score"], max(map(abs, r["feature_contributions"].values()))
                )

    def test_if(self):
        paths = csv("isolation_paths")
        for k in ["IF-A", "IF-B", "IF-C"]:
            from sklearn.ensemble._iforest import _average_path_length

            c = _average_path_length(np.array([Explainer(k).m.max_samples_]))[0]
            np.testing.assert_allclose(
                2 ** (-paths[paths.model == k]["mean"] / c),
                [r["score"] for r in self.records if r["model_id"] == k],
                atol=1e-10,
            )

    def test_pca(self):
        for k in ["PCA-A", "PCA-B", "PCA-C"]:
            d = csv(k + "_residuals", LOCAL)
            obj = Explainer(k)
            np.testing.assert_allclose(d.scaled - d.reconstructed, d.signed, atol=1e-12)
            np.testing.assert_allclose(d.signed**2 / len(obj.names), d.contribution, atol=1e-12)
            self.assertIn(obj.m["k"], [4, 7, 11])
            self.assertEqual(list(obj.m["scaler"].feature_names_in_), obj.names)

    def test_zero_residual(self):
        self.assertTrue(np.isnan(pca.percentages(np.zeros((1, 2)))).all())

    def test_additive(self):
        for f, n in [("LR", 32), ("RF", 32), ("XGB", 32), ("PCA", 3)]:
            selected = [r for r in self.records if r["model_id"].startswith(f + "-")]
            self.assertEqual(len(set(r["model_id"] for r in selected)), n)
            for r in selected:
                for field in ["feature_contributions", "sensor_group_contributions"]:
                    self.assertLessEqual(
                        abs(r["score"] - r["base_value"] - sum(r[field].values())), TOL[f]
                    )

    def test_bad_bias(self):
        with self.assertRaises(ArithmeticError):
            check(np.array([1.0]), 1.0, np.ones((1, 1)), 1e-7)

    def test_class(self):
        a = np.arange(12).reshape(2, 3, 2)
        np.testing.assert_array_equal(rf_values(a, 2, 3, [0, 1]), a[:, :, 1])
        for b, c in [(a, [1, 0]), (a[:, :, 0], [0, 1])]:
            with self.assertRaises(ValueError):
                rf_values(b, 2, 3, c)

    def test_groups(self):
        for r in _registry().values():
            self.assertEqual(
                sorted(sum(groups(r["features"]).values(), [])), list(range(len(r["features"])))
            )
        with self.assertRaises((StopIteration, RuntimeError)):
            family("unmapped")

    def test_ranks(self):
        self.assertEqual(rank([2, 2, 1, 0], [2, 2, 1, 0])[-1], 1)
        self.assertTrue(np.isnan(rank([0, 0], [2, 3])[0]))
        self.assertTrue(np.isnan(rank([1, 1], [1, 2])[1]))
        with self.assertRaises(ValueError):
            rank([np.nan], [1])

    def test_reference(self):
        bg = json.loads((OUT / "background_registry.json").read_bytes())
        for k in ["processed", "model_ready"]:
            a, b = bg[k + "0"], bg[k + "1"]
            self.assertFalse(set(a["timestamps"]) & set(b["timestamps"]))
            self.assertLess(max(a["timestamps"] + b["timestamps"]), "2020-04-01")

    def test_sampling(self):
        d = csv("sampling_manifest")
        self.assertTrue(d.groupby("model").size().le(21).all())
        for _, g in d[d.shared_case.notna()].groupby(["source", "event"]):
            self.assertEqual(g.timestamp.nunique(), 19)
        self.assertTrue(d[d.shared_case == "precursor"].lead_min.between(0, 1440).all())

    def test_warmup(self):
        d = pd.DataFrame(
            dict(segment_id=[1] * 8 + [2] * 8, **{s: np.arange(16) for s in state.ANALOG}),
            index=pd.date_range("2020-01-01", periods=16, freq="10s"),
        )
        self.assertEqual(list(ready(d, "processed").TP2), [6, 7, 14, 15])
        self.assertEqual(list(ready(d, "processed").TP2_delta6), [6] * 4)
        self.assertTrue(ready(d.iloc[[0, 1, 2, 6, 7]], "processed").empty)

    def test_repeats(self):
        d = csv("explanation_stability").query("experiment=='repeat'")
        self.assertEqual(len(d), len(self.records))
        self.assertEqual(d.max_change.max(), 0)

    def test_invalid_reference(self):
        obj = Explainer("IF-A")
        self.assertFalse(obj.batch(self.x, ref=self.x.iloc[0])[0]["explanation_available"])
        with self.assertRaises(ValueError):
            obj.replace(self.x, self.x.iloc[0, ::-1], [[0]])

    def test_replacement(self):
        d = csv("faithfulness_analysis")
        np.testing.assert_allclose(d.original - d.modified, d.difference, atol=1e-12)
        x = self.x.copy()
        self.g.replace(x, x.iloc[0] + 1, [[0]])
        pd.testing.assert_frame_equal(x, self.x)

    def test_matched(self):
        for r in self.records:
            if r["episode_id"] is None:
                self.assertIsNone(r["alert_active"])
            else:
                self.assertGreater(r["threshold_margin"], 0)

    def test_contract(self):
        fields = json.loads((OUT / "explanation_output_contract.json").read_bytes())["required"]
        for r in self.records + [self.g.local(self.x.iloc[0])]:
            self.assertTrue(set(fields) <= r.keys())
            json.dumps(r, allow_nan=False)

    def test_historical(self):
        for r in _registry().values():
            for p, d in r["artifacts"].items():
                self.assertEqual(digest(ROOT / p), d)
        self.assertEqual(
            books(), json.loads((OUT / "environment_information.json").read_bytes())["books"]
        )

    def test_notebook(self):
        doc = json.loads((ROOT / "notebooks/08_explainable_ai.ipynb").read_bytes())
        validate(doc)
        self.assertEqual([c["execution_count"] for c in doc["cells"][1:-1]], list(range(1, 16)))
        self.assertTrue(
            all(
                c["outputs"] and all(o["output_type"] != "error" for o in c["outputs"])
                for c in doc["cells"][1:-1]
            )
        )
