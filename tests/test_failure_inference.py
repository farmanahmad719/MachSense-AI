import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from scripts.inference_exercise import fixture, compare
from scripts.inference_guard import guard
from src.failure_inference import (
    ROOT,
    PACKAGE,
    registry,
    checked,
    location,
    runtime,
    decision,
    advance,
    History,
    StreamState,
    load_model,
    score_batch,
    score_observation,
    FIELDS,
    prepare,
)
import pandas as pd
import numpy as np
import json

LR = "LR-U-F1-1h-B"


class Trust(unittest.TestCase):
    def test_complete(self):
        rows = registry()
        self.assertEqual(len(rows), 96)
        self.assertEqual(sum(r["scaler"] is not None for r in rows.values()), 32)
        for r in rows.values():
            for ref in [r["estimator"], r["scaler"]]:
                if ref:
                    checked(ROOT / ref["path"], ref["sha256"])

    def test_bad_digest(self):
        with self.assertRaises(ValueError):
            checked(PACKAGE / "input_schema.json", "0" * 64)

    def test_missing(self):
        with self.assertRaises(FileNotFoundError):
            checked(PACKAGE / "missing", "")

    def test_unknown(self):
        with self.assertRaises(KeyError):
            load_model("../fake")

    def test_location(self):
        for path in ["../model.joblib", "data/model.joblib", "models/other/attempt1/model.joblib"]:
            with self.assertRaises(ValueError):
                location(registry()[LR], dict(path=path), "model.joblib")

    def test_runtime(self):
        with self.assertRaises(ValueError):
            runtime(dict(registry()[LR]["runtime"], python="0"))

    def test_access(self):
        for split in ["raw", "processed", "model_ready"]:
            with self.assertRaises(PermissionError):
                guard("open", (str(ROOT / "data" / split / "test.parquet"),))

    def test_policy(self):
        rows = registry()
        r = rows[LR]
        original = json.loads(
            checked(ROOT / r["threshold_registry"], r["threshold_registry_sha256"])
        )["rows"]
        self.assertTrue(all(rows[k]["threshold"] == v["threshold"] for k, v in original.items()))


