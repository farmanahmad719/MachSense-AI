"""Read-only explanation adapters for registered development models."""

import hashlib
import io
import joblib
import json
import numpy as np
import pandas as pd
import time
import xgboost as xgb
from functools import lru_cache
from src import failure_inference as frozen, pca_detector as pca, state_aware as state
from src.isolation_forest import schema_id


ROOT = frozen.ROOT
R = ROOT / "reports"
OLD = R / "model_evaluation/steps_01_08/v1"
H = json.loads(
    frozen.checked(
        OLD / "artifact_verification.json",
        "e3b28328a30afdb852f3a408e56f0f68ce1a31ceec54546c2839221a08681648",
    )
)["verified"]
FP = "reports/failure_prediction/"
METHOD = {
    "Global": "signed Z",
    "State": "conditional Z",
    "IF": "replacement",
    "PCA": "residual MSE",
    "LR": "linear margin",
    "RF": "positive TreeSHAP",
    "XGB": "native margin TreeSHAP",
}
TOL = dict(Global=1e-12, State=1e-12, IF=1e-10, PCA=1e-10, LR=1e-10, RF=1e-7, XGB=2e-4)
WARN = "Model behavior only. Mechanical cause unverified."
SENS = state.ANALOG + state.DIGITAL


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verified(p):
    if p.startswith("reports/heldout_evaluation/") or p not in H:
        raise PermissionError(p)
    return frozen.checked(ROOT / p, H[p])


def family(name):
    return next(s for s in SENS if name == s or name.startswith(s + "_"))


def groups(names):
    return {
        s: [i for i, n in enumerate(names) if family(n) == s]
        for s in dict.fromkeys(map(family, names))
    }


def registry():
    out = {}
    for a in json.loads(verified("reports/model_comparison/model_registry.json")):
        k = a["model"]
        f = k.split("-")[0]
        assert schema_id(a["features"]) == a["schema_sha256"]
        for p, d in a["artifacts"].items():
            assert sha(verified(p)) == d
        out[k] = dict(
            a,
            model_id=k,
            kind=f,
            model_version="sha256:" + next(iter(a["artifacts"].values())),
            role=(
                "reference"
                if k == "Global"
                else "challenger" if k in ["IF-C", "PCA-C"] else "scientific comparator"
            ),
            score_type=a["family"],
            evaluated_event="F3",
        )
    for k, a in frozen.registry().items():
        refs = {a[t]["path"]: a[t]["sha256"] for t in ["estimator", "scaler"] if a.get(t)}
        for p, d in refs.items():
            assert sha(verified(p)) == d
        out[k] = dict(a, kind=a["family"], role="frozen research candidate", artifacts=refs)
    for k, r in out.items():
        f = r["kind"]
        r.update(
            method=METHOD[f],
            tolerance=TOL[f],
            dtype="float32" if f in ["IF", "RF", "XGB"] else "float64",
            feature_hash=sha(json.dumps(r["features"]).encode()),
            direction="strict >",
            score_space={
                "Global": "max absolute Z",
                "State": "conditional max absolute Z",
                "PCA": "scaled MSE",
                "IF": "negative score_samples",
            }.get(f, r["score_type"]),
        )
    assert len(out) == 104
    return out


def zscore(x, mu, sd):
    if not np.isfinite(sd).all() or np.any(sd <= 0):
        raise ValueError("scale")
    z = (x - mu) / sd
    if not np.isfinite(z).all():
        raise ValueError("invalid deviation")
    return z


def check(score, base, phi, tol):
    err = np.abs(score - base - phi.sum(axis=1))
    if not np.isfinite(err).all() or np.any(err > tol):
        raise ArithmeticError(str(err.max()))
    return err


def rf_values(raw, n, d, classes):
    if list(classes) != [0, 1] or np.shape(raw) != (n, d, 2):
        raise ValueError("class or shape")
    return raw[:, :, 1]


