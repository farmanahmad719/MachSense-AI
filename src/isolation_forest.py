"""Strict, label-independent Isolation Forest inference for MachSense AI."""
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from .state_aware import ANALOG, DIGITAL

PARAMS = dict(n_estimators=200, max_samples=1024, max_features=1.0, contamination="auto",
              bootstrap=False, random_state=42, n_jobs=2)
META = ["timestamp", "segment_id"]
LABELS = ["failure_label", "failure_within_24h"]
# Only reviewed transformations of known sensors can enter the temporal schema.
SUFFIXES = ("change_6", "rolling_mean_1min", "rolling_std_5min", "lag_6",
            "ema_deviation_30", "median_deviation_5min")


def schema_id(features):
    return hashlib.sha256(json.dumps(list(features), separators=(",", ":")).encode()).hexdigest()


def checksum(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate_schema(frame, features):
    """Accept metadata and exactly the ordered contract, never labels."""
    allowed = set(ANALOG + DIGITAL) | {f"{s}_{suffix}" for s in ANALOG for suffix in SUFFIXES}
    if not features or len(set(features)) != len(features) or set(features) - allowed:
        raise ValueError("Invalid, duplicated or prohibited feature")
    if list(frame.columns) != META + list(features):
        raise ValueError("Missing, extra, duplicated or reordered columns")
    if not all(pd.api.types.is_numeric_dtype(frame[c]) for c in features):
        raise TypeError("Expected numeric sensor values")


def valid_rows(frame, features):
    """Check binary domains before any lossy conversion."""
    validate_schema(frame, features)
    valid = np.ones(len(frame), dtype=bool)
    for c in features:
        x = frame[c].to_numpy(dtype=float, na_value=np.nan)
        valid &= np.isfinite(x) & (np.abs(x) <= np.finfo("float32").max)
        if c in DIGITAL:
            valid &= (x == 0) | (x == 1)
    return pd.Series(valid, index=frame.index)


def reference(frame, features):
    """Offline training selection. Labels are never included in the returned matrix."""
    valid = valid_rows(frame[META + features], features)
    return frame.loc[valid & frame[LABELS].eq(0).all(axis=1), features].astype("float32", copy=False)


def build(params):
    return IsolationForest(**params)


def fit(matrix, params):
    empty = matrix.iloc[:0].assign(timestamp=0, segment_id=0)
    validate_schema(empty[META + list(matrix)], list(matrix))
    if len(matrix) < params["max_samples"]:
        raise ValueError("Insufficient reference rows for requested subsample")
    model = build(params).fit(matrix)
    if len(model.estimators_) != params["n_estimators"] or model.max_samples_ != params["max_samples"]:
        raise ValueError("Unexpected fitted forest size")
    return model


def score(model, frame, identifier):
    """Preserve every index and timestamp. Larger scores mean shorter isolation paths."""
    names = list(model.feature_names_in_)
    valid = valid_rows(frame, names)
    out = frame[META].copy()
    out["anomaly_score"] = np.nan
    if valid.any():
        values = -model.score_samples(frame.loc[valid, names].astype("float32", copy=False))
        if not np.isfinite(values).all():
            raise FloatingPointError("Nonfinite forest scores")
        out.loc[valid, "anomaly_score"] = values
    out["scoring_status"] = pd.Categorical(np.where(valid, "scored", "unscorable"))
    out["model_identifier"] = pd.Categorical.from_codes(np.zeros(len(out), dtype="int8"), [identifier])
    out["feature_schema_identifier"] = pd.Categorical.from_codes(
        np.zeros(len(out), dtype="int8"), [schema_id(names)])
    return out


def decisions(scores, threshold):
    return np.isfinite(scores) & scores.gt(threshold)


def budget(normal, target_count):
    """Smallest observed cutoff whose strict upper tail fits an integer count budget."""
    values, counts = np.unique(normal, return_counts=True)
    if not len(values) or not np.isfinite(values).all() or not 0 <= target_count < len(normal):
        raise ValueError("Invalid calibration population or budget")
    tail = len(normal) - counts.cumsum()
    i = np.flatnonzero(tail <= target_count)[0]
    return float(values[i]), int(tail[i])


def validate_config(model, config):
    names = config["features"]
    if (not isinstance(model, IsolationForest) or list(model.feature_names_in_) != names
            or schema_id(names) != config["schema_sha256"]
            or model.get_params() != config["parameters"]
            or model.max_samples_ != config["actual_max_samples"]
            or len(model.estimators_) != config["trees"]
            or not np.isfinite(config["threshold"])):
        raise ValueError("Estimator/configuration mismatch")


def load_trusted(path, config):
    """Only use locally trusted files. A digest is not authentication."""
    if checksum(path) != config["artifact_sha256"]:
        raise ValueError("Model checksum mismatch")
    model = joblib.load(path)
    validate_config(model, config)
    return model
