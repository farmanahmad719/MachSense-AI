"""Single-writer, synthetic research replay over frozen adapters."""

import json, math, os, tempfile, time
from pathlib import Path
from copy import deepcopy
from time import perf_counter as clock
import numpy as np
import pandas as pd
from . import anomaly_registry as ar, explainability as ex, failure_inference as fi
from .anomaly_inference import AnomalyInferenceEngine

A, D = ex.state.ANALOG, ex.state.DIGITAL
FIELDS = ["version", "asset", "timestamp", "segment_id"] + A + D
UNITS = dict(zip(A + D, ["bar"] * 4 + ["degC", "A"] + ["binary"] * 6))
BG = "fe31429b71a2664cc3349b92980c97b79f47eb32132a308ca8f17e49bf4989df"


def encode(obj):
    return json.dumps(obj, allow_nan=False, sort_keys=True, separators=(",", ":"))


def digest(obj):
    return ex.sha(encode(obj).encode())


def registry():
    if not __debug__:
        raise RuntimeError("Frozen checks require assertions")
    ar.registry()
    rows = ex.registry()
    for k, r in rows.items():
        sup = r["kind"] in fi.FAMILIES
        if sup:
            fi.runtime(r["runtime"])
            thresholds = json.loads(
                fi.checked(
                    ex.ROOT / r["threshold_registry"], r["threshold_registry_sha256"]
                )
            )
            if thresholds["rows"][k]["threshold"] != r["threshold"]:
                raise ValueError(k)
        else:
            ar.runtime(r["runtime"])
            fi.checked(ex.ROOT / r["configuration"], r["configuration_sha256"])
            r["evaluation_window_hours"] = r.pop("horizon_hours")
            r["role"] = (
                "reference"
                if k == "Global"
                else "provisional challenger" if k in ar.IDS else "research candidate"
            )
        r.update(
            available=True,
            adapter="Notebook 08",
            threshold_role="primary",
            budget_role="diagnostic only" if not sup else None,
            history=(
                "300s, 24 valid in trailing 300s, 5 in 60s, EMA30, lag6"
                if k.endswith("-C")
                else "7 observations" if r.get("feature_set") == "B" else "current"
            ),
            schema_digest=r["feature_hash"],
        )
    return rows


def stamp(s):
    if type(s) != str:
        raise ValueError("ISO timestamp")
    t = pd.Timestamp(s)
    if pd.isna(t) or t.tz or t.isoformat() != s:
        raise ValueError("canonical naive ISO timestamp")
    return t


def validate(row):
    if (
        set(row) - {"arrival"} != set(FIELDS)
        or type(row["version"]) != int
        or row["version"] != 1
    ):
        raise ValueError("contract")
    if (
        type(row["asset"]) != str
        or not row["asset"].strip()
        or type(row["segment_id"]) != int
    ):
        raise ValueError("identity")
    if "arrival" in row:
        stamp(row["arrival"])
    for n in A + D:
        v = row[n]
        if v is not None and (
            type(v) not in (float, int)
            or not math.isfinite(v)
            or (n in D and v not in [0, 1])
        ):
            raise ValueError(n)
    return stamp(row["timestamp"])


