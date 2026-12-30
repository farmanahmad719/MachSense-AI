"""Frozen, local research inference for ordered processed observations."""

import hashlib
import io
import json
import math
import platform
from dataclasses import dataclass, field
from datetime import datetime
from importlib.metadata import version
from numbers import Integral, Real
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "reports/failure_prediction/frozen_inference/v1"
PIN = "c33f358fcf93d07569a5a22d51f2d8428e92f0adec14aebadfa4bb2ace4e54e0"
RAW = ["TP2", "H1", "DV_pressure", "Reservoirs", "Oil_temperature", "Motor_current"]
FIELDS = ["timestamp", "stream_id", "segment_id"] + RAW
FAMILIES = {"LR": "logistic_regression", "RF": "random_forest", "XGB": "xgboost"}


def checked(path, sha):
    if path.resolve() != path or not path.is_relative_to(ROOT):
        raise ValueError("Untrusted location")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError("Digest mismatch: " + path.name)
    return data


def registry():
    package = json.loads(checked(PACKAGE / "package_manifest.json", PIN))
    files = {n: json.loads(checked(PACKAGE / n, h)) for n, h in package["files"].items()}
    rows = files["model_registry.json"]
    if len(rows) != 96:
        raise ValueError("Incomplete registry")
    return rows


def runtime(env):
    if (
        env["python"] != platform.python_version()
        or env["platform"] != platform.platform()
        or any(version(k) != v for k, v in env["packages"].items())
    ):
        raise ValueError("Runtime mismatch")


def location(row, ref, name):
    folder = ROOT / "models/failure_prediction" / FAMILIES[row["family"]] / "v1" / row["model_id"]
    path = ROOT / ref["path"]
    if (
        path.name != name
        or path.parent.parent != folder
        or path.parent.name not in ("attempt1", "attempt2")
        or path.resolve() != path
    ):
        raise ValueError("Unregistered path")
    return path


def decision(s, t):
    return None if s is None or not math.isfinite(s) else bool(float(s) > float(t))


@dataclass
class History:
    last: object = None
    segment: object = None
    samples: list = field(default_factory=list)
    start: object = None
    activation: object = None
    episodes: int = 0


class StreamState:
    """One caller-owned session. Never mutate a given session concurrently."""

    def __init__(self):
        self._items = {}

    def reset(self, model_id, stream_id):
        self._items.pop((model_id, stream_id), None)


def prepare(history, values, segment, t, temporal):
    if history.last is not None and t <= history.last:
        raise ValueError("Duplicate or out of order")
    reset = None
    if history.last is None:
        reset = "start"
    elif segment != history.segment:
        reset = "segment"
    elif t - history.last > pd.Timedelta(seconds=20):
        reset = "gap"
    if reset:
        history.samples.clear()
    history.last, history.segment = t, segment
    x = list(values)
    missing = not np.isfinite(x).all()
    reason = "missing_sensor" if missing else None
    if temporal:
        history.samples.append((x[0], x[5]))
        history.samples = history.samples[-7:]
        if len(history.samples) < 7:
            x.extend([np.nan] * 6)
            reason = reason or "warmup"
        else:
            for col in zip(*history.samples):
                x.extend([col[0], float(np.mean(col)), col[-1] - col[0]])
            if not np.isfinite(x).all():
                reason = reason or "missing_history"
    return x, reason, reset


def advance(h, t, raw, reset):
    if reset or not raw:
        h.start = h.activation = None
    if raw is None:
        return "unavailable", None, None
    if not raw:
        return "below_or_equal", False, 0.0
    if h.start is None:
        h.start = t
    elapsed = (t - h.start).value / 1e9
    if elapsed >= 30 and h.activation is None:
        h.activation = t
        h.episodes += 1
    active = h.activation is not None
    return ("active" if active else "pending"), active, elapsed


def measurement(v):
    if v is None or v is pd.NA:
        return np.nan
    if isinstance(v, bool) or not isinstance(v, Real):
        raise ValueError("Numeric processed measurements required")
    return float(v) if math.isfinite(v) else np.nan


def validate_row(row):
    ts, stream, seg, *values = row
    if not isinstance(ts, datetime) or pd.isna(ts) or ts.tzinfo is not None:
        raise ValueError("Naive datetime required")
    if (
        not isinstance(stream, str)
        or not stream.strip()
        or not isinstance(seg, Integral)
        or isinstance(seg, bool)
    ):
        raise ValueError("Invalid stream or segment")
    return pd.Timestamp(ts), stream, int(seg), [measurement(v) for v in values]


