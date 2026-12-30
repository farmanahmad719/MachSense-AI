"""Step 10. Read archived evidence only. No estimator loading or inference."""

import json
from itertools import product
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from sklearn.metrics import roc_auc_score
from scripts.notebook06_archive import BASE, ROOT, digest, verify

OUT = BASE / "steps_10_12/v1"
PRE = BASE / "ranking_comparison/v1"
PLAN = BASE / "ranking_protocol/v1/settings.json"
ALG = {"LR": "logistic_regression", "RF": "random_forest", "XGB": "xgboost"}
AUDIT = "f3b83830e8f0216343bcd62498f504990de93f6676be88f1b5bdb25c5a75d754"


def read(path):
    return json.loads(path.read_bytes())


def require(ok, label):
    if not ok:
        raise ValueError(label)


def inspect_scores(y, s):
    """Group exact native values. Every member of a tie gets the same inclusive precision."""
    require(
        len(y) == len(s) and np.isfinite(s).all() and set(np.unique(y)) == {0, 1}, "score support"
    )
    values, idx, n = np.unique(s, return_inverse=True, return_counts=True)
    pos = np.bincount(idx, weights=y)
    precision = np.cumsum(pos[::-1])[::-1] / np.cumsum(n[::-1])[::-1]
    mode = int(n.argmax())
    row = dict(
        distinct=len(n),
        dtype=str(s.dtype),
        rounded4_distinct=len(np.unique(s.astype(float).round(4))),
        repeated_rows=int(n[n > 1].sum()),
        repeated_fraction=n[n > 1].sum() / len(y),
        tie_groups=int((n > 1).sum()),
        largest=int(n[mode]),
        mode=float(values[mode]),
        mode_share=n[mode] / len(y),
        mode_pos=int(pos[mode]),
        mode_neg=int(n[mode] - pos[mode]),
        constant=len(n) == 1,
        dominant99=n[mode] >= 0.99 * len(y),
        ap_check=np.dot(precision, pos) / y.sum(),
        auc_check=roc_auc_score(y, s),
    )
    for label, a in [("all", s), ("positive", s[y == 1]), ("negative", s[y == 0])]:
        for q, v in zip(
            [0, 1, 5, 25, 50, 75, 95, 99, 100],
            np.quantile(a.astype(float), [0, 0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 1]),
        ):
            row[f"{label}_p{q}"] = float(v)
    return row, precision[idx[y == 1]]


def verify_runs():
    historical = verify()
    require(digest(PRE / "audit.json") == AUDIT, "audit")
    audit = read(PRE / "audit.json")
    require(audit["historical"] == historical and digest(PLAN) == audit["protocol"], "protocol")
    for rel, h in audit["sha256"].items():
        require(digest(ROOT / rel) == h, rel)
    plan = read(PLAN)
    df = pd.read_csv(PRE / "comparison.csv").set_index("id", verify_integrity=True)
    require(len(df) == 96, "grid")
    counts = pd.read_csv(BASE / "steps_04_06/v1/feature_availability.csv").set_index(
        ["fold", "side", "hours", "configuration"]
    )
    records = {}
    hashes = {}
    for alg, i, h, k, w in product(ALG, [1, 2], [1, 6, 12, 24], "AB", "UB"):
        key = f"{alg}-{w}-F{i}-{h}h-{k}"
        rel = ALG[alg] + "/v1"
        meta = BASE / rel / (key + ".json")
        r = read(meta)
        fold = plan["folds"]["folds"][i - 1]
        require(
            [
                r[p]
                for p in [
                    "id",
                    "algorithm",
                    "fold",
                    "hours",
                    "configuration",
                    "weight",
                    "features",
                    "protocol",
                    "status",
                    "parity",
                    "train_events",
                    "eval_events",
                ]
            ]
            == [
                key,
                alg,
                i,
                h,
                k,
                w,
                plan["features"][k],
                audit["protocol"],
                "complete",
                True,
                "/".join(fold["train_events"]),
                fold["evaluation_event"],
            ],
            key,
        )
        for side, prefix in [("train", "train"), ("evaluation", "eval")]:
            ref = counts.loc[i, side, h, k]
            require(
                [r[prefix + "_" + p] for p in ("n", "pos", "neg")]
                == [ref.ready, ref.positive, ref.negative],
                key,
            )
        params = plan["parameters"][alg].copy()
        neg, pos = r["train_neg"], r["train_pos"]
        if alg == "XGB":
            params.update(scale_pos_weight=neg / pos if w == "B" else 1.0)
        else:
            params.update(
                class_weight=(
                    {"0": (neg + pos) / (2 * neg), "1": (neg + pos) / (2 * pos)}
                    if w == "B"
                    else None
                )
            )
        require(params == r["parameters"], key)
        for field in [
            "algorithm",
            "fold",
            "hours",
            "configuration",
            "weight",
            "eval_events",
            "train_events",
            "eval_n",
            "train_n",
        ]:
            require(r[field] == df.loc[key, field], key)
        for field in [
            "ap",
            "auc",
            "lift",
            "ratio",
            "prevalence",
            "available_pct",
            "window_pct",
            "bytes",
            "train_s",
            "throughput",
        ]:
            require(np.isclose(r[field], df.loc[key, field], atol=1e-14, rtol=1e-12), key)
        folder = ROOT / "models/failure_prediction" / rel / key / r["attempt"]
        expected = {"evaluation.npz", "model.ubj" if alg == "XGB" else "model.joblib"}
        if alg == "LR":
            expected.add("scale.joblib")
        require(set(r["hashes"]) == expected, key)
        for name, hsh in r["hashes"].items():
            path = folder / name
            require(digest(path) == hsh, key)
            hashes[path.relative_to(ROOT).as_posix()] = hsh
        records[key] = (r, folder / "evaluation.npz")
    return df, records, hashes, plan


