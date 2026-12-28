"""Frozen standardized PCA inference. Only reference selection reads labels."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from . import isolation_forest as schema


def reference(frame, names):
    """Match forest eligibility without downcasting before scaling."""
    good = schema.valid_rows(frame[schema.META + names], names)
    return frame.loc[good & frame[schema.LABELS].eq(0).all(axis=1), names]


def fit_scaler(x):
    """Reject constant and numerically degenerate columns before projection."""
    schema.validate_schema(x.iloc[:0].assign(timestamp=0, segment_id=0)[schema.META + list(x)], list(x))
    scaler = StandardScaler().fit(x.astype("float64", copy=False))
    tiny = np.sqrt(scaler.var_) <= 1e-12 * np.maximum(1., np.abs(scaler.mean_))
    if (tiny.any() or not np.isfinite(scaler.scale_).all()
            or not np.allclose(scaler.scale_, np.sqrt(scaler.var_), rtol=1e-12, atol=0)):
        raise ValueError(f"Degenerate reference scale: {list(x.columns[tiny])}")
    return scaler


def select(ratios, target):
    """Return smallest eligible dimension and explicit target attainment."""
    if len(ratios) < 2 or not 0 < target <= 1:
        raise ValueError("Need at least two channels and target in (0,1]")
    cum = np.cumsum(ratios)
    k = min(int(np.searchsorted(cum, target))+1, len(cum)-1)
    return k, float(cum[k-1]), bool(cum[k-1] >= target)


def fit(x, identifier, scaler=None, target=.95):
    """One complete, unwhitened decomposition of eligible training rows."""
    if scaler is None:
        scaler = fit_scaler(x)
    if list(scaler.feature_names_in_) != list(x) or scaler.n_samples_seen_ != len(x):
        raise ValueError("Incompatible reference")
    z = scaler.transform(x.astype("float64", copy=False))
    pca = PCA(svd_solver="full", whiten=False, copy=False).fit(z)
    k, _, reached = select(pca.explained_variance_ratio_, target)
    tol = np.finfo(float).eps * max(x.shape) * pca.singular_values_[0]
    rank = int((pca.singular_values_ > tol).sum())
    return dict(identifier=identifier, features=list(x), scaler=scaler, pca=pca, k=k,
                target=target, reached=reached, rank=rank, eigen_floor=float(tol**2/(len(x)-1)))


def reconstruct(z, center, axes, eigenvalues, floor=0.):
    """Rows are observations. einsum keeps the reduction order independent of batch size."""
    t = np.einsum("ij,kj->ik", z-center, axes)
    estimate = center + np.einsum("ik,kj->ij", t, axes)
    residual = z-estimate
    squared = residual**2
    spe = squared.sum(axis=1)
    valid = np.isfinite(eigenvalues) & (eigenvalues > max(floor, 0.))
    t2 = ((t[:, valid]**2/eigenvalues[valid]).sum(axis=1) if valid.any()
          else np.full(len(t), np.nan))
    return dict(z=z, projection=t, estimate=estimate, residual=residual, squared=squared,
                spe=spe, mse=spe/z.shape[1], t2=t2)


def percentages(squared):
    total = squared.sum(axis=1, keepdims=True)
    return np.divide(100.*squared, total, out=np.full(squared.shape, np.nan), where=total>0)


def details(model, x, k=None):
    """Valid, ordered features only. No metadata, labels or fitting."""
    p = model["pca"]
    k = model["k"] if k is None else k
    if list(x) != model["features"] or not 1 <= k < len(x.columns):
        raise ValueError("Invalid input schema or retained count")
    z = model["scaler"].transform(x.astype("float64", copy=False))
    return reconstruct(z, p.mean_, p.components_[:k], p.explained_variance_[:k], model["eigen_floor"])


def batches(model, frame, k=None, size=16384):
    """Yield valid positions and full standardized diagnostics in bounded blocks."""
    names = model["features"]
    pos = np.flatnonzero(schema.valid_rows(frame, names))
    for i in range(0, len(pos), size):
        idx = pos[i:i+size]
        yield idx, details(model, frame.iloc[idx][names], k)


def score(model, frame, k=None):
    """Return timestamp-aligned inference. Invalid positions stay in the stream."""
    values = np.full((len(frame), 3), np.nan)
    for idx, result in batches(model, frame, k):
        if not np.isfinite(result["spe"]).all():
            raise FloatingPointError("Invalid reconstruction error")
        values[idx] = np.column_stack([result[key] for key in ("mse","spe","t2")])
    out = frame[schema.META].copy()
    out[["anomaly_score","squared_prediction_error","hotelling_t2"]] = values
    out["scoring_status"] = pd.Categorical(np.where(np.isfinite(values[:,0]),"scored","unscorable"))
    for key, value in [("model_identifier",model["identifier"]),
                       ("feature_schema_identifier",schema.schema_id(model["features"]))]:
        out[key] = pd.Categorical.from_codes(np.zeros(len(out), dtype="int8"),[value])
    return out


def validate_config(model, cfg):
    names = model["features"]
    p = model["pca"]
    if (names != cfg["features"] or list(model["scaler"].feature_names_in_) != names
            or schema.schema_id(names) != cfg["schema_sha256"]
            or model["identifier"] != cfg["identifier"] or p.whiten
            or p.components_.shape != (len(names),len(names))
            or model["k"] != cfg["k"] or model["k"] != select(p.explained_variance_ratio_,cfg["target"])[0]
            or not np.isfinite(cfg["threshold"])):
        raise ValueError("PCA inference contract mismatch")


def load_trusted(path, cfg):
    """Never deserialize untrusted joblib files, even with a matching digest."""
    if schema.checksum(Path(path)) != cfg["artifact_sha256"]:
        raise ValueError("PCA digest mismatch")
    model = joblib.load(path)
    validate_config(model,cfg)
    return model