class Contract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load_model(LR)

    def setUp(self):
        self.d = fixture().iloc[:9].copy()

    def test_order(self):
        self.assertEqual(len(self.m.score_batch(self.d)), 9)
        with self.assertRaises(ValueError):
            self.m.score_batch(self.d[self.d.columns[::-1]])

    def test_labels(self):
        for name in [
            "failure_label",
            "next_failure_event_id",
            "failure_within_1h",
            "maintenance",
            "extra",
        ]:
            with self.assertRaises(ValueError):
                self.m.score_batch(self.d.assign(**{name: 0}))
        with self.assertRaises(ValueError):
            self.m.score_batch(self.d.drop(columns="H1"))

    def test_types(self):
        for v in ["1", True]:
            with self.assertRaises(ValueError):
                self.m.score_batch(self.d.assign(TP2=v))

    def test_timestamps(self):
        for t in [pd.NaT, "invalid", pd.Timestamp("2000", tz="UTC")]:
            with self.assertRaises(ValueError):
                self.m.score_batch(self.d.assign(timestamp=t))

    def test_rejected_atomic(self):
        state = StreamState()
        for indices in [[0, 0], [1, 0]]:
            with self.assertRaises(ValueError):
                self.m.score_batch(self.d.iloc[indices], state)
            self.assertFalse(state._items)

    def test_missing(self):
        for x in [np.nan, np.inf, -np.inf]:
            d = self.d.copy()
            d.loc[0, "TP2"] = x
            out = self.m.score_batch(d)
            self.assertFalse(out[6]["data_available"])
            self.assertTrue(out[7]["data_available"])
            d = self.d.copy()
            d.loc[0, "H1"] = x
            self.assertTrue(self.m.score_batch(d)[6]["data_available"])

    def test_features(self):
        d = self.d.assign(TP2=np.arange(9), Motor_current=np.arange(9) * 2)
        _, x = self.m._run(d.itertuples(index=False, name=None), StreamState())
        np.testing.assert_array_equal(x[6, 6:], [0, 3, 6, 0, 6, 12])

    def test_prefix(self):
        a = self.m.score_batch(self.d)
        self.d.loc[8, "TP2"] = 1e6
        b = self.m.score_batch(self.d)
        compare(a[:-1], b[:-1])

    def test_boundaries(self):
        a = self.m.score_batch(fixture())
        self.assertTrue(a[8]["data_available"])
        self.assertEqual(a[13]["reset_reason"], "segment")
        self.assertEqual(a[24]["reset_reason"], "gap")
        self.assertFalse(a[29]["data_available"])
        self.assertTrue(a[30]["data_available"])

    def test_isolation(self):
        state = StreamState()
        self.m.score_batch(self.d.iloc[:6], state)
        self.assertFalse(
            self.m.score_batch(self.d.iloc[:1].assign(stream_id="B"), state)[0]["data_available"]
        )
        self.assertTrue(self.m.score_batch(self.d.iloc[6:7], state)[0]["data_available"])
        self.assertFalse(
            load_model("LR-B-F1-1h-B").score_batch(self.d.iloc[:1], state)[0]["data_available"]
        )
        state.reset(LR, "synthetic-A")
        self.assertIsNone(self.m.score_batch(self.d.iloc[:1], state)[0]["score"])

    def test_chunked(self):
        a = self.m.score_batch(self.d)
        s = StreamState()
        compare(a, self.m.score_batch(self.d.iloc[:3], s) + self.m.score_batch(self.d.iloc[3:], s))
        s = StreamState()
        compare(a, [self.m.score_observation(r, s) for r in self.d.to_dict("records")])

    def test_output(self):
        out = self.m.score_batch(self.d)
        for k in ["score", "raw_alert", "alert_active", "elapsed_seconds"]:
            self.assertIsNone(out[0][k])
        self.assertEqual(
            [
                out[-1][k]
                for k in ["model_version", "horizon_hours", "calibration_status", "readiness"]
            ],
            ["v1", 1, "uncalibrated", "REPRODUCIBLE_OFFLINE_RESEARCH_CANDIDATE"],
        )
        json.dumps(out, allow_nan=False)

    def test_lr(self):
        m = self.m
        before = m.scaler.mean_.copy()
        beta = m.estimator.coef_.copy()
        with patch.object(m.estimator, "fit", side_effect=AssertionError), patch.object(
            m.scaler, "fit", side_effect=AssertionError
        ):
            out, x = m._run(self.d.itertuples(index=False, name=None), StreamState())
            expected = (x[-1] - before) / m.scaler.scale_ @ beta[0] + m.estimator.intercept_[0]
            self.assertAlmostEqual(out[-1]["score"], expected)
        np.testing.assert_array_equal(m.scaler.mean_, before)
        np.testing.assert_array_equal(m.estimator.coef_, beta)

    def test_rf(self):
        m = load_model("RF-U-F2-1h-A")
        x = self.d[FIELDS[3:]]
        np.testing.assert_allclose(m._predict(x), m.estimator.predict_proba(x)[:, 1])
        with patch.object(m.estimator, "classes_", np.array([1, 0])):
            with self.assertRaises(ValueError):
                m._predict(x)

    def test_margin(self):
        m = load_model("XGB-U-F1-1h-A")
        x = self.d[FIELDS[3:]]
        np.testing.assert_array_equal(m._predict(x), m.estimator.predict(x, output_margin=True))


class Alerts(unittest.TestCase):
    def test_strict(self):
        self.assertFalse(decision(0, 0))
        self.assertTrue(decision(0, -1))
        self.assertTrue(decision(-2, -3))
        self.assertTrue(decision(np.nextafter(1.0, 2.0), 1.0))
        for v in [None, np.nan, np.inf]:
            self.assertIsNone(decision(v, 0))

    def test_elapsed(self):
        h = History()
        for sec in [0, 20, 29, 30, 40, 61]:
            t = pd.Timestamp(sec, unit="s")
            _, _, reset = prepare(h, [1.0] * 6, 0, t, False)
            _, active, _ = advance(h, t, True, reset)
            self.assertEqual(active, sec in [30, 40])
            if active:
                self.assertEqual(h.activation, pd.Timestamp(30, unit="s"))

    def test_resets(self):
        for raw, reason in [(None, None), (False, None), (True, "segment"), (True, "gap")]:
            h = History(start=pd.Timestamp(0, unit="s"))
            self.assertFalse(advance(h, pd.Timestamp(30, unit="s"), raw, reason)[1])
