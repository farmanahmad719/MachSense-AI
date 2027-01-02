import ast, inspect, json, unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np, pandas as pd
from src import integrated_inference as api
from scripts.integration_run import guard


class Contract(unittest.TestCase):
    def test_invalid(self):
        r = next(api.scenarios())
        for k, v in [
            ("version", 2),
            ("TP2", True),
            ("COMP", 2),
            ("timestamp", "today"),
            ("arrival", "NaT"),
            ("segment_id", 1.0),
            ("asset", ""),
            ("H1", np.nan),
            ("H1", np.inf),
            ("label", 1),
            ("event_id", 1),
            ("maturity", False),
        ]:
            with self.subTest(k=k, v=v), self.assertRaises(ValueError):
                api.validate(dict(r, **{k: v}))
        del r["LPS"]
        self.assertRaises(ValueError, api.validate, r)
        self.assertRaises(ValueError, api.encode, [np.inf])
        self.assertRaises(ValueError, api.Pipeline, [])

    def test_policy(self):
        self.assertRaises(
            PermissionError, guard, "open", (api.ex.ROOT / "data/test.parquet",)
        )
        calls = {
            n.func.attr
            for n in ast.walk(ast.parse(inspect.getsource(api)))
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
        }
        self.assertFalse(
            calls
            & {
                "fit",
                "fit_transform",
                "partial_fit",
                "calibrate",
                "read_parquet",
                "train",
                "CalibratedClassifierCV",
            }
        )
        self.assertRaises(
            ValueError,
            api.fi.checked,
            api.fi.PACKAGE / "package_manifest.json",
            "a" * 64,
        )

    def test_features(self):
        h = {}
        for j, r in enumerate(list(api.scenarios())[:62:2]):
            x, _ = api.features(h, dict(r, TP2=float(j)))
            if j == 29:
                self.assertTrue(np.isnan(x["TP2_median_deviation_5min"]))
        for suffix, v in dict(
            lag_6=24,
            prior6=24,
            change_6=6,
            delta6=6,
            mean7=27,
            rolling_mean_1min=27.5,
            median_deviation_5min=15.5,
            rolling_std_5min=np.sqrt(77.5),
            ema_deviation_30=30
            - pd.Series(range(31)).ewm(span=30, adjust=False).mean().iloc[-1],
        ).items():
            self.assertEqual(x["TP2_" + suffix], float(np.float32(v)))

    def test_boundaries(self):
        h = {}
        a = {}

        def step(s, v, seg=1):
            r = dict(
                next(api.scenarios()),
                timestamp=(
                    pd.Timestamp("2026-01-01") + pd.Timedelta(seconds=s)
                ).isoformat(),
                segment_id=seg,
            )
            _, reset = api.features(h, r)
            return api.alert(a, api.stamp(r["timestamp"]), v, 1, reset)

        self.assertFalse(step(0, 2)["active"])
        self.assertEqual(step(20, 2)["elapsed"], 20)
        self.assertEqual(step(30, 2)["activation"], "2026-01-01T00:00:30")
        self.assertEqual(step(40, 1)["ended_episode"], 1)
        step(50, 2)
        self.assertIsNone(step(60, None)["active"])
        self.assertEqual(step(70, 2)["elapsed"], 0)
        self.assertEqual(step(91, 2)["reset"], "gap")
        self.assertEqual(step(101, 2, 2)["reset"], "segment")
        self.assertRaises(ValueError, step, 101, 2)
        self.assertRaises(ValueError, step, 100, 2)


class Engine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = api.Pipeline(["Global", "State", "LR-B-F1-1h-B"], True)
        cls.rows = list(api.scenarios())[:18]

    def setUp(self):
        self.p.state = {}
        self.p.generation = 0

    def test_order_and_parity(self):
        batch = self.p.batch(self.rows)
        m = self.p.models["LR-B-F1-1h-B"]
        raw = pd.DataFrame(self.rows).rename(columns={"asset": "stream_id"})[
            api.fi.FIELDS
        ]
        raw.timestamp = pd.to_datetime(raw.timestamp)
        expected = m.wrapper.score_batch(raw)
        for i, (o, e) in enumerate(zip(batch, expected, strict=True)):
            d = o["ranking"][m.k]
            self.assertEqual(d["available"], i >= 12)
            self.assertAlmostEqual(d["score"], e["score"])
            self.assertEqual(d["alert"]["active"], e["alert_active"])
            if d["available"]:
                self.assertEqual(
                    list(d["explanation"]["feature_contributions"]), m.names
                )
                self.assertEqual(d["explanation"]["asset"], o["asset"])
                self.assertAlmostEqual(d["explanation"]["score"], e["score"])

    def test_prefix(self):
        a = self.p.batch(self.rows)
        self.setUp()
        b = self.p.batch(self.rows[:-1] + [dict(self.rows[-1], TP2=999.0)])
        for i in range(len(a) - 1):
            for section in ["anomaly", "ranking"]:
                for k, d in a[i][section].items():
                    self.assertEqual(d["score"], b[i][section][k]["score"])

    def test_fallback(self):
        o = self.p.step(dict(self.rows[0], COMP=None))
        self.assertEqual(
            o["anomaly"]["State"]["fallback"]["fallback_reason"], "invalid_digital"
        )
        o = self.p.step(dict(self.rows[1], TP2=None))
        self.assertIsNone(o["anomaly"]["Global"]["alert"]["active"])
        api.encode(o)

    def test_isolation(self):
        rows = [dict(r, TP2=20.0) if r["asset"] == "A" else r for r in self.rows]
        a, b = self.p.batch(rows)[-2:]
        for k in a["anomaly"]:
            self.assertTrue(a["anomaly"][k]["alert"]["active"])
            self.assertFalse(b["anomaly"][k]["alert"]["active"])

    def test_explanation_failure(self):
        with patch.object(
            self.p.models["Global"], "batch", side_effect=RuntimeError("offline")
        ):
            d = self.p.step(self.rows[0])["anomaly"]["Global"]
            self.assertTrue(d["available"])
            self.assertFalse(d["explanation"]["explanation_available"])

    def test_recovery(self):
        self.p.batch(self.rows[:13])
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.json"
            sha = self.p.save(path)
            first = self.p.batch(self.rows[13:])
            self.assertRaises(ValueError, self.p.restore, path, sha)
            self.setUp()
            self.p.restore(path, sha)
            second = list(api.replay(self.p, self.rows[13:]))
            for a, b in zip(first, second, strict=True):
                self.assertEqual(
                    a["anomaly"]["Global"]["alert"], b["anomaly"]["Global"]["alert"]
                )
                self.assertAlmostEqual(
                    a["ranking"]["LR-B-F1-1h-B"]["score"],
                    b["ranking"]["LR-B-F1-1h-B"]["score"],
                )
            self.setUp()
            doc = json.loads(path.read_bytes())
            doc["payload"]["generation"] = 0
            path.write_text(json.dumps(doc))
            self.assertRaises(ValueError, self.p.restore, path, sha)

    def test_transaction(self):
        self.assertRaises(ValueError, self.p.batch, self.rows + [self.rows[0]])
        self.assertEqual(self.p.state, {})
