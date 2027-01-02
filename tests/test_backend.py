import json, unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from fastapi.testclient import TestClient
from pydantic import ValidationError
from api.main import Settings, create_app
from src import integrated_inference as core

URL = "/api/v1/inference"
MODELS = ["Global", "State", "LR-B-F1-1h-B"]


def rows(asset="A"):
    return [dict(o, asset=asset) for o in list(core.scenarios())[:20:2]]


class Startup(unittest.TestCase):
    def test_no_default(self):
        with TestClient(create_app(Settings(enabled=[]))) as c:
            self.assertEqual(c.get("/health").status_code, 200)
            self.assertEqual(c.get("/ready").status_code, 503)
            self.assertEqual(c.post(URL, json=rows()[0]).status_code, 503)

    def test_integrity(self):
        with patch.object(
            core.fi, "checked", side_effect=ValueError("secret/path")
        ), TestClient(create_app(Settings(enabled=["Global"]))) as c:
            r = c.get("/ready")
            self.assertEqual(r.status_code, 503)
            self.assertNotIn("secret", r.text)
            self.assertEqual(c.get("/api/v1/models").status_code, 503)

    def test_config(self):
        for kwargs in [
            dict(artifact_dir="../"),
            dict(port=0),
            dict(host="0.0.0.0"),
            dict(origins=["*"]),
            dict(enabled=["Global", "Global"]),
        ]:
            with self.assertRaises(ValidationError):
                Settings(**kwargs)


