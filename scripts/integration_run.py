"""Synthetic-only evidence. Run as a module from the project root."""

import sys, platform, inspect, importlib.metadata as packages, psutil
from pathlib import Path
from time import perf_counter as clock
from tempfile import TemporaryDirectory
import json, numpy as np, pandas as pd
from src import (
    integrated_inference as api,
    anomaly_alerts,
    anomaly_validation,
    evaluate,
)

OUT = Path("reports/integrated_inference/v1")
LR = [f"LR-B-F1-{h}h-B" for h in (1, 6, 12, 24)]
DEMO = ["Global", "State", "IF-C", "PCA-C"] + LR


def write(name, obj):
    (OUT / (name + ".json")).write_text(
        json.dumps(obj, indent=2, allow_nan=False) + "\n"
    )


def guard(event, args):
    if event == "open" and isinstance(args[0], (str, Path)):
        p = Path(args[0]).resolve()
        if p.is_relative_to(api.ex.ROOT / "data") or "heldout_evaluation" in p.parts:
            raise PermissionError(p)


def inventory():
    rows = api.registry()
    write("registry", dict(version=1, models=rows, enabled_by_default=[], missing=[]))
    write(
        "telemetry",
        dict(
            version=1,
            required=api.FIELDS,
            optional=["arrival"],
            units=api.UNITS,
            analog=api.A,
            digital=api.D,
        ),
    )
    funcs = [
        api.fi.load_model,
        api.fi.Frozen.score_batch,
        api.ex.Explainer.batch,
        api.AnomalyInferenceEngine.score_batch,
        anomaly_alerts.AlertStream.update,
        anomaly_validation.project,
        evaluate.evaluate_alerts,
        api.ar.load,
    ]
    write(
        "environment",
        dict(
            python=sys.version,
            platform=platform.platform(),
            cpu=platform.processor(),
            logical=psutil.cpu_count(),
            ram=psutil.virtual_memory().total,
            packages={
                d.metadata["Name"]: d.version
                for d in packages.distributions()
                if d.metadata["Name"]
            },
            interfaces={
                f.__module__ + "." + f.__qualname__: str(inspect.signature(f))
                for f in funcs
            },
        ),
    )
    return rows


def scores(o):
    return o["anomaly"] | o["ranking"]


def coverage(rows, stream):
    # Exercise the complete explicit research inventory on the same final two rows.
    pipeline = api.Pipeline(list(rows))
    pipeline.batch(stream[:-2])
    pipeline.explain = True
    observed = pipeline.batch(stream[-2:])
    evidence = []
    history = {}
    vectors = [api.features(history, r)[0] for r in stream]
    for k, r in rows.items():
        m = pipeline.models[k]
        frame = pd.DataFrame(vectors)[m.names].iloc[-2:]
        expected = np.array([scores(o)[k]["score"] for o in observed])
        if m.f in api.fi.FAMILIES:
            raw = pd.DataFrame(stream).rename(columns={"asset": "stream_id"})[
                api.fi.FIELDS
            ]
            raw.timestamp = pd.to_datetime(raw.timestamp)
            records, features = m.wrapper._run(
                raw.itertuples(index=False, name=None), api.fi.StreamState()
            )
            np.testing.assert_allclose(features[-2:], frame, rtol=0, atol=1e-12)
            actual = [o["score"] for o in records[-2:]]
        elif k in api.ar.IDS:
            actual = [
                o["score"]
                for o in api.AnomalyInferenceEngine(k).score_batch(
                    frame.assign(
                        timestamp=pd.to_datetime([s["timestamp"] for s in stream[-2:]]),
                        segment_id=0,
                    )
                )
            ]
        elif m.f == "State":
            actual = m.conditional(frame)[0].anomaly_score.values
        elif m.f == "IF":
            actual = -m.m.score_samples(frame.astype("float32"))
        else:
            actual = api.ex.pca.details(m.m, frame)["mse"]
        err = float(np.max(np.abs(expected - actual)))
        assert err <= r["tolerance"], (k, err)
        d = [scores(o)[k]["explanation"] for o in observed]
        assert all(o["explanation_available"] for o in d), (
            k,
            d[0]["unavailable_reason"],
        )
        evidence.append(
            dict(
                model=k,
                error=err,
                method=r["method"],
                tolerance=r["tolerance"],
                rows=len(d),
            )
        )
        del m
        if len(evidence) % 8 == 0:
            print("verified", len(evidence), flush=True)
    write("coverage", evidence)