def features(h, row, temporal=True):
    t = validate(row)
    reset = "start"
    if h:
        gap = (t - stamp(h["last"])).value / 1e9
        if gap <= 0:
            raise ValueError("duplicate or out of order")
        reset = (
            "segment"
            if row["segment_id"] != h["segment"]
            else "gap" if gap > 20 else None
        )
    if reset:
        h.update(start=row["timestamp"], samples=[], ema={})
    h.update(last=row["timestamp"], segment=row["segment_id"])
    x = {s: float(row[s]) if row[s] is not None else np.nan for s in A + D}
    if not temporal:
        return x, reset
    samples = h["samples"]
    samples.append([t.value, [row[s] for s in A]])
    while len(samples) > 7 and samples[0][0] < t.value - 300_000_000_000:
        samples.pop(0)
    if len(samples) > 10000:
        raise ValueError("history capacity")
    a = np.array([s[1] for s in samples], float)
    age = (t - stamp(h["start"])).total_seconds()
    seconds = (t.value - np.array([s[0] for s in samples])) / 1e9
    for i, n in enumerate(A):
        v = x[n]
        mean, count, w = h["ema"].get(n, [None, 0, 1.0])
        w *= 29 / 31
        if np.isfinite(v):
            mean = (
                v
                if mean is None or mean == v
                else (w * mean + 2 / 31 * v) / (w + 2 / 31)
            )
            w = 1.0
            count += 1
        h["ema"][n] = [mean, count, w]
        lag = a[-7, i] if len(a) >= 7 else np.nan
        b = a[(seconds < 300) & np.isfinite(a[:, i]), i]
        # Notebook 04 robust statistics exclude the current reading.
        prior = a[(seconds > 0) & (seconds <= 300) & np.isfinite(a[:, i]), i]
        c = a[(seconds < 60) & np.isfinite(a[:, i]), i]
        good = age >= 300 and len(b) >= 24
        for suffix, value in dict(
            lag_6=lag,
            change_6=v - float(np.float32(lag)),
            rolling_mean_1min=c.mean() if age >= 60 and len(c) >= 5 else np.nan,
            rolling_std_5min=b.std(ddof=1) if good else np.nan,
            ema_deviation_30=v - mean if count >= 30 else np.nan,
            median_deviation_5min=(
                v - float(np.float32(np.median(prior)))
                if age >= 300 and len(prior) >= 24
                else np.nan
            ),
        ).items():
            x[n + "_" + suffix] = float(np.float32(value))
        if n in ("TP2", "Motor_current"):
            x[n + "_prior6"] = lag
            x[n + "_mean7"] = a[-7:, i].mean() if len(a) >= 7 else np.nan
            x[n + "_delta6"] = v - lag
    return x, reset


def alert(state, t, score, threshold, reset):
    old = state.get("activation")
    h = fi.History(episodes=state.get("episodes", 0))
    for name in ["start", "activation"]:
        if state.get(name):
            setattr(h, name, stamp(state[name]))
    raw = fi.decision(score, threshold)
    status, active, elapsed = fi.advance(h, t, raw, reset)
    state.update(
        start=h.start.isoformat() if h.start is not None else None,
        activation=h.activation.isoformat() if active else None,
        episodes=h.episodes,
    )
    return dict(
        raw=raw,
        active=active,
        status=status,
        elapsed=elapsed,
        activation=state["activation"],
        episode_id=h.episodes if active else None,
        ended_episode=h.episodes if old and not active else None,
        reset=reset
        or ("unavailable" if raw is None else "non_exceedance" if not raw else None),
    )


def background(names):
    from scripts.xai_review import reference

    info = json.loads(
        fi.checked(ex.R / "explainable_ai/v1/background_registry.json", BG)
    )["model_ready0"]
    frame = pd.read_csv(
        ex.ROOT / "models/explainable_ai/v1/model_ready.csv",
        index_col=0,
        float_precision="round_trip",
    ).iloc[:32]
    if ex.sha(frame.to_csv().encode()) != info["digest"]:
        raise ValueError("background")
    return dict(ref=reference(frame[names]), reference_id="model_ready0 median")


