"""Matched comparisons, sensitivity and precursor evidence."""

import json
import numpy as np
import pandas as pd
import xgboost as xgb
from itertools import combinations
from scripts.xai_review import checkpoint, csv, inputs, now, rank, reference
from scripts.xai_samples import DEEP, LOCAL, OUT, SEED, save
from src.explainability import Explainer, SENS, TOL, _registry, check, registry_row, rf_values


def distribution(values):
    a = np.abs(values)
    return dict(
        mean_abs=a.mean(),
        median_abs=np.median(a),
        q10=np.quantile(a, 0.1),
        q90=np.quantile(a, 0.9),
        positive=(values > 0).mean(),
        negative=(values < 0).mean(),
        signed=values.mean(),
    )


def comparisons():
    start = now()
    rng = np.random.default_rng(SEED)
    tables = {}
    common = {}
    timing = pd.concat([csv("timing" + str(i), LOCAL) for i in range(1, 4)])
    records = sum([json.loads((LOCAL / f"cases{i}.json").read_bytes()) for i in range(1, 4)], [])

    def add(name, **kw):
        tables.setdefault(name, []).append(dict(model=k, **kw))

    for k, r in _registry().items():
        x, meta, bg = inputs(k)
        ref = reference(bg[:32])
        engine = Explainer(k)
        f = r["kind"]
        names = list(x)
        rows = [row for row in records if row["model_id"] == k]
        v = np.array([list(row["feature_contributions"].values()) for row in rows])
        g = np.array([list(row["sensor_group_contributions"].values()) for row in rows])
        features = names[: v.shape[1]]
        sensors = list(engine.groups)[: g.shape[1]]
        scores = np.array([row["score"] for row in rows])
        margins = scores - r["threshold"]
        shared = meta.shared_case.notna().values
        assert shared.sum() == 19
        common[k] = dict(
            names=features,
            values=np.abs(v[shared]).mean(0),
            sensors=sensors,
            groups=np.abs(g[shared]).mean(0),
            timestamps=list(meta.timestamp[shared]),
        )
        if f == "LR":
            common[k]["intrinsic"] = np.abs(engine.m.coef_[0])
            common[k]["sign"] = np.sign(engine.m.coef_[0])
        if f == "RF":
            common[k]["intrinsic"] = engine.m.feature_importances_
        if f == "XGB":
            common[k]["intrinsic"] = np.array(
                [engine.m.get_booster().get_score(importance_type="gain").get(n, 0) for n in names]
            )
        for i, row in enumerate(rows):
            add(
                "local_explanation_summary",
                timestamp=meta.timestamp[i],
                segment=meta.segment[i],
                event=meta.event[i],
                case=meta.case[i],
                state=meta.state[i],
                episode=meta.episode[i],
                method=r["method"],
                space=r["score_space"],
                hours=r["horizon_hours"],
                score=scores[i],
                threshold=r["threshold"],
                margin=margins[i],
                nearest=i == np.abs(margins).argmin(),
                available=True,
                base=row["base_value"],
                dominant=features[np.abs(v[i]).argmax()],
                effect=v[i, np.abs(v[i]).argmax()],
                activation=row["alert_active"],
                input_hash=meta.input_hash[i],
                lead_min=meta.lead_min[i],
            )
        for population, mask in (
            [("shared", shared)]
            + [(a, meta.case.eq(a).values) for a in meta.case.unique()]
            + [("state " + a, meta.state.eq(a).values) for a in meta.state.unique()]
        ):
            for a, labels, name in [
                (v, features, "feature_attribution"),
                (g, sensors, "sensor_family_attribution"),
            ]:
                mean = np.abs(a[mask]).mean(0)
                for j, label in enumerate(labels):
                    activity = (
                        np.abs(v[mask][:, engine.groups[label]]).sum(1).mean()
                        if name.startswith("sensor") and f not in ["IF", "State", "Global"]
                        else None
                    )
                    add(
                        name,
                        population=population,
                        n=int(mask.sum()),
                        feature=label,
                        family=f,
                        space=r["score_space"],
                        event=r["evaluated_event"],
                        hours=r["horizon_hours"],
                        rank=pd.Series(mean).rank(ascending=False).iloc[j],
                        activity=activity,
                        **distribution(a[mask, j]),
                    )
        temporal = np.array([n not in SENS for n in features])
        for pop in ["normal", "precursor"]:
            mask = meta.shared_case.eq(pop)
            mag = np.abs(v[mask]).mean(0)
            add(
                "temporal_attribution",
                family=f,
                hours=r["horizon_hours"],
                event=r["evaluated_event"],
                population=pop,
                temporal_features=temporal.sum(),
                temporal_share=mag[temporal].sum() / mag.sum() if mag.sum() else None,
            )
        # Repeat exact method on the original batch.
        repeat, _ = engine.values(x, ref if f == "IF" else None)
        np.testing.assert_allclose(v, repeat, atol=TOL[f], rtol=0)

        def compare(tag, a, b, level="feature"):
            for i, (l, h) in enumerate(zip(a, b)):
                rho, tau, jac = rank(l, h)
                add(
                    "explanation_stability",
                    family=f,
                    experiment=tag,
                    level=level,
                    timestamp=x.index[i],
                    spearman=rho,
                    kendall=tau,
                    jaccard=jac,
                    max_change=np.max(np.abs(l - h)),
                )

        compare("repeat", v, repeat)
        if k not in DEEP:
            continue
        first = x.iloc[:8]
        probe = first.copy()
        probe.iloc[:, 0] += bg.iloc[:32, 0].std() * 0.001
        pv, _ = engine.values(probe, ref if f == "IF" else None)
        compare("smooth", v[:8], pv)
        if f not in ["IF", "Global", "State"]:

            def collapse(a):
                return np.column_stack([a[:, idx].sum(1) for idx in engine.groups.values()])

            compare("smooth", g[:8], collapse(pv), "sensor")
        if f in ["LR", "IF", "RF", "XGB"]:
            alt = []
            for j in range(2):
                b = bg.iloc[32 * j : 32 * j + 32]
                tick = now()
                if f in ["LR", "IF"]:
                    a, base = engine.values(first, reference(b))
                else:
                    import shap

                    expl = shap.TreeExplainer(
                        engine.m, data=b, feature_perturbation="interventional", model_output="raw"
                    )
                    a = expl.shap_values(first, check_additivity=True)
                    if f == "RF":
                        a = rf_values(a, len(first), len(names), engine.m.classes_)
                        base = expl.expected_value[1]
                    else:
                        base = expl.expected_value
                error = check(scores[:8], base, a, TOL[f]) if base is not None else None
                add(
                    "background_audit",
                    draw=j,
                    kind="median" if f in ["LR", "IF"] else "interventional",
                    rows=8,
                    background=32,
                    elapsed_s=now() - tick,
                    error=None if error is None else error.max(),
                )
                alt.append(a)
            compare("background", *alt)
            if f != "IF":
                compare("background", collapse(alt[0]), collapse(alt[1]), "sensor")
            if f == "IF":
                compare(
                    "quartile",
                    *[engine.values(first, reference(bg[:32], q))[0] for q in [0.25, 0.75]],
                )
        if f in ["XGB", "RF"]:
            if f == "XGB":
                inter = engine.m.get_booster().predict(
                    xgb.DMatrix(first, nthread=1), pred_interactions=True
                )[:, :-1, :-1]
            else:
                inter = shap.TreeExplainer(
                    engine.m, feature_perturbation="tree_path_dependent"
                ).shap_interaction_values(first)[:, :, :, 1]
            np.testing.assert_allclose(inter.sum(2), v[:8], atol=TOL[f], rtol=0)
            np.testing.assert_allclose(inter, inter.transpose(0, 2, 1), atol=TOL[f], rtol=0)
            for j, n in enumerate(names):
                for l, h in enumerate(names):
                    add(
                        "feature_interaction_summary",
                        feature=n,
                        other=h,
                        mean_abs=np.abs(inter[:, j, l]).mean(),
                        correlation=bg[n].corr(bg[h]),
                    )
        # Separate diagnostics on complete training-reference replacements.
        altered = []
        log = []
        for i in range(8):
            order = np.argsort(-np.abs(v[i]), kind="stable")
            for label, idx in [
                ("high", [order[0]]),
                ("low", [order[-1]]),
                ("random", [rng.integers(len(features))]),
                ("family", engine.groups[sensors[np.abs(g[i]).argmax()]]),
            ]:
                b = first.iloc[i].copy()
                b.iloc[idx] = ref.iloc[idx]
                altered.append(b)
                log.append((i, label, idx))
        changed = engine.score(pd.DataFrame(altered))
        for score, (i, label, idx) in zip(changed, log):
            add(
                "faithfulness_analysis",
                timestamp=x.index[i],
                strategy=label,
                features=",".join(names[j] for j in idx),
                original=scores[i],
                modified=score,
                difference=scores[i] - score,
                reference=meta.source[i] + "0 median",
                valid=True,
                risk="hybrid inputs may violate dependence",
            )
    for k, l in combinations(common, 2):
        r, t = registry_row(k), registry_row(l)
        a, b = common[k], common[l]
        keys = ["kind", "training_fold", "horizon_hours", "feature_set", "weighting"]
        diff = [c for c in keys if r.get(c) != t.get(c)]
        if a["timestamps"] == b["timestamps"]:
            u = [s for s in a["sensors"] if s in b["sensors"]]
            x1, x2 = [np.array([j["groups"][j["sensors"].index(s)] for s in u]) for j in [a, b]]
            rho, tau, jac = rank(x1, x2)
            add(
                "cross_model_agreement",
                other=l,
                event=r["evaluated_event"],
                same_horizon=r["horizon_hours"] == t["horizon_hours"],
                sensors=len(u),
                spearman=rho,
                kendall=tau,
                jaccard=jac,
            )
        if "training_fold" not in r or "training_fold" not in t or len(diff) != 1:
            continue
        u = [n for n in a["names"] if n in b["names"]]
        for metric in ["values", "intrinsic"]:
            if metric == "intrinsic" and diff == ["kind"]:
                continue
            left, right = [np.array([j[metric][j["names"].index(n)] for n in u]) for j in [a, b]]
            rho, tau, jac = rank(left, right)
            flips = None
            if "sign" in a and "sign" in b:
                flips = sum(
                    a["sign"][a["names"].index(n)] * b["sign"][b["names"].index(n)] < 0 for n in u
                )
            add(
                "configuration_stability",
                other=l,
                family=r["kind"],
                coordinate=diff[0],
                metric=metric,
                spearman=rho,
                kendall=tau,
                jaccard=jac,
                sign_reversals=flips,
                same_timestamps=a["timestamps"] == b["timestamps"],
            )
    tables["computational_metrics"] = timing.to_dict("records")
    for n, rows in tables.items():
        save(n, pd.DataFrame(rows))
    checkpoint(
        4,
        "10-13",
        start,
        [
            "repeat equivalence",
            "shared timestamp alignment",
            "background additivity",
            "interaction symmetry and row sums",
            "valid perturbations",
        ],
        [OUT / (n + ".csv") for n in tables],
        "secondary checks on eight state-enriched normal cases per structural representative",
    )
