"""Retained synthetic benchmark, matched single-worker HTTP test clients."""

import sys, json, uuid, platform
from pathlib import Path
from time import perf_counter
from importlib.metadata import version
from scripts.backend_tests import guard
from fastapi.testclient import TestClient
from api.main import Settings, create_app
from sqlalchemy import text, event
from src.integrated_inference import scenarios, stamp
import numpy as np

OUT = Path("reports/database/v1")


def summary(values):
    return dict(
        samples=len(values),
        median_ms=float(np.median(values)),
        p95_ms=float(np.percentile(values, 95)),
        raw_ms=values,
    )


def measure():
    models = ["Global", "LR-B-F1-1h-B"]
    report = dict(
        python=sys.version,
        platform=platform.platform(),
        processor=platform.processor(),
        models=models,
        packages={
            n: version(n) for n in ("SQLAlchemy", "pyodbc", "alembic", "fastapi")
        },
        workloads={},
    )
    start = next(scenarios())
    prefix = "synthetic-bench-" + uuid.uuid4().hex[:8]
    inserts = []
    for enabled in (False, True):
        with TestClient(
            create_app(
                Settings(
                    sql_enabled=enabled,
                    enabled=models,
                    max_assets=512,
                    log_level="ERROR",
                )
            )
        ) as client:
            client.get("/ready").raise_for_status()
            if enabled:
                db = client.app.state.db

                @event.listens_for(db.engine, "before_cursor_execute")
                def before(conn, cursor, statement, parameters, context, many):
                    context.start = perf_counter()

                @event.listens_for(db.engine, "after_cursor_execute")
                def after(conn, cursor, statement, parameters, context, many):
                    if statement.startswith("INSERT dbo.telemetry "):
                        inserts.append((perf_counter() - context.start) * 1000)

            for size in (1, 8):
                asset = prefix + "-" + str(size)
                if enabled:
                    client.post(
                        "/api/v1/assets",
                        json=dict(
                            asset_id=asset,
                            asset_name=asset,
                            machine_type="synthetic benchmark",
                            synthetic=True,
                        ),
                    ).raise_for_status()
                import datetime as dt

                rows = [
                    dict(
                        start,
                        asset=asset,
                        timestamp=(
                            dt.datetime(2026, 1, 1) + dt.timedelta(seconds=i * 10)
                        ).isoformat(),
                        TP2=1.0 + i % 3,
                    )
                    for i in range(7 + size * 24)
                ]
                client.post("/api/v1/inference/batch", json=rows[:7]).raise_for_status()
                latencies = []
                for j in range(24):
                    payload = rows[7 + j * size : 7 + (j + 1) * size]
                    t = perf_counter()
                    r = client.post(
                        "/api/v1/inference" + ("/batch" if size > 1 else ""),
                        json=payload if size > 1 else payload[0],
                    ).raise_for_status()
                    latencies.append((perf_counter() - t) * 1000)
                key = ("sql" if enabled else "memory") + str(size)
                report["workloads"][key] = dict(
                    **summary(latencies), rows_s=24000 * size / sum(latencies)
                )
            if enabled:
                lookup = []
                api = []
                lo, hi = rows[100]["timestamp"], rows[108]["timestamp"]
                with db.session() as s:
                    report["server"] = dict(
                        s.execute(
                            text(
                                """SELECT CAST(SERVERPROPERTY('ProductVersion') AS varchar(32)) version,
     CAST(SERVERPROPERTY('InstanceName') AS varchar(32)) instance_name,CAST(CONNECTIONPROPERTY('auth_scheme') AS varchar(32)) auth_scheme"""
                            )
                        )
                        .mappings()
                        .one()
                    )
                    for i in range(30):
                        t = perf_counter()
                        values = s.execute(
                            text(
                                """SELECT observation_id,observed_ns FROM dbo.telemetry WITH (INDEX(uq_asset_time))
      WHERE asset_id=:a AND observed_ns>=:lo AND observed_ns<:hi ORDER BY observed_ns"""
                            ),
                            dict(a=asset, lo=stamp(lo).value, hi=stamp(hi).value),
                        ).all()
                        lookup.append((perf_counter() - t) * 1000)
                        assert len(values) == 8
                for i in range(30):
                    t = perf_counter()
                    r = client.get(
                        f"/api/v1/assets/{asset}/telemetry",
                        params={"start": lo, "end": hi},
                    ).raise_for_status()
                    api.append((perf_counter() - t) * 1000)
                    assert len(r.json()) == 8
                report.update(
                    indexed_query=summary(lookup),
                    api_query=summary(api),
                    telemetry_insert=summary(inserts),
                    asset_prefix=prefix,
                )
    assert len(inserts) == 230
    for n in ("1", "8"):
        w = report["workloads"]
        report["median_delta_ms_" + n] = (
            w["sql" + n]["median_ms"] - w["memory" + n]["median_ms"]
        )
    (OUT / "performance.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    print(prefix, len(inserts), "inserts verified")


if __name__ == "__main__":
    sys.addaudithook(guard)
    measure()
