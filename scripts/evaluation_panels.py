"""Compact panels for aggregate evaluation."""

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.evaluation_final import OUT, e

COLORS = {"LR": "#1766a5", "RF": "#c45515", "XGB": "#087d68"}
BLUE, GOLD = "#225780", "#d48327"


def read(name):
    return pd.read_csv(OUT / (name + ".csv"))


def panels(title, n=2, rows=1):
    fig, axs = plt.subplots(
        rows, n, figsize=(6 * n, 4.4 * rows), layout="constrained", squeeze=False
    )
    fig.suptitle(title, fontsize=15, weight="bold", color="#18354a")
    for ax in axs.flat:
        ax.spines[["top", "right"]].set_visible(False)
    return axs.flat


def finish(name):
    plt.savefig(OUT / "plots" / (name + ".png"), dpi=240, facecolor="white")
    plt.close()


def heat(ax, d, title, div=False, fmt=".2f"):
    arr = d.to_numpy(float)
    lim = max(abs(np.nanmin(arr)), abs(np.nanmax(arr)), 1e-10)
    ax.imshow(
        arr, cmap="RdBu" if div else "Blues", vmin=-lim if div else 0, vmax=lim, aspect="auto"
    )
    for (i, j), v in np.ndenumerate(arr):
        ax.text(
            j,
            i,
            format(v, fmt) if np.isfinite(v) else "NA",
            ha="center",
            va="center",
            fontsize=9,
            color="white" if abs(v) > 0.62 * lim else "#162c39",
        )
    ax.set(
        xticks=range(len(d.columns)),
        xticklabels=d.columns,
        yticks=range(len(d)),
        yticklabels=d.index,
        title=title,
    )


def scatter(ax, d, x, y, xlabel, ylabel, title):
    for k, g in d.groupby("algorithm"):
        ax.scatter(g[x], g[y], s=45, alpha=0.72, color=COLORS[k], label=k)
    ax.set(xlabel=xlabel, ylabel=ylabel, title=title)
    ax.legend(fontsize=8)


def matrix(ax, d, title):
    labels = [
        "NOT_AVAILABLE",
        "NOT_VERIFIED",
        "PENDING_OWNER_APPROVAL",
        "PARTIALLY_VERIFIED",
        "VERIFIED_WITHIN_RESEARCH_SCOPE",
    ]
    for i, (label, status) in enumerate(d.items()):
        ax.scatter(
            labels.index(status),
            i,
            s=120,
            color=["#788594", "#b44223", GOLD, BLUE, "#087d68"][labels.index(status)],
        )
    ax.set(
        yticks=range(len(d)),
        yticklabels=list(d),
        xticks=range(5),
        xticklabels=["Absent", "Unverified", "Pending", "Partial", "Verified*"],
        xlim=(-0.5, 4.5),
        title=title,
    )
    ax.grid(alpha=0.18)
    ax.invert_yaxis()