class Pipeline:
    def __init__(self, enabled, explain=False):
        if not enabled or len(set(enabled)) != len(enabled):
            raise ValueError("explicit unique models")
        rows = registry()
        self.rows = {k: rows[k] for k in enabled}
        self.identity = digest([1, FIELDS, UNITS, BG, self.rows])
        self.models = {k: ex.Explainer(k) for k in enabled}
        self.engines = {k: AnomalyInferenceEngine(k) for k in enabled if k in ar.IDS}
        self.temporal = any(r["history"] != "current" for r in self.rows.values())
        self.explain = explain
        self.state = {}
        self.refs = {}
        self.generation = 0

    def step(self, row):
        return self.batch([row])[0]

    def batch(self, rows):
        start = clock()
        work = deepcopy(self.state)
        vectors = []
        out = []
        for row in rows:
            asset = row["asset"]
            h = work.setdefault(asset, {})
            x, reset = features(h, row, self.temporal)
            vectors.append(x)
            missing = [n for n in A + D if row[n] is None]
            out.append(
                dict(
                    version=1,
                    identity=self.identity,
                    asset=asset,
                    timestamp=row["timestamp"],
                    segment_id=row["segment_id"],
                    reset=reset,
                    missing=missing,
                    quality="partial" if missing else "complete",
                    anomaly={},
                    ranking={},
                    limitations="Synthetic research only. Uncalibrated rankings. No causal or field validation.",
                )
            )
        if not out:
            raise ValueError("empty batch")
        frame = pd.DataFrame(vectors)
        prep = clock() - start
        attribution = inference = 0.0
        for k, m in self.models.items():
            r = self.rows[k]
            sup = m.f in fi.FAMILIES
            x = frame[m.names]
            valid = np.isfinite(x[A] if k == "State" else x).all(axis=1)
            z = x[valid].copy()
            scores = {}
            fallback = {}
            details = {}
            if len(z):
                scoring = clock()
                if k in self.engines:
                    records = self.engines[k].score_batch(
                        z.assign(
                            timestamp=[stamp(out[i]["timestamp"]) for i in z.index],
                            segment_id=[out[i]["segment_id"] for i in z.index],
                        )
                    )
                    scores = dict(zip(z.index, [v["score"] for v in records]))
                elif k == "State":
                    result = m.conditional(z)[0]
                    scores = result.anomaly_score.to_dict()
                    fallback = result[
                        ["fallback_used", "fallback_sensor_count", "fallback_reason"]
                    ].to_dict("index")
                else:
                    scores = dict(zip(z.index, map(float, m.score(z))))
                inference += clock() - scoring
                if self.explain:
                    before = clock()
                    try:
                        if m.f == "IF" and k not in self.refs:
                            self.refs[k] = background(m.names)
                        keyed = z.copy()
                        keys = [
                            encode(
                                [
                                    out[i][n]
                                    for n in ("asset", "segment_id", "timestamp")
                                ]
                            )
                            for i in z.index
                        ]
                        keyed.index = keys
                        for i, d in zip(
                            z.index, m.batch(keyed, **self.refs.get(k, {})), strict=True
                        ):
                            if (
                                d["model_id"],
                                d["model_version"],
                                d["feature_schema_hash"],
                                d["timestamp"],
                                d["model_artifact_hash"],
                            ) != (
                                k,
                                r["model_version"],
                                r["feature_hash"],
                                keyed.index[z.index.get_loc(i)],
                                next(iter(r["artifacts"].values())),
                            ):
                                raise ValueError("identity")
                            if (
                                d["explanation_available"]
                                and abs(d["score"] - scores[i]) > r["tolerance"]
                            ):
                                raise ValueError("score alignment")
                            d.update(
                                asset=out[i]["asset"],
                                segment_id=out[i]["segment_id"],
                                timestamp=out[i]["timestamp"],
                            )
                            encode(d)
                            details[i] = d
                    except Exception as err:
                        details = {
                            i: dict(
                                explanation_available=False, unavailable_reason=str(err)
                            )
                            for i in z.index
                        }
                    attribution += clock() - before
            for i, o in enumerate(out):
                s = scores.get(i)
                state = work[o["asset"]].setdefault("alerts", {}).setdefault(k, {})
                reason = (
                    None
                    if s is not None
                    else (
                        "missing_sensor"
                        if set(m.names) & set(o["missing"])
                        else "warmup_or_missing_history"
                    )
                )
                o["ranking" if sup else "anomaly"][k] = dict(
                    model_id=k,
                    version=r["model_version"],
                    schema=r["feature_hash"],
                    timestamp=o["timestamp"],
                    horizon_hours=r.get("horizon_hours"),
                    score_type=r["score_space"],
                    score=s,
                    threshold=r["threshold"],
                    margin=s - r["threshold"] if s is not None else None,
                    available=s is not None,
                    reason=reason,
                    fallback=fallback.get(i),
                    alert=alert(
                        state, stamp(o["timestamp"]), s, r["threshold"], o["reset"]
                    ),
                    explanation=details.get(
                        i,
                        dict(
                            explanation_available=False,
                            unavailable_reason=reason or "disabled",
                        ),
                    ),
                )
                record = o["ranking" if sup else "anomaly"][k]
                record["quality_flags"] = o["missing"]
                record["explanation"]["alert_active"] = record["alert"]["active"]
        elapsed = clock() - start
        self.times = dict(
            features=prep,
            inference=inference,
            assembly=elapsed - prep - attribution - inference,
            explanation=attribution,
            total=elapsed,
        )
        for o in out:
            o["batch_ms"] = elapsed * 1000
        encode(out)
        self.state = work
        self.generation += len(rows)
        return out

    def save(self, path):
        payload = dict(
            version=1,
            identity=self.identity,
            generation=self.generation,
            state=self.state,
        )
        with tempfile.NamedTemporaryFile("w", dir=Path(path).parent, delete=False) as f:
            f.write(encode(dict(payload=payload, sha256=digest(payload))))
            f.flush()
            os.fsync(f.fileno())
        os.replace(f.name, path)
        return digest(payload)

    def restore(self, path, trusted_digest):
        doc = json.loads(Path(path).read_bytes())
        p = doc["payload"]
        if (
            digest(p) != trusted_digest
            or doc["sha256"] != trusted_digest
            or p["version"] != 1
            or p["identity"] != self.identity
            or type(p["generation"]) is not int
            or p["generation"] < self.generation
            or not self.state.keys() <= p["state"].keys()
        ):
            raise ValueError("stale or incompatible checkpoint")
        for asset, h in p["state"].items():
            if (
                not asset.strip()
                or stamp(h["last"]) < stamp(h["start"])
                or set(h["alerts"]) != set(self.rows)
                or len(h["samples"]) > 10000
            ):
                raise ValueError("invalid state")
            start, last = stamp(h["start"]), stamp(h["last"])
            if type(h["segment"]) is not int or set(h["ema"]) != (
                set(A) if self.temporal else set()
            ):
                raise ValueError("invalid history schema")
            previous = None
            for ns, values in h["samples"]:
                if (
                    type(ns) is not int
                    or not start.value <= ns <= last.value
                    or previous is not None
                    and not 0 < ns - previous <= 20_000_000_000
                    or len(values) != len(A)
                    or any(
                        v is not None and type(v) not in (int, float) for v in values
                    )
                ):
                    raise ValueError("invalid sample")
                previous = ns
            if previous != (last.value if self.temporal else None):
                raise ValueError("history timestamp")
            for mean, count, weight in h["ema"].values():
                if (
                    type(count) is not int
                    or count < 0
                    or (count == 0) != (mean is None)
                    or not 0 <= weight <= 1
                ):
                    raise ValueError("invalid EMA")
            for run in h["alerts"].values():
                if type(run["episodes"]) is not int or run["episodes"] < 0:
                    raise ValueError("episode count")
                if (
                    run["start"] is not None
                    and not start <= stamp(run["start"]) <= last
                ):
                    raise ValueError("run timestamp")
                if run["activation"] is not None and (
                    not run["episodes"]
                    or not stamp(run["start"]) + pd.Timedelta(seconds=30)
                    <= stamp(run["activation"])
                    <= last
                ):
                    raise ValueError("activation timestamp")
            if asset in self.state and stamp(h["last"]) < stamp(
                self.state[asset]["last"]
            ):
                raise ValueError("stale asset")
        self.state = p["state"]
        self.generation = p["generation"]