class API(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app(
            Settings(
                enabled=MODELS,
                max_bytes=8192,
                max_batch=10,
                max_assets=2,
                queue_seconds=0.2,
                log_level="ERROR",
            )
        )
        cls.c = TestClient(cls.app).__enter__()
        cls.p = cls.app.state.service.streams.pipeline

    @classmethod
    def tearDownClass(cls):
        cls.c.__exit__(None, None, None)

    def setUp(self):
        self.p.state = {}
        self.p.generation = 0

    def test_docs_catalog(self):
        self.assertEqual(self.c.get("/ready").json()["enabled_count"], 3)
        self.assertEqual(self.c.get("/docs").status_code, 200)
        self.assertIn(URL, self.c.get("/openapi.json").json()["paths"])
        r = self.c.get("/api/v1/models")
        self.assertEqual([m["model_id"] for m in r.json()], MODELS)
        self.assertNotIn(".joblib", r.text)
        self.assertEqual(
            self.c.get("/api/v1/models/Global").json()["threshold"],
            self.p.rows["Global"]["threshold"],
        )
        self.assertEqual(self.c.get("/api/v1/models/unknown").status_code, 404)
        self.assertNotIn(
            "access-control-allow-origin",
            self.c.get("/health", headers={"Origin": "https://example.org"}).headers,
        )

    def test_contract(self):
        r = rows()[0]
        for bad in [
            dict(r, version=True),
            dict(r, COMP=True),
            dict(r, asset=" "),
            dict(r, TP2="1"),
            dict(r, LPS=2),
            dict(r, timestamp="NaT"),
            dict(r, arrival=None),
            dict(r, segment_id=False),
            dict(r, label="hidden"),
            {k: v for k, v in r.items() if k != "TP2"},
        ]:
            out = self.c.post(URL, json=bad)
            self.assertEqual(out.status_code, 422, bad)
            self.assertEqual(out.headers["x-request-id"], out.json()["request_id"])
            self.assertNotIn("hidden", out.text)
        for v in [float("inf"), float("nan")]:
            self.assertEqual(
                self.c.post(
                    URL,
                    content=json.dumps(dict(r, TP2=v)),
                    headers={"Content-Type": "application/json"},
                ).status_code,
                422,
            )
        self.assertFalse(self.p.state)

    def test_parity(self):
        fixture = rows()
        expected = core.Pipeline(MODELS, True).batch(fixture)
        r = self.c.post(URL + "/batch?explain=true", json=fixture)
        self.assertEqual(r.status_code, 200, r.text[:120])

        def remove_timing(o):
            o.pop("batch_ms")
            for d in (o["anomaly"] | o["ranking"]).values():
                d["explanation"].pop("runtime_ms", None)
            return o

        self.assertEqual(
            list(map(remove_timing, r.json())), list(map(remove_timing, expected))
        )
        self.assertFalse(r.json()[5]["ranking"][MODELS[-1]]["available"])
        self.assertTrue(r.json()[6]["ranking"][MODELS[-1]]["available"])

    def test_missing(self):
        o = self.c.post(URL, json=dict(rows()[0], TP2=None)).json()
        self.assertIsNone(o["anomaly"]["Global"]["alert"]["active"])
        self.assertIsNone(o["anomaly"]["Global"]["score"])
        core.encode(o)

    def test_order_atomic(self):
        a = rows()
        self.c.post(URL, json=a[1])
        for v in [a[1], a[0]]:
            self.assertEqual(
                self.c.post(URL + "/batch", json=[rows("B")[0], v]).status_code, 409
            )
        self.assertNotIn("B", self.p.state)
        self.assertEqual(
            self.c.post(URL + "/batch", json=[a[2], a[2]]).status_code, 409
        )
        self.assertEqual(self.c.post(URL, json=a[2]).status_code, 200)

    def test_concurrent(self):
        with ThreadPoolExecutor(4) as pool:
            codes = list(
                pool.map(
                    lambda _: self.c.post(URL, json=rows()[0]).status_code, range(4)
                )
            )
        self.assertEqual(sorted(codes), [200, 409, 409, 409])

    def test_isolation(self):
        data = [
            r for a, b in zip(rows()[:4], rows("B")[:4]) for r in [dict(a, TP2=20.0), b]
        ]
        a, b = self.c.post(URL + "/batch?explain=true", json=data).json()[-2:]
        self.assertTrue(a["anomaly"]["Global"]["alert"]["active"])
        self.assertFalse(b["anomaly"]["Global"]["alert"]["active"])
        self.assertEqual(
            a["anomaly"]["Global"]["explanation"]["dominant_sensors"], ["TP2"]
        )

    def test_equality(self):
        with patch.object(
            self.p.engines["Global"],
            "score_batch",
            return_value=[{"score": self.p.rows["Global"]["threshold"]}],
        ):
            d = self.c.post(URL, json=rows()[0]).json()["anomaly"]["Global"]
            self.assertFalse(d["alert"]["raw"])
            self.assertEqual(d["margin"], 0)

    def test_attribution_failure(self):
        with patch.object(
            self.p.models["Global"], "batch", side_effect=RuntimeError("private/path")
        ):
            r = self.c.post(URL + "?explain=true", json=rows()[0])
            self.assertNotIn("private", r.text)
            d = r.json()["anomaly"]["Global"]
            self.assertTrue(d["available"])
            self.assertFalse(d["explanation"]["explanation_available"])

    def test_internal(self):
        with patch.object(core.Pipeline, "batch", side_effect=RuntimeError("private")):
            r = self.c.post(URL, json=rows()[0])
            self.assertEqual(r.status_code, 500)
            self.assertNotIn("private", r.text)

    def test_limits(self):
        self.assertEqual(self.c.post(URL + "/batch", json=[]).status_code, 422)
        self.assertEqual(self.c.post(URL + "/batch", json=rows() * 2).status_code, 413)
        self.assertEqual(self.c.post(URL, json={"x": "x" * 9000}).status_code, 413)
        self.assertEqual(self.c.post(URL, content="{}").status_code, 415)
        self.assertEqual(
            self.c.post(URL + "/batch", json=[rows(k)[0] for k in "ABC"]).status_code,
            429,
        )
        with self.app.state.service.streams.lock:
            self.assertEqual(self.c.post(URL, json=rows()[0]).status_code, 503)
        self.assertFalse(self.p.state)