def draw():
    (OUT / "plots").mkdir(exist_ok=True)
    a = read("anomaly_decision_matrix")
    b = a[a.scenario == "primary_full"].set_index("id")
    s = read("supervised_decision_matrix")
    c = s.query("support=='common' and event=='F3' and hours==24").copy()
    c["key"] = c.algorithm + " " + c.weight + "/" + c.configuration
    x, y, z, w = panels("09   |   F3 anomaly alerts · primary native support · 24 h", 2, 2)
    b.workload.plot.barh(ax=x, color=BLUE, xlabel="Unmatched episodes / monitored day")
    b[["matched", "unmatched"]].plot.barh(ax=y, stacked=True, color=[GOLD, BLUE], xlabel="Episodes")
    z.scatter(b.workload, b.measured_longest_s, c=b.detected.map({0: BLUE, 1: GOLD}), s=60)
    z.set(
        xlabel="Unmatched episodes / monitored day",
        ylabel="Longest warning (s)",
        title="Amber indicates event detection",
    )
    for m in (1, 5, 10):
        w.plot(b.workload.sort_values(), b.workload.sort_values() * m, label=f"{m} min / review")
    w.legend()
    w.set(xlabel="Unmatched episodes / monitored day", ylabel="Illustrative review minutes / day")
    finish("09_workload")
    t = read("generalization_comparison")
    g = t[t.support == "common"]
    x, y, z, w = panels(
        "10   |   Fold 1 (F2) to fold 2 (F3) · all horizons · common unless indicated", 2, 2
    )
    scatter(x, g, "F2_lift", "F3_lift", "F2 AP lift", "F3 AP lift", "Matched configurations")
    heat(
        y,
        100 * g.pivot_table(index="algorithm", columns="hours", values="delta_lift"),
        "Mean AP lift change (pp) by horizon (h)",
        True,
        ".3f",
    )
    heat(
        z,
        g.pivot_table(index="algorithm", columns="hours", values="F3_detected", aggfunc="sum"),
        "F3 detections / 4 by horizon (h) · F2 all zero",
        fmt=".0f",
    )
    for k, v in t.groupby("support"):
        h = v.groupby("hours").delta_workload.mean()
        w.plot(h.index, h, marker="o", label=k, ls="--" if k == "native" else "-")
    w.set(
        xlabel="Horizon (h)",
        ylabel="Mean change in unmatched episodes / day",
        title="Support curves nearly coincide",
    )
    w.legend()
    finish("10_transfer")
    x, y, z, w = panels("11   |   Support and score sensitivity · forecasts across horizons", 2, 2)
    vs = s.pivot(index="id", columns="support", values="lift")
    x.scatter(vs.native, 100 * (vs.common - vs.native), color=BLUE)
    x.set(xlabel="Native AP lift", ylabel="Common minus native lift (pp)")
    d = read("score_tie_analysis").query("event=='F2'")
    heat(
        y,
        100 * d.pivot_table(index="algorithm", columns="hours", values="mode_share"),
        "F2 native mean modal share (%) by horizon (h)",
    )
    q = read("sensitivity").query("support=='common' and contrast in ['B minus A','U minus B']")
    heat(
        z,
        100 * q.pivot_table(index="contrast", columns="hours", values="delta_lift"),
        "Mean lift change (pp) by horizon (h) · both folds",
        True,
        ".3f",
    )
    scatter(
        w,
        s[s.support == "native"].assign(loss=100 * s.availability_loss),
        "loss",
        "workload",
        "Unavailable rows (%)",
        "Unmatched episodes / day",
        "Native · both events",
    )
    finish("11_sensitivity")
    x, y = panels("11–12   |   Anomaly detectors · F3 common support and historical batch")
    a[a.support == "common"].pivot(index="id", columns="policy", values="workload").plot.barh(
        ax=x, color=[GOLD, BLUE], xlabel="Unmatched episodes / monitored day"
    )
    b.rows_per_second.plot.barh(ax=y, color=BLUE, xlabel="Rows / second · 32,768 common rows")
    finish("11_budget")
    x, y, z, w = panels(
        "12   |   Frozen forecast interfaces · fold 2 / F3 · 24 h · common evaluation", 2, 2
    )
    for ax, col, unit in [
        (x, "artifact_bytes", "Artifact bytes (log scale)"),
        (y, "train_s", "Historical fit (s)"),
        (z, "warm_single_ms", "Warm single call (ms)"),
    ]:
        c.set_index("key")[col].plot.barh(
            ax=ax, color=c.algorithm.map(COLORS), xlabel=unit, logx=ax == x
        )
    for hit, group in c.groupby("detected"):
        w.scatter(
            group.rows_per_s,
            group.workload,
            label="Detected" if hit else "Missed",
            marker="o" if hit else "x",
            color=group.algorithm.map(COLORS),
        )
    w.set(xlabel="Frozen batch rows / s (36 inputs)", ylabel="Unmatched episodes / day")
    w.legend(title="LR blue / RF orange / XGB green",fontsize=8,title_fontsize=8)
    finish("12_efficiency")
    x, y = panels("13   |   F3 · 24 h · common support · separate tasks · percentages")
    for ax, d, title in [
        (x, a[a.scenario == "primary_common"].set_index("id"), "Primary anomaly"),
        (y, c.set_index("key"), "Forecast · fold 2"),
    ]:
        heat(
            ax,
            100
            * d[["ap", "prevalence", "recall", "event_recall"]].rename(
                columns={
                    "recall": "Point",
                    "event_recall": "Event",
                    "prevalence": "Base",
                    "ap": "AP",
                }
            ),
            title,
        )
    finish("13_metrics")
    x, y = panels(
        "13   |   F3 forecasts · fold 2 · common support · 24 h · frontier projections"
    )
    p = read("pareto_analysis").query("scenario=='common' and event=='F3' and hours==24")
    for ax, col, label in [
        (x, "event_recall", "Event recall"),
        (y, "measured_longest_s", "Longest warning (s)"),
    ]:
        for k, d in p.groupby("status"):
            ax.scatter(
                d.workload,
                d[col],
                marker="D" if k == "frontier" else "x",
                label=k,
                s=60,
                color=d.algorithm.map(COLORS),
            )
        ax.set(xlabel="Unmatched episodes / monitored day", ylabel=label)
        ax.legend(title="LR blue / RF orange / XGB green",fontsize=8,title_fontsize=8)
    finish("13_frontier")
    x, y = panels("13–14   |   Operational evidence · *verified within research scope")
    matrix(x, read("acceptance_assessment").set_index("criterion").status, "Acceptance")
    matrix(y, read("independent_evidence_gaps").set_index("gap").status, "Evidence gaps")
    finish("14_gaps")
    x, y = panels("14   |   Evidence roles and proposed review sequence · unsigned")
    stages = json.loads((OUT / "prospective_protocol.json").read_bytes())["stages"]
    for i, label in enumerate(stages):
        x.text(
            0.05,
            0.93 - i * 0.116,
            f"{i+1}    {label}",
            transform=x.transAxes,
            color=BLUE,
            fontsize=11,
        )
    x.axis("off")
    matrix(
        y,
        json.loads((OUT / "deployment_readiness.json").read_bytes())["stages"],
        "Readiness · *research scope only",
    )
    finish("14_readiness")
    (x,) = panels("14   |   Historical roles", 1)
    roles = pd.DataFrame(
        [
            ["Train", "Evaluate", "—", "Locked"],
            ["Train", "Train", "Evaluate", "Locked"],
            ["History", "History", "Dev. calibration\n& review", "Published\nresearch"],
        ],
        index=["Fold 1", "Fold 2", "Anomaly"],
        columns=["F1", "F2", "F3", "F4"],
    )
    x.axis("off")
    tb = x.table(
        cellText=roles.values,
        colLabels=roles.columns,
        rowLabels=roles.index,
        loc="center",
        cellLoc="center",
    )
    tb.scale(0.92, 3)
    x.set_title("Documented events in chronological order\nEarlier exploration limits independence")
    finish("14_roles")


if __name__ == "__main__":
    sys.addaudithook(e.guard)
    draw()
