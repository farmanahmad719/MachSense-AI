"""Bounded offline attribution and verification."""

import json
import numpy as np
import pandas as pd
import psutil
import time
from scipy.stats import kendalltau, spearmanr
from scripts.xai_samples import LOCAL, OUT, digest, save
from src import pca_detector as pca, state_aware as state
from src.explainability import Explainer, ROOT, _registry, check, sha


def csv(n, folder=OUT):
    return pd.read_csv(folder / (n + ".csv"), float_precision="round_trip", dtype={"state": str})


def inputs(k):
    x = pd.read_csv(LOCAL / (k + ".csv"), index_col=0, float_precision="round_trip")
    meta = csv("sampling_manifest").query("model==@k").reset_index(drop=True)
    assert list(x.index) == list(meta.timestamp)
    assert [sha(row.tobytes()) for row in x.to_numpy(float)] == list(meta.input_hash)
    kind = meta.source[0]
    bg = pd.read_csv(LOCAL / (kind + ".csv"), index_col=0, float_precision="round_trip")
    assert pd.to_datetime(bg.index).max() < pd.Timestamp("2020-04-01")
    for i in range(2):
        part = bg.iloc[i * 32 : i * 32 + 32]
        assert (
            sha(part.to_csv().encode())
            == json.loads((OUT / "background_registry.json").read_bytes())[kind + str(i)]["digest"]
        )
    return x, meta, bg[list(x)]


def reference(bg, q=0.5):
    v = bg.quantile(q)
    for s in state.DIGITAL:
        if s in bg:
            v[s] = bg[s].mode()[0]
    return v


def rank(a, b):
    x, y = np.abs(a), np.abs(b)
    if len(x) != len(y) or not np.isfinite([x, y]).all():
        raise ValueError("ranks")
    if not x.any() or not y.any():
        return [np.nan] * 3
    top = lambda z: set(np.flatnonzero(z >= np.sort(z)[-min(len(z), 3)]))
    u, w = top(x), top(y)
    if not np.ptp(x) or not np.ptp(y):
        return np.nan, np.nan, len(u & w) / len(u | w)
    return spearmanr(x, y).statistic, kendalltau(x, y).statistic, len(u & w) / len(u | w)


def now():
    return time.perf_counter()


def rss():
    return psutil.Process().memory_info().rss


def checkpoint(phase, steps, start, checks, files, limits):
    p = OUT / "phase_checkpoints.json"
    hist = json.loads(p.read_bytes()) if p.exists() else {}
    hist[str(phase)] = dict(
        steps=steps,
        seconds=now() - start,
        rss_bytes=rss(),
        checks=checks,
        status="pass",
        constraints=limits,
        files={str(f.relative_to(ROOT)): digest(f) for f in files},
    )
    save("phase_checkpoints", hist)