def audit_scores():
    df, records, hashes, plan = verify_runs()
    events = pd.read_csv(
        BASE / "steps_04_06/v1/fold_coverage.csv", parse_dates=["Failure_start"]
    ).set_index("Event")
    stats, parts, stability = [], [], []
    aligned = {}
    from sklearn.metrics import average_precision_score

    for key, (r, path) in records.items():
        i, h, k = r["fold"], r["hours"], r["configuration"]
        fold = plan["folds"]["folds"][i - 1]
        with np.load(path, allow_pickle=False) as z:
            s, y, t = z["s"], z["y"], z["time"]
        require(
            len(y) == r["eval_n"]
            and y.sum() == r["eval_pos"]
            and (t[1:] > t[:-1]).all()
            and t[0] >= np.datetime64(fold["evaluation_start"])
            and t[-1] + np.timedelta64(h, "h") < np.datetime64(fold["evaluation_end"]),
            key,
        )
        a, b = aligned.setdefault((i, h, k), (t, y))
        require(np.array_equal(t, a) and np.array_equal(y, b), key)
        row, precision = inspect_scores(y, s)
        np.testing.assert_allclose(
            [row["ap_check"], row["auc_check"]], [r["ap"], r["auc"]], atol=1e-12, rtol=0
        )
        stats.append(dict(id=key, **row))
        start = events.loc[r["eval_events"], "Failure_start"].iloc[0].to_datetime64()
        age = (start - t[y == 1]) / np.timedelta64(1, "s") / 3600
        require(((age > 0) & (age <= h)).all(), key)
        for lo, hi in [(0, 1), (1, 6), (6, 12), (12, 24)]:
            if hi > h:
                continue
            take = (age > lo) & (age <= hi)
            parts.append(
                dict(
                    id=key,
                    from_hours=lo,
                    to_hours=hi,
                    n=int(take.sum()),
                    mean_inclusive_precision=precision[take].mean(),
                    ap_contribution=precision[take].sum() / len(age),
                    median_score=np.median(s[y == 1][take]),
                )
            )
        if k == "B":
            a, b = aligned[i, h, "A"]
            ix = np.searchsorted(a, t)
            require(np.array_equal(a[ix], t) and np.array_equal(b[ix], y), key)
            raw = key[:-1] + "A"
            with np.load(records[raw][1]) as z:
                for name, scores in [(raw, z["s"][ix]), (key, s)]:
                    np.testing.assert_allclose(
                        [
                            len(t),
                            y.mean(),
                            average_precision_score(y, scores),
                            roc_auc_score(y, scores),
                        ],
                        df.loc[
                            name, ["common_n", "common_prevalence", "common_ap", "common_auc"]
                        ].astype(float),
                        atol=1e-12,
                        rtol=0,
                    )
        if i == 2:
            first = records[key.replace("-F2-", "-F1-")][0]
            x, y2 = [pd.Series(item["effects"]) for item in (first, r)]
            stability.append(
                dict(
                    id=key,
                    rank_correlation=x.abs().rank().corr(y2.abs().rank()),
                    first_top=x.abs().idxmax(),
                    second_top=y2.abs().idxmax(),
                    changed_top=x.abs().idxmax() != y2.abs().idxmax(),
                    sign_flips=int((x * y2 < 0).sum()) if r["algorithm"] == "LR" else None,
                    features=len(x),
                )
            )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "artifact_hashes.json").write_text(json.dumps(hashes, indent=2))
    d = df.join(pd.DataFrame(stats).set_index("id"))
    d.to_csv(OUT / "scores.csv")
    pd.DataFrame(parts).to_csv(OUT / "ap_components.csv", index=False)
    pd.DataFrame(stability).to_csv(OUT / "stability.csv", index=False)
    return d


