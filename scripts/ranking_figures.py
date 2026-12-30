"""Paired development comparisons and grouped Notebook 06 figures."""

import json
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from sklearn.metrics import precision_recall_curve, roc_curve
from scripts.ranking_runs import directory, storage
from scripts.forecast_ranking import BASE, NAMES, HOURS, ranking, SETS

OUT = BASE / "ranking_comparison/v1"
COLORS = dict(LR="#1764ab", RF="#cb5427", XGB="#07846b")
KEY = ["algorithm", "fold", "hours", "weight"]
STYLES = {"AU": "-", "AB": "--", "BU": ":", "BB": "-."}


def read(alg):
    df = pd.read_csv(directory(alg) / "results.csv")
    assert len(df) == 32 and df.status.eq("complete").all()
    return df


def diagnostics(alg):
    df = read(alg)
    records = [json.loads((directory(alg) / (key + ".json")).read_bytes()) for key in df.id]
    matrix = pd.DataFrame([r["effects"] for r in records], columns=SETS["B"])
    matrix.index = [
        f"F{r['fold']}  {r['hours']:2}h  {r['configuration']}/{r['weight']}" for r in records
    ]
    matrix.to_csv(directory(alg) / "effects.csv")
    fig = Figure(figsize=(10, 10), layout="constrained")
    ax = fig.subplots()
    lim = np.nanmax(abs(matrix.to_numpy()))
    im = ax.imshow(
        matrix,
        aspect="auto",
        cmap="RdBu_r" if alg == "LR" else "viridis",
        vmin=-lim if alg == "LR" else 0,
        vmax=lim,
    )
    ax.set_xticks(range(12), matrix.columns, rotation=40, ha="right")
    ax.set_yticks(range(32), matrix.index, fontsize=8)
    ax.axhline(15.5, color="black")
    ax.set_title(
        dict(
            LR="Standardized coefficients",
            RF="Normalized impurity decrease",
            XGB="Mean gain per split",
        )[alg]
        + "   |   fold · horizon · set / weight"
    )
    fig.colorbar(im, ax=ax, shrink=0.6)
    fig.savefig(directory(alg) / "effects.png", dpi=115)
    return matrix, records


def panels(title, ylabel, rows=2, cols=4):
    fig = Figure(figsize=(13, 2.8 * rows + 0.8), layout="constrained")
    axes = fig.subplots(rows, cols, squeeze=False, sharey="row")
    fig.suptitle(title, fontsize=14)
    fig.supylabel(ylabel, fontsize=10)
    return fig, axes


def export(fig, axes, name, xlabel):
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=min(7, len(labels)), fontsize=8)
    fig.supxlabel(xlabel, fontsize=10)
    for ax in axes.flat:
        ax.grid(alpha=0.18)
        ax.tick_params(labelsize=8)
    fig.savefig(OUT / (name + ".png"), dpi=115)


def paired(df):
    curves = {
        name: panels(title, y)
        for name, title, y in [
            ("pr", "Precision–recall · native evaluation rows", "Precision"),
            ("roc", "ROC · native evaluation rows", "True positive rate"),
        ]
    }
    rows = []
    shared = {}
    for key, g in df.groupby(KEY):
        a, b = g.sort_values("configuration").itertuples(index=False)

        def load(r):
            with np.load(storage(r.algorithm, r.id) / r.attempt / "evaluation.npz") as f:
                return f["time"], f["y"], f["s"]

        ta, ya, sa = load(a)
        tb, yb, sb = load(b)
        ix = np.searchsorted(ta, tb)
        assert np.array_equal(ta[ix], tb) and np.array_equal(ya[ix], yb)
        for r, time, y, s, common in [(a, ta, ya, sa, sa[ix]), (b, tb, yb, sb, sb)]:
            cohort = (r.fold, r.hours, r.configuration)
            reference = shared.setdefault(cohort, (time, y))
            assert all(np.array_equal(u, v) for u, v in zip(reference, (time, y)))
            rows.append(
                dict(
                    id=r.id,
                    common_n=len(tb),
                    **{"common_" + p: v for p, v in ranking(yb, common).items()},
                )
            )
            precision, recall, _ = precision_recall_curve(y, s)
            fp, tp, _ = roc_curve(y, s)
            for name, xv, yv in [("pr", recall, precision), ("roc", fp, tp)]:
                ax = curves[name][1][r.fold - 1, HOURS.index(r.hours)]
                ax.set_title(f"Fold {r.fold} · {r.eval_events} · {r.hours}h", fontsize=10)
                # Keep endpoints and sample in curve order for display only.
                take = np.linspace(0, len(xv) - 1, min(len(xv), 2000), dtype=int)
                ax.plot(
                    xv[take],
                    yv[take],
                    STYLES[r.configuration + r.weight],
                    color=COLORS[r.algorithm],
                    lw=1.1,
                    label=f"{r.algorithm} {r.configuration}/{r.weight}",
                )
                if r.algorithm == "LR" and r.weight == "U" and r.configuration == "A":
                    if name == "pr":
                        ax.axhline(r.prevalence, color="grey", lw=0.8, label="A prevalence")
                    else:
                        ax.plot([0, 1], [0, 1], color="grey", lw=0.8, label="Chance")
    for name, (fig, axes) in curves.items():
        export(
            fig,
            axes,
            name,
            ("Recall" if name == "pr" else "False positive rate")
            + "   ·   legend shows algorithm and set / weight",
        )
    return df.merge(pd.DataFrame(rows), on="id", validate="1:1")


