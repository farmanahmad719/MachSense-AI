"""Explicit opt-in SQL Server tests. All new rows are marked synthetic and retained."""

import os, unittest, json, uuid
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from api.main import Settings, create_app
from api.repositories import sql
from scripts.database_setup import verify
from src import integrated_inference as core

BASE = "/api/v1"
POST = BASE + "/inference"
ASSETS = BASE + "/assets"
MODELS = ["Global", "LR-B-F1-1h-B"]
OUT = Path("reports/database/v1")


def config():
    return Settings(
        sql_enabled=True,
        enabled=MODELS,
        environment="test",
        log_level="ERROR",
        max_assets=512,
    )


def register(c, asset):
    r = c.post(
        ASSETS,
        json=dict(
            asset_id=asset,
            asset_name=asset,
            machine_type="synthetic fixture",
            synthetic=True,
            metadata={"source": "Notebook 09 synthetic"},
        ),
    )
    assert r.status_code == 201, r.text


@unittest.skipUnless(
    os.getenv("MACHSENSE_RUN_SQL_TESTS") == "1",
    "Requires explicit development database run",
)
class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prefix = "synthetic-" + uuid.uuid4().hex[:10]
        cls.client = TestClient(create_app(config())).__enter__()
        cls.db = cls.client.app.state.db
        cls.asset = cls.prefix + "-a"
        register(cls.client, cls.asset)
        cls.rows = [dict(r, asset=cls.asset) for r in list(core.scenarios())[:20:2]]

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def test_readiness_registry(self):
        self.assertEqual(self.client.get("/ready").status_code, 200)
        verify(self.db)
        with self.db.session() as s:
            self.assertEqual(
                s.execute(text("SELECT COUNT(*) FROM dbo.models")).scalar_one(), 104
            )

    def test_assets(self):
        self.assertIn(
            self.asset,
            [a["asset_id"] for a in self.client.get(ASSETS + "?limit=200").json()],
        )
        self.assertEqual(
            self.client.get(ASSETS + "/" + self.asset).json()["active"], True
        )
        self.assertEqual(
            self.client.post(
                ASSETS,
                json=dict(
                    asset_id=self.asset,
                    asset_name="synthetic",
                    machine_type="simulation",
                    synthetic=True,
                ),
            ).status_code,
            409,
        )
        self.assertEqual(self.client.get(ASSETS + "/x' OR '1'='1").status_code, 404)
        self.assertEqual(self.client.get(ASSETS + "?limit=201").status_code, 422)

    def test_concurrent(self):
        with ThreadPoolExecutor(4) as pool:
            codes = list(
                pool.map(
                    lambda _: self.client.post(POST, json=self.rows[0]).status_code,
                    range(4),
                )
            )
        self.assertEqual(sorted(codes), [200, 409, 409, 409])
        self.assertEqual(
            len(self.client.get(ASSETS + "/" + self.asset + "/predictions").json()), 2
        )

    def test_constraints(self):
        with self.db.engine.connect() as c:
            for query in [
                "INSERT dbo.models SELECT * FROM dbo.models WHERE model_id='Global'",
                "INSERT dbo.explanations(prediction_id,method,available,detail_json) VALUES (-1,'test',0,'{}')",
                "INSERT dbo.telemetry(asset_id,observed_ns,segment_id,version,quality,missing_json) VALUES (:a,0,0,1,'partial','[]'),(:a,0,0,1,'partial','[]')",
            ]:
                with self.assertRaises(IntegrityError):
                    with c.begin():
                        c.execute(text(query), dict(a=self.asset))

    def test_disconnect_rollback(self):
        a = self.prefix + "-rollback"
        register(self.client, a)
        row = dict(
            self.rows[0],
            asset=a,
            arrival="2026-01-01T00:00:10.000000001",
            timestamp="2026-01-01T00:00:00.000000001",
        )
        original = sql.persist

        def interrupted(s, *args):
            original(s, *args)
            s.connection().invalidate()
            s.execute(text("SELECT 1"))

        with patch.object(sql, "persist", interrupted):
            self.assertEqual(self.client.post(POST, json=row).status_code, 503)
        for kind in ("telemetry", "predictions", "alerts"):
            self.assertEqual(self.client.get(f"{ASSETS}/{a}/{kind}").json(), [])
        self.assertEqual(self.client.post(POST, json=row).status_code, 200)
        stored = self.client.get(f"{ASSETS}/{a}/telemetry").json()[0]
        self.assertEqual(stored["observed_ns"], sql.ns(row["timestamp"]))
        self.assertEqual(stored["arrival_ns"], sql.ns(row["arrival"]))

    def test_replay_restore(self):
        names = {k: self.prefix + "-stream-" + k for k in "AB"}
        for name in names.values():
            register(self.client, name)
        events = []
        last = {}
        reject = []
        for event in core.scenarios():
            r = dict(event, asset=names[event["asset"]])
            if r["timestamp"] <= last.get(r["asset"], ""):
                reject.append(r)
                continue
            events.append(r)
            last[r["asset"]] = r["timestamp"]
        ref = core.Pipeline(MODELS, True)
        expected = ref.batch(events)

        def submit(client, lo, hi):
            r = client.post(POST + "/batch?explain=true", json=events[lo:hi])
            self.assertEqual(r.status_code, 200, r.text[:150])
            return r.json()

        actual = submit(self.client, 0, 64) + submit(self.client, 64, 88)
        self.assertTrue(actual[86]["anomaly"]["Global"]["alert"]["active"])
        with TestClient(create_app(config())) as restarted:
            actual.extend(submit(restarted, 88, 128))
            for r in reject + [events[-1]]:
                self.assertEqual(restarted.post(POST, json=r).status_code, 409)
            self.assertEqual(
                restarted.post(
                    POST + "/batch",
                    json=[
                        dict(events[-1], timestamp="2026-01-02T00:00:00"),
                        events[-1],
                    ],
                ).status_code,
                409,
            )
        errors = []
        missing = 0
        for name in names.values():
            path = ASSETS + "/" + name
            telemetry = self.client.get(path + "/telemetry?limit=200").json()
            self.assertEqual(len(telemetry), 64)
            self.assertEqual(
                self.client.get(path + "/telemetry?limit=3&offset=2").json(),
                telemetry[2:5],
            )
            self.assertEqual(
                len(
                    self.client.get(
                        path + "/telemetry",
                        params={
                            "start": events[0]["timestamp"],
                            "end": events[6]["timestamp"],
                        },
                    ).json()
                ),
                3,
            )
            self.assertEqual(
                self.client.get(path + "/alerts?start=bad").status_code, 422
            )
            predictions = self.client.get(path + "/predictions?limit=200").json()
            self.assertEqual(len(predictions), 128)
            lookup = {(o["observed_ns"], o["model_id"]): o for o in predictions}
            for o, q in zip(expected, actual, strict=True):
                if o["asset"] != name:
                    continue
                for k, d in (o["anomaly"] | o["ranking"]).items():
                    value = lookup[sql.ns(o["timestamp"]), k]
                    self.assertEqual(d["alert"], value["alert"])
                    self.assertEqual(d["available"], value["available"])
                    self.assertEqual(
                        value["score"], (q["anomaly"] | q["ranking"])[k]["score"]
                    )
                    if d["available"]:
                        errors.append(abs(value["score"] - d["score"]))
                        self.assertLessEqual(errors[-1], ref.rows[k]["tolerance"])
                    else:
                        missing += 1
                        self.assertIsNone(value["score"])
            x = lookup[sql.ns(events[86]["timestamp"]), "Global"]
            detail = self.client.get(
                BASE + f"/predictions/{x['prediction_id']}/explanation"
            ).json()
            self.assertEqual(
                detail["detail"]["feature_contributions"],
                expected[86 if name == names["A"] else 87]["anomaly"]["Global"][
                    "explanation"
                ]["feature_contributions"],
            )
        episodes = self.client.get(f"{ASSETS}/{names['A']}/alerts").json()
        active = next(
            x
            for x in episodes
            if x["model_id"] == "Global"
            and x["activation_ns"] == sql.ns(events[86]["timestamp"])
        )
        self.assertEqual(active["closure_ns"], sql.ns(events[94]["timestamp"]))
        self.assertEqual(
            self.client.get(BASE + f"/alerts/{active['episode_id']}").json(), active
        )
        with self.db.session() as s:
            n = s.execute(
                text(
                    "SELECT COUNT(*) FROM dbo.explanations e JOIN dbo.predictions p ON p.prediction_id=e.prediction_id JOIN dbo.telemetry t ON t.observation_id=p.observation_id WHERE t.asset_id IN (:a,:b)"
                ),
                dict(a=names["A"], b=names["B"]),
            ).scalar_one()
            self.assertEqual(n, 256)
        (OUT / "replay.json").write_text(
            json.dumps(
                dict(
                    assets=names,
                    models=MODELS,
                    observations=len(actual),
                    predictions=256,
                    explanations=n,
                    available=len(errors),
                    unavailable=missing,
                    max_error=max(errors),
                    restarted_after=88,
                    restored=40,
                    rejected_order=len(reject),
                    episode=active,
                ),
                indent=2,
            )
        )