def run(phase):
    start = now()
    kinds = {1: ["Global", "State"], 2: ["IF", "PCA"], 3: ["LR", "RF", "XGB"]}[phase]
    ids = [k for k, a in _registry().items() if a["kind"] in kinds]
    tables = {}

    def add(n, **kw):
        tables.setdefault(n, []).append(dict(model=k, **kw))

    records = []
    times = []
    files = []
    for k in ids:
        x, meta, bg = inputs(k)
        ref = reference(bg[:32])
        engine = Explainer(k)
        m = engine.m
        f = engine.f
        args = dict(ref=ref, reference_id="model_ready0 median") if f == "IF" else {}
        t = now()
        s = engine.score(x)
        inf = now() - t
        rows = engine.batch(x, **args)
        assert all(r["explanation_available"] for r in rows), (k, rows[0]["unavailable_reason"])
        v = np.array([list(r["feature_contributions"].values()) for r in rows])
        assert np.allclose(s, [r["score"] for r in rows], rtol=0, atol=engine.r["tolerance"])
        assert (s[meta.episode.notna()] > engine.r["threshold"]).all(), k
        for i, r in enumerate(rows):
            r.update(
                segment=int(meta.segment[i]),
                event=meta.event[i],
                case=meta.case[i],
                input_hash=meta.input_hash[i],
                episode_id=int(meta.episode[i]) if pd.notna(meta.episode[i]) else None,
                alert_active=True if pd.notna(meta.episode[i]) else None,
            )
        if phase == 1:
            if f == "State":
                stats, z = engine.conditional(x)
                global_score = Explainer("Global").score(x[state.ANALOG])
            for i, r in enumerate(rows):
                a = np.abs(v[i])
                order = np.argsort(-a, kind="stable")
                info = (
                    {}
                    if f == "Global"
                    else dict(
                        support=int(stats.state_reference_count.iloc[i]),
                        fallback=stats.fallback_reason.iloc[i],
                        fallback_count=int(stats.fallback_sensor_count.iloc[i]),
                        global_score=global_score[i],
                    )
                )
                add(
                    "statistical_attribution",
                    timestamp=r["timestamp"],
                    case=r["case"],
                    state=meta.state[i],
                    dominant=state.ANALOG[order[0]],
                    signed=v[i, order[0]],
                    score=s[i],
                    second=a[order[1]],
                    gap=a[order[0]] - a[order[1]],
                    exceeds=bool(s[i] > r["threshold"]),
                    **info,
                )
        if f == "IF":
            from sklearn.ensemble._iforest import _average_path_length

            depths = []
            usage = np.zeros(len(x.columns))
            depth_sum = usage.copy()
            for tree, idx in zip(m.estimators_, m.estimators_features_):
                a = x.values[:, idx].astype("float32")
                leaves = tree.apply(a)
                path = tree.decision_path(a)
                depth = path.getnnz(axis=1) - 1
                effective = depth + _average_path_length(tree.tree_.n_node_samples[leaves])
                depths.append(effective)
                nodes = path.indices
                split = tree.tree_.feature[nodes]
                mask = split >= 0
                np.add.at(usage, idx[split[mask]], 1)
                np.add.at(
                    depth_sum, idx[split[mask]], tree.tree_.compute_node_depths()[nodes[mask]] - 1
                )
            c = _average_path_length(np.array([m.max_samples_]))[0]
            np.testing.assert_allclose(2 ** (-np.mean(depths, axis=0) / c), s, atol=1e-10, rtol=0)
            for i, d in enumerate(np.array(depths).T):
                add(
                    "isolation_paths",
                    timestamp=x.index[i],
                    mean=d.mean(),
                    sd=d.std(),
                    early=d.min(),
                    p10=np.quantile(d, 0.1),
                    tree_score_sd=np.std(2 ** (-d / c)),
                )
            for j, n in enumerate(x):
                add(
                    "isolation_forest_attribution",
                    feature=n,
                    uses=usage[j],
                    mean_split_depth=depth_sum[j] / usage[j] if usage[j] else None,
                    mean_abs=np.abs(v[:, j]).mean(),
                )
        if f == "PCA":
            p = m["pca"]
            q = pca.details(m, x)
            np.testing.assert_allclose(v, q["squared"] / x.shape[1], atol=1e-10)
            save(
                k + "_residuals",
                pd.DataFrame(
                    [
                        dict(
                            timestamp=x.index[i],
                            feature=n,
                            scaled=q["z"][i, j],
                            reconstructed=q["estimate"][i, j],
                            signed=q["residual"][i, j],
                            squared=q["squared"][i, j],
                            contribution=v[i, j],
                            percent=pca.percentages(q["squared"])[i, j],
                        )
                        for i in range(len(x))
                        for j, n in enumerate(x)
                    ]
                ),
                LOCAL,
            )
            for i in range(m["k"]):
                for j, n in enumerate(x):
                    add(
                        "pca_components",
                        component=i + 1,
                        feature=n,
                        loading=p.components_[i, j],
                        strength=abs(p.components_[i, j]),
                        variance=p.explained_variance_ratio_[i],
                        mean_residual=v[:, j].mean(),
                    )
        if f == "LR":
            alt, b = engine.values(x, ref)
            check(s, b, alt, 1e-10)
            for j, n in enumerate(x):
                add(
                    "logistic_regression_coefficients",
                    feature=n,
                    beta=m.coef_[0, j],
                    magnitude=abs(m.coef_[0, j]),
                    sign=np.sign(m.coef_[0, j]),
                    odds=np.exp(m.coef_[0, j]),
                    alternative_error=np.max(np.abs(s - b - alt.sum(1))),
                )
        if f == "RF":
            leaves = np.array([tree.predict_proba(x.values)[:, 1] for tree in m.estimators_])
            np.testing.assert_allclose(s, leaves.mean(0), atol=1e-12)
            imp = np.stack([tree.feature_importances_ for tree in m.estimators_])
            depth = [tree.tree_.max_depth for tree in m.estimators_]
            for j, n in enumerate(x):
                add(
                    "random_forest_feature_importance",
                    feature=n,
                    mdi=m.feature_importances_[j],
                    tree_mean=imp[:, j].mean(),
                    tree_sd=imp[:, j].std(),
                    splits=sum(np.sum(tree.tree_.feature == j) for tree in m.estimators_),
                    min_depth=min(depth),
                    max_depth=max(depth),
                    mean_depth=np.mean(depth),
                    distinct_vectors=len(np.unique(leaves.T, axis=0)),
                    distinct_scores=len(np.unique(s)),
                    mean_abs_shap=np.abs(v[:, j]).mean(),
                )
        if f == "XGB":
            boost = m.get_booster()
            assert boost.feature_names == list(x)
            objective = json.loads(boost.save_config())["learner"]["objective"]["name"]
            for j, n in enumerate(x):
                add(
                    "xgboost_feature_importance",
                    feature=n,
                    objective=objective,
                    rounds=boost.num_boosted_rounds(),
                    mean_abs_shap=np.abs(v[:, j]).mean(),
                    **{
                        t: boost.get_score(importance_type=t).get(n, 0)
                        for t in ["gain", "total_gain", "cover", "total_cover", "weight"]
                    },
                )
        err = [r["additivity_error"] for r in rows if r["additivity_error"] is not None]
        times.append(
            dict(
                model=k,
                family=f,
                n=len(x),
                dimensions=x.shape[1],
                method=engine.r["method"],
                space=engine.r["score_space"],
                inference_ms=1000 * inf / len(x),
                explanation_total_ms=rows[0]["runtime_ms"],
                rows_per_s=1000 / rows[0]["runtime_ms"],
                background=32 if f == "IF" else 0,
                rss_bytes=rss(),
                artifact_bytes=sum((ROOT / p).stat().st_size for p in engine.r["artifacts"]),
                max_error=max(err) if err else None,
                tolerance=engine.r["tolerance"],
            )
        )
        records.extend(rows)
        for p, h in engine.r["artifacts"].items():
            assert digest(ROOT / p) == h
    save("cases" + str(phase), records, LOCAL)
    files.append(LOCAL / f"cases{phase}.json")
    tables["timing" + str(phase)] = times
    for name, data in tables.items():
        folder = LOCAL if name.startswith("timing") else OUT
        save(name, pd.DataFrame(data), folder)
        files.append(folder / (name + ".csv"))
    if phase == 1:
        files.extend(
            OUT / (n + ".json")
            for n in [
                "environment_information",
                "architecture",
                "access_register",
                "background_registry",
                "explainability_registry",
                "explanation_scope",
            ]
        )
        files.extend([OUT / "sampling_manifest.csv", OUT / "feature_provenance.csv"])
    checkpoint(
        phase,
        ["1-3", "4-5", "6-9"][phase - 1],
        start,
        [
            f"{len(ids)} models, {len(records)} rows",
            "input digests, activation margins, score identities, unchanged artifacts",
            [
                "Z maxima and conditional lookup",
                "effective isolation depths and PCA inverse",
                "linear alternate reference, RF tree means, native SHAP reconstruction",
            ][phase - 1],
        ],
        files,
        "21 rows maximum per model, enriched development only",
    )
    print(phase, len(ids), len(records), now() - start)