def lines(df, field, title, label, filename):
    fig, axes = panels(title, label)
    for (fold, k, w), g in df.groupby(["fold", "configuration", "weight"]):
        ax = axes[fold - 1, list(STYLES).index(k + w)]
        ax.set_title(f"Fold {fold} · F{fold+1} · set {k} · {w}", fontsize=10)
        for alg, d in g.groupby("algorithm"):
            ax.plot(range(4), d.sort_values("hours")[field], ".-", color=COLORS[alg], label=alg)
        ax.set_xticks(range(4), HOURS)
        if field == "ap":
            ax.plot(
                range(4), d.sort_values("hours").prevalence, "--", color="grey", label="Prevalence"
            )
        elif field in ("auc", "lift"):
            ax.axhline(0.5 if field == "auc" else 0, color="grey", ls="--", label="Constant")
        else:
            ax.set_yscale("log")
    export(fig, axes, filename, "Prediction horizon (hours) · U unweighted, B balanced")


def differences(df):
    for col, order, fields, name, title in [
        ("weight", ["U", "B"], ["ap", "auc"], "weights", "Balanced minus unweighted · native"),
        (
            "configuration",
            ["A", "B"],
            ["ap", "common_ap"],
            "sets",
            "Temporal minus raw · native and shared timestamps",
        ),
        ("fold", [1, 2], ["ap", "auc"], "folds", "Fold 2 (F3) minus fold 1 (F2) · native"),
    ]:
        idx = [p for p in KEY + ["configuration"] if p != col]
        wide = df.pivot(index=idx, columns=col, values=fields)
        delta = (
            wide.xs(order[1], axis=1, level=1) - wide.xs(order[0], axis=1, level=1)
        ).reset_index()
        delta.to_csv(OUT / (name + ".csv"), index=False)
        facets = [p for p in idx if p not in ["algorithm", "hours"]]
        fig, axes = panels(title, "Difference")
        for j, (keys, g) in enumerate(delta.groupby(facets, sort=False)):
            for ax, field in zip(axes[:, j], fields):
                ax.set_title(
                    " · ".join(f"{p} {v}" for p, v in zip(facets, keys)) + " · " + field.upper(),
                    fontsize=9,
                )
                ax.axhline(0, color="grey", lw=0.8)
                for alg, d in g.groupby("algorithm"):
                    ax.plot(
                        range(4), d.sort_values("hours")[field], ".-", color=COLORS[alg], label=alg
                    )
                ax.set_xticks(range(4), HOURS)
        export(fig, axes, name, "Horizon (hours)")


def comparison():
    OUT.mkdir(exist_ok=True, parents=True)
    df = paired(pd.concat([read(a) for a in NAMES], ignore_index=True))
    df.to_csv(OUT / "comparison.csv", index=False)
    for field, title, label in [
        ("ap", "Average precision", "AP"),
        ("auc", "ROC area", "ROC-AUC"),
        ("lift", "AP minus prevalence", "Absolute difference"),
        ("train_s", "Training time", "Seconds"),
        ("throughput", "Batch scoring throughput", "Rows per second"),
        ("bytes", "Serialized estimator and preprocessing", "Bytes"),
    ]:
        lines(df, field, title, label, field)
    differences(df)
    return df