def simulation(stream):
    p = api.Pipeline(DEMO)
    events = list(api.scenarios())
    write("synthetic", events)
    seq = []
    reject = []
    sizes = []
    for o in api.replay(p, events):
        if "rejected" in o:
            reject.append(o)
            continue
        seq.append(o)
        sizes.append(len(api.encode(p.state).encode()))
    assert len(reject) == 2
    last = {}
    accepted = []
    for s in events:
        if s["timestamp"] > last.get(s["asset"], ""):
            accepted.append(s)
            last[s["asset"]] = s["timestamp"]
    assert [s["timestamp"] for s in accepted] == [s["timestamp"] for s in seq]
    write("rejections", reject)
    write("sequential", seq)
    p = api.Pipeline(DEMO, True)
    batch = p.batch(accepted)
    write("examples", [batch[i] for i in [0, 86, 96]])
    errors = []
    for i, (b, s) in enumerate(zip(batch, seq, strict=True)):
        for k, d in scores(b).items():
            q = scores(s)[k]
            assert q["alert"] == d["alert"] and q["available"] == d["available"]
            if d["available"]:
                assert d["explanation"]["explanation_available"], (k, d["explanation"])
                err = abs(d["score"] - q["score"])
                assert err <= p.rows[k]["tolerance"]
                errors.append(dict(index=i, model=k, error=err))
    write("parity", errors)
    p = api.Pipeline(DEMO)
    split = 88
    p.batch(accepted[:split])
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "state.json"
        trusted = p.save(path)
        p = api.Pipeline(DEMO)
        p.restore(path, trusted)
        resumed = [p.step(r) for r in accepted[split:]]
    for a, b in zip(seq[split:], resumed, strict=True):
        assert {k: v for k, v in a.items() if k != "batch_ms"} == {
            k: v for k, v in b.items() if k != "batch_ms"
        }
    write(
        "recovery",
        dict(
            split=split,
            sizes=sizes,
            global_scores=[o["anomaly"]["Global"]["score"] for o in resumed],
            equal=len(resumed),
        ),
    )


def benchmark():
    results = []
    for explain in [False, True]:
        start = clock()
        p = api.Pipeline(["Global", "LR-B-F1-1h-B"], explain)
        init = clock() - start
        for n in (1, 8, 32):
            for rep in range(4):
                source = next(api.scenarios())

                def row(j):
                    return dict(
                        source,
                        timestamp=(
                            pd.Timestamp("2026-01-01") + pd.Timedelta(seconds=10 * j)
                        ).isoformat(),
                        TP2=float(j % 5),
                    )

                p.state = {}
                if n != 1 or rep:
                    p.batch([row(j) for j in range(7)])
                workload = [row(j + 7) for j in range(96 if rep else n)]
                for i in range(0, len(workload), n):
                    start = clock()
                    p.batch(workload[i : i + n])
                    wall = clock() - start
                    results.append(
                        dict(
                            explain=explain,
                            batch=n,
                            rep=rep,
                            init_s=init,
                            wall_ms=wall * 1000,
                            rss=psutil.Process().memory_info().rss,
                            state_bytes=len(api.encode(p.state).encode()),
                            **{k + "_ms": 1000 * v for k, v in p.times.items()},
                        )
                    )
    df = pd.DataFrame(results)
    df.to_csv(OUT / "latency.csv", index=False)
    summary = []
    for (ex, n), g in df[df.rep > 0].groupby(["explain", "batch"]):
        summary.append(
            dict(
                explain=bool(ex),
                batch=int(n),
                calls=len(g),
                rows=int(n * len(g)),
                rows_s=float(n * len(g) * 1000 / g.wall_ms.sum()),
                peak_rss=int(g.rss.max()),
                median_ms=g.wall_ms.median(),
                p95_ms=g.wall_ms.quantile(0.95),
                p99_ms=g.wall_ms.quantile(0.99),
                **{
                    k: g[k].median()
                    for k in [
                        "features_ms",
                        "inference_ms",
                        "explanation_ms",
                        "assembly_ms",
                    ]
                },
            )
        )
    write("performance", summary)


if __name__ == "__main__":
    sys.addaudithook(guard)
    rows = inventory()
    stream = list(api.scenarios())[:92:2]
    for stage in sys.argv[1:] or ["coverage", "simulation", "benchmark"]:
        if stage == "coverage":
            coverage(rows, stream)
        if stage == "simulation":
            simulation(stream)
        if stage == "benchmark":
            benchmark()