def scenarios():
    for i in range(64):
        for asset in ["A", "B"]:
            t = pd.Timestamp("2026-01-01") + pd.Timedelta(
                seconds=10 * i + (40 if i >= 52 else 0)
            )
            r = dict(
                version=1,
                asset=asset,
                timestamp=t.isoformat(),
                segment_id=int(i >= 59),
                **dict(zip(A + D, [1.0, 8.0, 0.0, 9.0, 60.0, 2.0, 1, 0, 1, 1, 0, 1])),
            )
            if asset == "A":
                if 30 <= i < 36:
                    r["TP2"] += i - 30
                if i == 37 or 40 <= i <= 46:
                    r["TP2"] = 20.0
                if i == 48:
                    r["TP2"] = None
                if i >= 49:
                    r["COMP"] = 0
            yield r
            if asset == "A" and i in (54, 55):
                yield dict(
                    r,
                    timestamp=(
                        t - pd.Timedelta(seconds=0 if i == 54 else 15)
                    ).isoformat(),
                )


def replay(pipeline, rows, speed=0):
    previous = None
    for r in rows:
        t = stamp(r.get("arrival", r["timestamp"]))
        if speed and previous:
            time.sleep(max(0, (t - previous).total_seconds() / speed))
        previous = t
        try:
            yield pipeline.step(r)
        except ValueError as err:
            if str(err) != "duplicate or out of order":
                raise
            yield dict(rejected=str(err), asset=r["asset"], timestamp=r["timestamp"])