class Explainer:
    def __init__(self, key):
        r = self.r = registry_row(key)
        self.k = key
        self.f = f = r["kind"]
        self.names = r["features"]
        self.groups = groups(self.names)
        if f in frozen.FAMILIES:
            self.wrapper = frozen.load_model(key)
            self.m = self.wrapper.estimator
        elif f == "State":
            for file in [
                "state_parameters.csv",
                "state_aware_configuration.json",
                "global_fallback.csv",
            ]:
                verified("reports/state_aware_baseline/" + file)
            self.m, _ = state.restore(R / "state_aware_baseline")
        else:
            buf = io.BytesIO(verified(next(iter(r["artifacts"]))))
            self.m = (
                pd.read_csv(buf, index_col="Sensor", float_precision="round_trip")
                if f == "Global"
                else joblib.load(buf)
            )
            if f == "Global":
                assert list(self.m.index) == self.names
            elif f == "IF":
                assert list(self.m.feature_names_in_) == self.names
            else:
                assert (
                    self.m["features"] == self.names
                    and not self.m["pca"].whiten
                    and list(self.m["scaler"].feature_names_in_) == self.names
                )

    def validate(self, x):
        if list(x) != self.names or not len(x):
            raise ValueError("schema")
        if not np.isfinite(x[state.ANALOG]).all().all():
            raise ValueError("missing analog")
        if self.f != "State":
            if not np.isfinite(x).all().all():
                raise ValueError("missing history")
            if not x.filter(items=state.DIGITAL).isin([0, 1]).all().all():
                raise ValueError("digital domain")

    def conditional(self, x):
        return state.score(x.assign(timestamp=pd.NaT, segment_id=0), self.m)

    def score(self, x):
        self.validate(x)
        m = self.m
        if self.f == "Global":
            return ((x - m.Mean) / m.Std).abs().max(axis=1).to_numpy()
        if self.f == "State":
            return self.conditional(x)[0].anomaly_score.to_numpy()
        if self.f == "IF":
            return -m.score_samples(x.astype("float32"))
        if self.f == "PCA":
            return pca.details(m, x)["mse"]
        return self.wrapper._predict(x)

    def replace(self, x, reference, sets):
        self.validate(x)
        if list(reference.index) != self.names:
            raise ValueError("reference order")
        blocks = []
        for cols in sets:
            b = x.copy()
            for i in cols:
                b[self.names[i]] = reference.iloc[i]
            blocks.append(b)
        return self.score(pd.concat(blocks, ignore_index=True)).reshape(len(sets), len(x)).T

    def values(self, x, ref=None):
        self.validate(x)
        f = self.f
        m = self.m
        n, d = x.shape
        base = None
        if f == "Global":
            v = zscore(x.values, m.Mean.values, m.Std.values)
        elif f == "State":
            v = self.conditional(x)[1].to_numpy()
        elif f == "IF":
            if ref is None:
                raise ValueError("training reference required")
            v = self.score(x)[:, None] - self.replace(x, ref, [[j] for j in range(d)])
        elif f == "PCA":
            z = m["scaler"].transform(x.astype(float))
            p = m["pca"]
            q = p.transform(z)
            q[:, m["k"] :] = 0
            v = (z - p.inverse_transform(q)) ** 2 / d
            base = np.zeros(n)
        elif f == "LR":
            z = np.asarray(self.wrapper.scaler.transform(x))
            coef = m.coef_[0]
            r = 0 if ref is None else np.asarray(self.wrapper.scaler.transform(ref.to_frame().T))[0]
            v = (z - r) * coef
            base = np.full(n, m.intercept_[0] + np.sum(coef * r))
        elif f == "RF":
            import shap

            model = shap.TreeExplainer(m, feature_perturbation="tree_path_dependent")
            v = rf_values(model.shap_values(x, check_additivity=True), n, d, m.classes_)
            base = np.full(n, model.expected_value[1])
        elif f == "XGB":
            c = m.get_booster().predict(
                xgb.DMatrix(x, nthread=1), pred_contribs=True, approx_contribs=False
            )
            if c.shape != (n, d + 1):
                raise ValueError("contribution shape")
            v, base = c[:, :-1], c[:, -1]
        else:
            raise NotImplementedError(f)
        return v.astype(float), None if base is None else base.astype(float)

    def batch(self, x, ref=None, reference_id=None, method=None):
        start = time.perf_counter()
        try:
            if method and method != self.r["method"]:
                raise NotImplementedError(method)
            if ref is not None and (
                self.f not in ["IF", "LR"]
                or list(ref.index) != self.names
                or not reference_id
                or not np.isfinite(ref).all()
            ):
                raise ValueError("reference provenance")
            score = self.score(x)
            v, b = self.values(x, ref)
            err = None if b is None else check(score, b, v, self.r["tolerance"])
            if not np.isfinite(v).all() or not np.isfinite(score).all():
                raise ValueError("nonfinite output")
            if self.f in ["Global", "State"]:
                np.testing.assert_allclose(np.abs(v).max(1), score, rtol=0, atol=1e-12)
            if self.f == "IF":
                grp = score[:, None] - self.replace(x, ref, self.groups.values())
            elif self.f in ["Global", "State"]:
                grp = v
            else:
                grp = np.column_stack([v[:, idx].sum(1) for idx in self.groups.values()])
                check(score, b, grp, self.r["tolerance"])
            reason = None
        except (ValueError, ArithmeticError, NotImplementedError, AssertionError) as ex:
            reason = type(ex).__name__ + " " + str(ex)
        ms = 1000 * (time.perf_counter() - start) / max(len(x), 1)
        out = []
        for i, t in enumerate(x.index):
            a = self.r
            ok = reason is None
            row = dict(
                schema_version="1.0",
                model_id=self.k,
                model_version=a["model_version"],
                timestamp=str(t),
                explanation_method=method or a["method"],
                feature_schema_hash=a["feature_hash"],
                model_artifact_hash=next(iter(a["artifacts"].values())),
                reference_id=reference_id or self.k,
                background_digest=sha(ref.to_numpy(float).tobytes()) if ref is not None else None,
                score=float(score[i]) if ok else None,
                threshold=a["threshold"],
                score_type=a["score_type"],
                score_space=a["score_space"],
                threshold_margin=float(score[i] - a["threshold"]) if ok else None,
                explanation_available=ok,
                base_value=float(b[i]) if ok and b is not None else None,
                feature_contributions=dict(zip(self.names, v[i].tolist())) if ok else None,
                sensor_group_contributions=dict(zip(self.groups, grp[i].tolist())) if ok else None,
                dominant_sensors=[list(self.groups)[np.abs(grp[i]).argmax()]] if ok else None,
                additivity_error=float(err[i]) if ok and err is not None else None,
                numerical_tolerance=a["tolerance"],
                runtime_ms=ms,
                reference_assumptions={
                    "IF": "training replacement",
                    "RF": "tree path",
                    "XGB": "tree cover",
                    "LR": "training reference" if ref is not None else "standardized zero",
                    "PCA": "retained subspace",
                }.get(self.f, "frozen statistical parameters"),
                quality_flags=["nonadditive"] if self.f in ["IF", "Global", "State"] else [],
                unavailable_reason=reason,
                warning=WARN,
                alert_active=None,
            )
            if self.f == "State" and ok and not x.iloc[i][state.DIGITAL].isin([0, 1]).all():
                row["quality_flags"].append("invalid digital, global fallback")
            out.append(row)
        return out

    def local(self, row, **kwargs):
        return self.batch(row.to_frame().T, **kwargs)[0]


@lru_cache(maxsize=1)
def _registry():
    return registry()


def registry_row(key):
    import copy

    return copy.deepcopy(_registry()[key])
