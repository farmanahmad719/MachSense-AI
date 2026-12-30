"""Notebook 06 development ranking primitives."""

import gc
import json
import platform
import warnings
from time import perf_counter
from importlib.metadata import version

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_auc_score
from threadpoolctl import threadpool_limits
from xgboost import XGBClassifier

from scripts.forecast_features import SETS, features, validate
from scripts.forecast_folds import BASE, OUT, ROOT, FOLDS, START, HOURS, partitions, mask, supported
from scripts.notebook06_archive import verify, digest

NAMES = dict(LR="logistic_regression", RF="random_forest", XGB="xgboost")
MODELS = ROOT / "models/failure_prediction"
PROTOCOL = BASE / "ranking_protocol/v1"
PARAMS = dict(
    LR=dict(penalty="l2", C=1.0, solver="lbfgs", max_iter=1000, tol=0.0001, fit_intercept=True),
    RF=dict(
        n_estimators=100,
        criterion="gini",
        max_depth=12,
        min_samples_split=2,
        min_samples_leaf=50,
        max_features="sqrt",
        bootstrap=True,
        random_state=42,
        n_jobs=2,
    ),
    XGB=dict(
        objective="binary:logistic",
        n_estimators=150,
        learning_rate=0.05,
        max_depth=4,
        min_child_weight=10,
        gamma=0,
        subsample=1.0,
        colsample_bytree=1.0,
        reg_alpha=0,
        reg_lambda=1.0,
        tree_method="hist",
        max_bin=256,
        random_state=42,
        n_jobs=2,
        device="cpu",
    ),
)
ENV = dict(
    python=platform.python_version(),
    platform=platform.platform(),
    packages={
        p: version(p)
        for p in "numpy scipy pandas pyarrow scikit-learn joblib xgboost matplotlib threadpoolctl".split()
    },
)


def freeze():
    if not __debug__:
        raise RuntimeError("Assertions required")
    spec = json.loads((OUT / "fold_specification.json").read_bytes())
    assert (
        spec["exclusive"] and spec["start"] == str(START) and spec["horizons_hours"] == list(HOURS)
    )
    assert spec["folds"] == [
        dict(
            fold=i,
            train_end=str(c),
            evaluation_start=str(c),
            evaluation_end=str(e),
            train_events=t,
            evaluation_event=v,
        )
        for i, (c, e, t, v) in enumerate(FOLDS, 1)
    ]
    assert json.loads((OUT / "feature_specification.json").read_bytes())["ordered_sets"] == SETS
    plan = dict(
        environment=ENV,
        parameters=PARAMS,
        folds=spec,
        features=SETS,
        integrity=verify(),
        weighting="U none (XGB ratio 1), B N/(2 Nc) LR/RF or negative/positive XGB after masking",
        scores="LR decision, RF class 1, XGB margin. AP and ROC AUC only. LR StandardScaler. BLAS 1.",
        amendment=digest(PROTOCOL / "amendment.md"),
        base_commit="832b1e3a1a61107c7544adbed7f9fa0a47cd3d71",
    )
    path = PROTOCOL / "settings.json"
    if not path.exists():
        with path.open("x") as f:
            json.dump(plan, f, indent=2)
    assert json.loads(path.read_bytes()) == plan
    return digest(path)


def prepare():
    reference = pd.read_csv(OUT / "feature_availability.csv").set_index(
        ["fold", "side", "hours", "configuration"]
    )
    sides = {}
    for i, side, a, b, ids, d in partitions(True):
        assert d.timestamp.min() >= a and d.timestamp.max() < b
        x = features(d)[0]
        labels = {}
        for h in HOURS:
            eligible = mask(d, h, b)
            for k, names in SETS.items():
                ok = (eligible & x[names].notna().all(axis=1)).to_numpy()
                y = d.loc[ok, f"failure_within_{h}h"].to_numpy(dtype="int32")
                events = sorted(
                    d.loc[ok & d[f"failure_within_{h}h"].eq(1), "next_failure_event_id"].unique()
                )
                r = reference.loc[i, side, h, k]
                assert events == ids and "/".join(ids) == r.events and eligible.sum() == r.eligible
                assert (
                    len(y) == r.ready and y.sum() == r.positive and len(y) - y.sum() == r.negative
                )
                labels[h, k] = ok, y, r
        sides[i, side] = x, d.timestamp.to_numpy(), labels
    return sides