def contrasts(d):
    """Matched descriptive differences. No reorientation or selection."""
    keys = ["algorithm", "fold", "hours", "configuration", "weight"]
    rows = []
    for axis, pairs in dict(
        algorithm=[("LR", "RF"), ("LR", "XGB"), ("RF", "XGB")],
        fold=[(1, 2)],
        hours=[(1, 6), (6, 12), (12, 24)],
        configuration=[("A", "B")],
        weight=[("U", "B")],
    ).items():
        idx = [k for k in keys if k != axis]
        for left, right in pairs:
            a, b = [d[d[axis] == v].set_index(idx).sort_index() for v in [left, right]]
            require(a.index.equals(b.index), "match")
            c = (
                b[
                    [
                        "ap",
                        "auc",
                        "lift",
                        "ratio",
                        "common_ap",
                        "common_auc",
                        "common_lift",
                        "common_ratio",
                    ]
                ]
                - a[
                    [
                        "ap",
                        "auc",
                        "lift",
                        "ratio",
                        "common_ap",
                        "common_auc",
                        "common_lift",
                        "common_ratio",
                    ]
                ]
            )
            c["axis"] = axis
            c["contrast"] = f"{right} minus {left}"
            rows.append(c.reset_index())
    result = pd.concat(rows, ignore_index=True)
    result.to_csv(OUT / "matched.csv", index=False)
    return result


def figures(d):
    bands = pd.read_csv(OUT / "ap_components.csv").join(
        d[["prevalence", "fold", "hours", "algorithm"]], on="id"
    )
    bands["relative"] = bands.mean_inclusive_precision / bands.prevalence
    fig = Figure(figsize=(12, 5), layout="constrained")
    axes = fig.subplots(1, 2)
    colors = ["#1b658f", "#be512f", "#16806f"]
    for color, (name, g) in zip(colors, d.groupby("algorithm")):
        axes[0].scatter(g.distinct, 100 * g.mode_share, s=23, alpha=0.65, color=color, label=name)
    axes[0].set(
        xscale="log",
        xlabel="Distinct stored values (log scale)",
        ylabel="Largest exact tie (% of rows)",
        title="Native scores · all 96 runs",
    )
    axes[0].legend()
    rf = d.query("algorithm=='RF' and hours==1").sort_values(["configuration", "weight", "fold"])
    labels = []
    for j, ((k, w), g) in enumerate(rf.groupby(["configuration", "weight"])):
        axes[1].plot(
            [1, 2], g.mode_share * 100, marker="o", label=f"{k} / {w}", ls=["-", "--", ":", "-."][j]
        )
    axes[1].set(
        xticks=[1, 2],
        xticklabels=["Fold 1 · F2", "Fold 2 · F3"],
        title="One-hour forest · feature set / weight",
        ylabel="Largest exact tie (% of rows)",
        ylim=(-2, 105),
    )
    axes[1].legend(title="U plain · B balanced")
    fig.savefig(OUT / "ties.png", dpi=120)
    fig = Figure(figsize=(12, 5), layout="constrained")
    axes = fig.subplots(1, 2, sharey=True)
    for i, ax in enumerate(axes, 1):
        g = bands.query("hours==24 and fold==@i")
        for j, (alg, group) in enumerate(g.groupby("algorithm")):
            for key, run in group.groupby("id"):
                ax.plot(
                    range(4),
                    run.relative,
                    marker=".",
                    color=colors[j],
                    alpha=0.72,
                    label=alg if key == group.id.min() else None,
                )
        ax.axhline(1, ls="--", color="gray", label="Prevalence")
        ax.set(
            xticks=range(4),
            xticklabels=["0–1", "1–6", "6–12", "12–24"],
            xlabel="Hours before documented start",
            title=f"Fold {i} · F{i+1} · four set/weight pairs per family",
        )
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Mean precision at positive ranks / native prevalence")
    fig.suptitle("24-hour ranking · ties included in full at each positive rank")
    fig.savefig(OUT / "bands.png", dpi=120)


def one_hour(records):
    rows = []
    for key, (r, path) in records.items():
        if r["algorithm"] != "RF" or r["hours"] != 1:
            continue
        with np.load(path) as z:
            y, s, t = z["y"], z["s"], z["time"]
        _, prec = inspect_scores(y, s)
        # Equal chronological blocks of documented positives. Scores remain in native order.
        for j, ix in enumerate(np.array_split(np.arange(len(prec)), 6), 1):
            times = t[y == 1][ix]
            rows.append(
                dict(
                    id=key,
                    block=j,
                    start=times.min(),
                    end=times.max(),
                    n=len(ix),
                    precision_mean=prec[ix].mean(),
                    ap_share=prec[ix].sum() / prec.sum(),
                )
            )
    pd.DataFrame(rows).to_csv(OUT / "forest_blocks.csv", index=False)


if __name__ == "__main__":
    d = audit_scores()
    contrasts(d)
    figures(d)
    one_hour(verify_runs()[1])
