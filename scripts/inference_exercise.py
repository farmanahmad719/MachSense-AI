"""Deterministic synthetic exercise. No development inputs."""

import json, hashlib, statistics, pickle, time, gc
import pandas as pd
import numpy as np
import psutil
from src.failure_inference import FIELDS, StreamState, load_model, registry, PACKAGE as OUT, ROOT
from scripts.forecast_features import features


def fixture():
    rows = []
    for i in range(36):
        t = pd.Timestamp("2001-01-01") + pd.Timedelta(
            seconds=10 * i + 10 * (i >= 8) + 11 * (i >= 24)
        )
        values = [float((i * (j + 2)) % 17) / 8 + j for j in range(6)]
        if i == 10:
            values[0] = None
        if i == 21:
            values[3] = np.inf
        rows.append([t, "synthetic-A", int(i >= 13), *values])
    return pd.DataFrame(rows, columns=FIELDS)


def checksum(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def signature(records):
    return [{k: v for k, v in r.items() if k != "score"} for r in records]


def compare(a, b):
    assert signature(a) == signature(b)
    values = lambda rows: np.array([r["score"] for r in rows if r["data_available"]])
    x, y = values(a), values(b)
    np.testing.assert_allclose(x, y, rtol=1e-12, atol=1e-12)
    return float(np.max(abs(x - y), initial=0))


def episodes(rows):
    result = {}
    for r in rows:
        if r["alert_active"]:
            key = (r["stream_id"], r["episode_id"])
            result[key] = (r["activation"], r["timestamp"])
    return list(result.values())


def exercise():
    d = fixture()
    rows = d.to_dict("records")
    reference = features(d)[0]
    schema = json.loads((OUT / "output_schema.json").read_bytes())
    serial = []
    parity = []
    chunks = []
    metrics = []
    runs = {}
    examples = []
    process = psutil.Process()
    clock = time.perf_counter_ns
    for index, (key, r) in enumerate(registry().items(), 1):
        begin = clock()
        model = load_model(key)
        load_ms = (clock() - begin) / 1e6
        begin = clock()
        state = StreamState()
        a, x = model._run(d.itertuples(index=False, name=None), state)
        first = (clock() - begin) / 1e6
        # Eligible feature values must match the original Step 5 implementation.
        ref = reference[r["features"]].to_numpy()
        np.testing.assert_array_equal(np.isfinite(ref).all(axis=1), np.isfinite(x).all(axis=1))
        ok = np.isfinite(x).all(axis=1)
        np.testing.assert_array_equal(x[ok], ref[ok])
        assert all(set(item) == set(schema["required"]) for item in a)
        begin = clock()
        stream = StreamState()
        b = [model.score_observation(row, stream) for row in rows]
        stream_ms = (clock() - begin) / 1e6
        single_error = compare(a, b)
        c = []
        vectors = []
        session = StreamState()
        for lo, hi in [(0, 2), (2, 7), (7, 8), (8, 15), (15, 19), (19, 25), (25, 29), (29, 36)]:
            out, v = model._run(d.iloc[lo:hi].itertuples(index=False, name=None), session)
            c.extend(out)
            vectors.extend(v)
        np.testing.assert_array_equal(x, vectors)
        chunk_error = compare(a, c)
        assert episodes(a) == episodes(b) == episodes(c)
        times = []
        single = []
        state = StreamState()
        model._run(d.iloc[-7:-1].itertuples(index=False, name=None), state)
        repeated = []
        for _ in range(3):
            begin = clock()
            repeat = model.score_batch(d)
            times.append((clock() - begin) / 1e6)
            repeated.append(compare(a, repeat))
            begin = clock()
            model.score_observation(rows[-1], state)
            single.append((clock() - begin) / 1e6)
            state = StreamState()
            model._run(d.iloc[-7:-1].itertuples(index=False, name=None), state)
        assert checksum(signature(a)) == checksum(signature(repeat))
        size = sum((ROOT / r[k]["path"]).stat().st_size for k in ["estimator", "scaler"] if r[k])
        serial.append(
            dict(
                id=key,
                family=r["family"],
                model_class=type(model.estimator).__name__,
                loaded=True,
                scaler=model.scaler is not None,
                verified=True,
                bytes=size,
            )
        )
        parity.append(
            dict(
                id=key,
                available=int(ok.sum()),
                abstained=int((~ok).sum()),
                step5_eligible_exact=True,
                max_single_error=single_error,
                max_chunk_error=chunk_error,
                max_repeat_error=max(repeated),
                exact_repeats=sum(v == 0 for v in repeated),
                repeat_digest=checksum(a),
            )
        )
        chunks.append(
            dict(
                id=key,
                rows=len(d),
                chunks=8,
                episodes=len(episodes(a)),
                features_exact=True,
                availability_equal=True,
                decisions_equal=True,
                resets_equal=True,
                activation_equal=True,
                episode_equal=True,
            )
        )
        runs[key] = dict(
            batch_sha256=checksum(a),
            repeat_sha256=checksum(repeat),
            state_sha256=checksum(signature(b)),
            episodes=episodes(a),
            eligible_features_sha256=hashlib.sha256(x[ok].tobytes()).hexdigest(),
        )
        median = statistics.median(times)
        metrics.append(
            dict(
                id=key,
                family=r["family"],
                feature_set=r["feature_set"],
                load_ms=load_ms,
                first_batch_ms=first,
                warm_batch_ms=median,
                warm_single_ms=statistics.median(single),
                stream_36_ms=stream_ms,
                rows_per_s=len(d) * 1000 / median,
                available_per_s=ok.sum() * 1000 / median,
                bytes=size,
                state_pickle_bytes=len(pickle.dumps(stream)),
                peak_working_set_bytes=getattr(process.memory_info(), "peak_wset", None),
            )
        )
        if key in ["LR-U-F1-1h-B", "RF-U-F2-1h-A", "XGB-B-F2-24h-B"]:
            examples.extend([a[0], a[7], a[10]])
        del model
        gc.collect()
        if index % 12 == 0:
            print(index, flush=True)
    for name, table in [
        ("serialization_verification", serial),
        ("synthetic_score_parity", parity),
        ("streaming_parity", chunks),
        ("computational_metrics", metrics),
    ]:
        pd.DataFrame(table).to_csv(OUT / (name + ".csv"), index=False)
    (OUT / "synthetic_replay.json").write_text(json.dumps(runs, indent=2))
    (OUT / "output_examples.json").write_text(json.dumps(examples, indent=2, allow_nan=False))


if __name__ == "__main__":
    exercise()