def sample(sides, i, side, h, k):
    x, t, labels = sides[i, side]
    ok, y, r = labels[h, k]
    return x.loc[ok, SETS[k]], y, t[ok], r


def weights(y):
    n, p = np.bincount(y, minlength=2).tolist()
    supported(p, n)
    return {0: len(y) / (2 * n), 1: len(y) / (2 * p)}, n / p


def ranking(y, s):
    prev = float(y.mean()) if len(y) else None
    valid = prev is not None and 0 < prev < 1
    ap = float(average_precision_score(y, s)) if valid else None
    return dict(
        prevalence=prev,
        ap=ap,
        auc=float(roc_auc_score(y, s)) if valid else None,
        constant_auc=0.5 if valid else None,
        lift=ap - prev if valid else None,
        ratio=ap / prev if valid else None,
    )


def check(x, names):
    validate(names)
    if list(x.columns) != names or not np.isfinite(x.to_numpy()).all():
        raise ValueError("Invalid input")


def score(alg, m, z, x, names):
    check(x, names)
    if list(m.classes_) != [0, 1] or list(m.feature_names_in_) != names:
        raise ValueError("Invalid orientation or schema")
    if alg == "LR":
        return m.decision_function(z.transform(x))
    if alg == "RF":
        return m.predict_proba(x)[:, 1]
    return m.predict(x, output_margin=True)


def reload_pair(alg, path):
    if alg == "XGB":
        m = XGBClassifier(n_jobs=2, device="cpu")
        m.load_model(path / "model.ubj")
        return m, None
    return joblib.load(path / "model.joblib"), (
        joblib.load(path / "scale.joblib") if alg == "LR" else None
    )


def fit_one(alg, w, x, y, v, path, row):
    names = list(x.columns)
    check(x, names)
    check(v, names)
    cw, ratio = weights(y)
    params = PARAMS[alg].copy()
    if alg == "XGB":
        params["scale_pos_weight"] = ratio if w == "B" else 1.0
    else:
        params["class_weight"] = cw if w == "B" else None
    row.update(parameters=params)
    m = dict(LR=LogisticRegression, RF=RandomForestClassifier, XGB=XGBClassifier)[alg](**params)
    z = None
    start = perf_counter()
    if alg == "LR":
        z = StandardScaler().set_output(transform="pandas").fit(x)
    with warnings.catch_warnings(record=True) as log:
        warnings.simplefilter("always")
        m.fit(z.transform(x) if z else x, y)
    row.update(train_s=perf_counter() - start, warnings=[str(a.message) for a in log])
    start = perf_counter()
    s = score(alg, m, z, v, names)
    row.update(score_s=perf_counter() - start)
    assert np.isfinite(s).all()
    if alg == "LR":
        row.update(
            mean=z.mean_.tolist(),
            std=np.sqrt(z.var_).tolist(),
            scale=z.scale_.tolist(),
            intercept=float(m.intercept_[0]),
            iterations=int(m.n_iter_[0]),
            converged=not any(a.category.__name__ == "ConvergenceWarning" for a in log),
            effects=dict(zip(names, m.coef_[0].tolist())),
        )
        joblib.dump(z, path / "scale.joblib")
    elif alg == "RF":
        row.update(
            trees=len(m.estimators_),
            depths=[int(t.get_depth()) for t in m.estimators_],
            leaves=[int(t.get_n_leaves()) for t in m.estimators_],
            effects=dict(zip(names, m.feature_importances_.tolist())),
        )
        assert row["trees"] == 100
    else:
        booster = m.get_booster()
        gain = booster.get_score(importance_type="gain")
        row.update(
            rounds=booster.num_boosted_rounds(), effects={n: gain.get(n, 0.0) for n in names}
        )
        assert row["rounds"] == 150
    if alg == "XGB":
        m.save_model(path / "model.ubj")
    else:
        joblib.dump(m, path / "model.joblib")
    row.update(bytes=sum(f.stat().st_size for f in path.iterdir()))
    loaded, scaler = reload_pair(alg, path)
    again = score(alg, loaded, scaler, v, names)
    np.testing.assert_allclose(again, s, rtol=1e-12, atol=1e-12)
    row.update(parity=True, max_error=float(abs(again - s).max()))
    return s