class Frozen:
    def __init__(self, row, estimator, scaler):
        self.row, self.estimator, self.scaler = row, estimator, scaler
        if (
            list(estimator.classes_) != [0, 1]
            or list(estimator.feature_names_in_) != row["features"]
        ):
            raise ValueError("Class orientation or schema")
        if scaler is not None and (
            not isinstance(scaler, StandardScaler)
            or list(scaler.feature_names_in_) != row["features"]
        ):
            raise ValueError("Scaler schema")

    def _predict(self, x):
        if self.row["family"] == "LR":
            return self.estimator.decision_function(self.scaler.transform(x))
        if self.row["family"] == "RF":
            if list(self.estimator.classes_) != [0, 1]:
                raise ValueError("RF orientation")
            return self.estimator.predict_proba(x)[:, 1]
        return self.estimator.predict(x, output_margin=True)

    def _run(self, rows, state):
        from copy import deepcopy

        r = self.row
        # Stage history and decisions separately. Reject a malformed batch atomically.
        work = {}
        vectors = []
        meta = []
        eligible = []
        for j, row in enumerate(rows):
            t, stream, seg, values = validate_row(row)
            key = (r["model_id"], stream)
            if key not in work:
                work[key] = deepcopy(state._items.get(key, History()))
            x, reason, reset = prepare(work[key], values, seg, t, r["feature_set"] == "B")
            vectors.append(x)
            meta.append((key, t, seg, reason, reset))
            if reason is None:
                eligible.append(j)
        scores = {}
        if eligible:
            frame = pd.DataFrame([vectors[j] for j in eligible], columns=r["features"], dtype=float)
            scores = dict(zip(eligible, self._predict(frame), strict=True))
        results = []
        for j, (key, t, seg, reason, reset) in enumerate(meta):
            h = work[key]
            s = scores.get(j)
            raw = decision(s, r["threshold"])
            if raw is None:
                reason = reason or "nonfinite_score"
            status, active, elapsed = advance(h, t, raw, reset)
            out = {
                n: r[n]
                for n in [
                    "model_id",
                    "model_version",
                    "horizon_hours",
                    "score_type",
                    "threshold",
                    "calibration_status",
                    "readiness",
                ]
            }
            out.update(
                timestamp=t.isoformat(),
                stream_id=key[1],
                segment_id=seg,
                data_available=raw is not None,
                unavailability_reason=reason,
                score=float(s) if raw is not None else None,
                raw_alert=raw,
                persistence_state=status,
                alert_active=active,
                elapsed_seconds=elapsed,
                activation=h.activation.isoformat() if active else None,
                episode_id=h.episodes if active else None,
                reset_reason=reset
                or ("unavailable" if raw is None else "non_exceedance" if not raw else None),
            )
            results.append(out)
        state._items.update(work)
        return results, np.asarray(vectors, float)

    def score_batch(self, frame, state=None):
        if list(frame.columns) != FIELDS:
            raise ValueError("Ordered schema required")
        return self._run(frame.itertuples(index=False, name=None), state or StreamState())[0]

    def score_observation(self, observation, state):
        if list(observation) != FIELDS:
            raise ValueError("Ordered schema required")
        return self._run([tuple(observation.values())], state)[0][0]


def load_model(model_id):
    rows = registry()
    if model_id not in rows:
        raise KeyError(model_id)
    r = rows[model_id]
    runtime(r["runtime"])
    thresholds = json.loads(checked(ROOT / r["threshold_registry"], r["threshold_registry_sha256"]))
    if thresholds["rows"][model_id]["threshold"] != r["threshold"]:
        raise ValueError("Threshold")
    a = r["family"]

    def data(kind, name):
        ref = r[kind]
        return checked(location(r, ref, name), ref["sha256"])

    # Deserialize the verified bytes themselves, never a caller-provided path.
    model = data("estimator", "model.ubj" if a == "XGB" else "model.joblib")
    scale = data("scaler", "scale.joblib") if a == "LR" else None
    if a == "XGB":
        m = XGBClassifier(n_jobs=2, device="cpu")
        m.load_model(bytearray(model))
    else:
        m = joblib.load(io.BytesIO(model))
        if not isinstance(m, LogisticRegression if a == "LR" else RandomForestClassifier):
            raise ValueError("Estimator type")
    return Frozen(r, m, joblib.load(io.BytesIO(scale)) if scale is not None else None)


def score_batch(frame, model_id, state=None):
    return load_model(model_id).score_batch(frame, state)


def score_observation(observation, stream_state, model_id):
    return load_model(model_id).score_observation(observation, stream_state)
