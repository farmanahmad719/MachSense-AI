"""Aggregate figures. Every supervised panel uses the stated support."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as dates
import pandas as pd
import numpy as np

BLUE, GREEN, RED, GOLD = "#184d78", "#087e78", "#bc443b", "#b47813"
COLORS = [BLUE, GREEN, GOLD, RED]
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "axes.titlepad": 10,
        "axes.axisbelow": True,
    }
)


def panels(n):
    return plt.subplots(1, n, figsize=(6.4 * n, 4.6), layout="constrained")


def finish(fig, folder, key, title):
    fig.suptitle(title, fontsize=14, fontweight="bold", color="#132e47")
    fig.savefig(folder / (key + ".png"), dpi=130, facecolor="white")
    plt.close(fig)


def heat(ax, d, title, fmt=".2f", signed=False):
    scale = np.nanmax(np.abs(d.values))
    img = ax.imshow(
        d,
        aspect="auto",
        cmap="RdBu" if signed else "YlGnBu",
        vmin=-scale if signed else 0,
        vmax=scale or 1,
    )
    ax.set_xticks(range(len(d.columns)), d.columns)
    ax.set_yticks(range(len(d)), d.index)
    for (i, j), v in np.ndenumerate(d.to_numpy()):
        ax.text(
            j,
            i,
            format(v, fmt) if np.isfinite(v) else "NA",
            ha="center",
            va="center",
            color="white" if abs(v) > 0.62 * scale else "#162635",
        )
    ax.set_title(title)
    return img


def bars(ax, data, title, ylabel):
    data.plot.bar(ax=ax, color=COLORS, rot=0, width=0.78)
    ax.set(title=title, ylabel=ylabel)
    ax.grid(axis="y", alpha=0.2)
    if isinstance(data, pd.DataFrame):
        ax.legend(fontsize=8, ncol=2)


def scatter(ax, d, x, y, xlabel, ylabel, group="algorithm"):
    for color, (key, g) in zip(COLORS, d.groupby(group)):
        ax.scatter(g[x], g[y], s=36, color=color, alpha=0.68, label=key)
    ax.set(xlabel=xlabel, ylabel=ylabel, title=f"{ylabel} vs {xlabel}")
    ax.grid(alpha=0.2)
    ax.legend(fontsize=8)


def populations(folder, fs, s):
    fig, (a, b) = panels(2)
    for i, (_, r) in enumerate(
        fs[fs.hours == 1].sort_values(["fold", "side"], ascending=[True, False]).iterrows()
    ):
        start, end = map(pd.Timestamp, [r.start, r.end])
        a.barh(
            i,
            (end - start).days,
            left=dates.date2num(start),
            color=BLUE if r.side == "train" else GREEN,
        )
        a.text(start + pd.Timedelta(days=1), i, r.events, color="white", va="center")
    a.set_yticks(range(4), ["Fold 1 train", "Fold 1 eval", "Fold 2 train", "Fold 2 eval"])
    a.xaxis.set_major_formatter(dates.DateFormatter("%b"))
    a.xaxis.set_major_locator(dates.MonthLocator())
    a.set(title="Expanding history and documented events", xlabel="2020, exclusive right boundary")
    d = s[s.support == "native"]
    f = d[d.configuration == "A"].pivot_table(index="event", columns="hours", values="prevalence")
    heat(b, 100 * f, "Eligible positives (%)", ".3f")
    b.set_xlabel("Forecast horizon (hours)")
    finish(fig, folder, "02_timeline", "Development chronology | F2 returns as training history")
    fig, axes = plt.subplots(2, 2, figsize=(14, 8), layout="constrained")
    d = s.assign(
        stratum=s.event + " / " + s.hours.astype(str) + "h",
        group=np.where(s.support == "native", s.configuration, "common"),
    )
    for ax, (k, title, mult) in zip(
        axes.flat,
        [
            ("scored", "Scorable rows", 1),
            ("coverage", "Availability (%)", 100),
            ("days", "Monitored days", 1),
            ("warning_fraction", "Warning coverage (%)", 100),
        ],
    ):
        t = d.pivot_table(index=["event", "hours"], columns="group", values=k) * mult
        t.index = [f"{ev} / {h}h" for ev, h in t.index]
        if k in ["scored", "days"]:
            bars(ax, t, "Evaluation support", title)
        else:
            heat(ax, t, title, ".3f")
    finish(
        fig,
        folder,
        "02_population",
        "Forecast support | A raw and B temporal are native; common is within event and horizon",
    )


def baselines(folder, b, z):
    d = b[b.support == "common"]
    fig, axes = panels(3)
    scatter(axes[0], d, "prevalence", "ap", "Local prevalence", "Average precision")
    axes[0].plot([0, 0.04], [0, 0.04], ls="--", color="gray")
    bars(
        axes[1],
        100 * d.pivot_table(index="hours", columns="algorithm", values="ap_lift"),
        "Mean lift across eight runs per bar",
        "AP lift (percentage points)",
    )
    f = d.groupby(["event", "hours"])[["always_accuracy", "always_event_recall"]].mean()
    f.index = [f"{e}/{h}h" for e, h in f.index]
    bars(
        axes[2],
        100
        * f.rename(columns={"always_accuracy": "Accuracy", "always_event_recall": "Event recall"}),
        "Always negative | event recall is zero",
        "Percent",
    )
    axes[2].tick_params(axis="x", rotation=35)
    finish(
        fig,
        folder,
        "03_baselines",
        "Forecast common support | constant ranking and always-negative decisions",
    )
    fig, (a, b) = panels(2)
    common = z[z.scenario == "primary_common"].set_index("id")
    for ax, k in [(a, "ap"), (b, "workload")]:
        bars(
            ax,
            common[k],
            "Global reference and comparators",
            "Average precision" if k == "ap" else "Unmatched episodes/day",
        )
        ax.axhline(common.loc["Global", k], color=RED, ls="--", label="Global")
        ax.legend()
    finish(fig, folder, "03_reference", "F3 anomaly reference | primary common support")


def anomaly(folder, z):
    fig, axes = plt.subplots(2, 2, figsize=(14, 8), layout="constrained")
    for ax, k, title in zip(
        axes.flat,
        ["ap", "auc", "workload", "warning_fraction"],
        ["Average precision", "ROC area", "Unmatched episodes/day", "Warning coverage (fraction)"],
    ):
        t = z.pivot(index="id", columns="scenario", values=k)
        bars(ax, t.filter(regex="primary") if k != "workload" else t, title, title)
    finish(
        fig,
        folder,
        "04_detectors",
        "F3 anomaly validation | full = native, common = eight-model intersection",
    )
    fig, (a, b) = panels(2)
    d = z.pivot(index="id", columns="scenario", values="detected")
    heat(a, d, "Detected (1) or missed (0) | F3", ".0f")
    a.tick_params(axis="x", rotation=18)
    for k, g in z[z.scenario == "primary_full"].dropna(subset=["lead_min"]).groupby("id"):
        b.scatter(g.workload, g.lead_min, label=k, s=62)
    b.legend()
    b.set(
        title="Matched primary native configurations",
        xlabel="Unmatched episodes/day",
        ylabel="Earliest lead (minutes)",
    )
    finish(
        fig,
        folder,
        "04_matches",
        "One documented event | primary and matched-budget diagnostic policies",
    )


def supervised(folder, s):
    for label, d in s.groupby("support"):
        fig, (a, b) = panels(2)
        for ax, k, title in [(a, "lift", "AP lift (percentage points)"), (b, "auc", "ROC area")]:
            f = d.pivot_table(index=["algorithm", "event"], columns="hours", values=k)
            f.index = [" / ".join(x) for x in f.index]
            heat(ax, f * (100 if k == "lift" else 1), title, ".3f", k == "lift")
            ax.set_xlabel("Forecast horizon (hours)")
        finish(
            fig,
            folder,
            "05_ranking_" + label,
            "Forecast " + label + " | four runs per mean, F2 and F3 are events",
        )
    fig, axes = plt.subplots(2, 2, figsize=(14, 8), layout="constrained")
    for ax, k, v, label in zip(
        axes.flat,
        ["configuration", "weight", "configuration", "algorithm"],
        ["ap", "ap", "coverage", "workload"],
        ["common", "common", "native", "common"],
    ):
        t = s[s.support == label].pivot_table(index=["event", "hours"], columns=k, values=v)
        t.index = [f"{e}/{h}h" for e, h in t.index]
        bars(
            ax,
            t,
            label + " mean by " + k,
            {"coverage": "Scorable fraction", "ap": "AP", "workload": "Unmatched episodes/day"}[v],
        )
        ax.tick_params(axis="x", rotation=25)
    finish(
        fig,
        folder,
        "05_contrasts",
        "Forecast strata | A raw, B temporal features; U unweighted, B balanced weights",
    )


def point_plots(folder, pt):
    d = pt[(pt.scope == "forecast_development") & (pt.support == "common")]
    fig, axes = panels(3)
    for ax, (family, g) in zip(
        axes,
        d[(d.fold == 2) & (d.hours == 1) & (d.weight == "U") & (d.configuration == "A")].groupby(
            "algorithm"
        ),
    ):
        r = g.iloc[0]
        heat(
            ax,
            pd.DataFrame(
                [[r.tn, r.fp], [r.fn, r.tp]],
                index=["Negative", "Positive"],
                columns=["Negative", "Positive"],
            ),
            family,
            "d",
        )
        ax.set(xlabel="Predicted class", ylabel="Observed class")
    finish(
        fig,
        folder,
        "06_confusion",
        "Raw decisions (rows) | F3, common 1h, unweighted A, all families",
    )
    fig, axes = plt.subplots(2, 2, figsize=(14, 9), layout="constrained")
    scatter(axes[0, 0], d, "recall", "precision", "Point recall", "Point precision")
    scatter(axes[0, 1], d, "accuracy", "balanced_accuracy", "Accuracy", "Balanced accuracy")
    axes[1, 0].boxplot([g.lift for _, g in d.groupby("hours")], tick_labels=["1", "6", "12", "24"])
    axes[1, 0].set(
        title="AP lift distribution", xlabel="Horizon (hours)", ylabel="AP minus prevalence"
    )
    t = d.pivot_table(index=["event", "hours"], columns="algorithm", values="fp")
    t.index = [f"{e}/{h}h" for e, h in t.index]
    bars(axes[1, 1], t, "Mean false positives per configuration", "Rows")
    axes[1, 1].tick_params(axis="x", rotation=25)
    finish(
        fig,
        folder,
        "06_points",
        "Forecast common support | 96 raw-decision summaries, no row pooling",
    )


def event_plots(folder, d, matrix, pt):
    fig, axes = plt.subplots(2, 3, figsize=(18, 9), layout="constrained")
    x = matrix.pivot(index=["algorithm", "configuration", "weight"], columns="hours", values="F3")
    x.index = ["/".join(r) for r in x.index]
    heat(axes[0, 0], x, "F3 detection (1) | F2 all missed", ".0f")
    axes[0, 0].set_xlabel("Horizon (hours)")
    n = d.groupby(["event", "algorithm"])[["detected", "missed"]].sum()
    n.index = ["/".join(r) for r in n.index]
    bars(axes[0, 1], n, "Outcomes by family", "Configurations")
    bars(
        axes[0, 2],
        d.pivot_table(index="hours", columns="event", values="detected", aggfunc="sum"),
        "Detection frequency per 12 configurations",
        "Configurations",
    )
    scatter(axes[1, 0], d, "unmatched", "matched", "Unmatched episodes", "Matched episodes")
    scatter(axes[1, 1], d, "event_recall", "episode_precision", "Event recall", "Episode precision")
    scatter(
        axes[1, 2],
        d.merge(pt[["id", "recall"]], on="id", validate="1:1"),
        "recall",
        "event_recall",
        "Point recall",
        "Event recall",
    )
    finish(
        fig,
        folder,
        "07_transfer",
        "Forecast native | two unique events, 48 configurations per event; matrix = family / features / weight",
    )


def leads(folder, w):
    d = w[(w.support == "native") & w.detected.eq(1) & w.scope.eq("forecast_development")]
    fig, axes = plt.subplots(2, 2, figsize=(14, 9), layout="constrained")
    for ax, (x, y, xl, yl) in zip(
        axes.flat,
        [
            ("lead_min", "measured_total_s", "Lead (min)", "Total active (s)"),
            ("matched", "measured_longest_s", "Matched episodes", "Longest active (s)"),
            ("warning_fraction", "lead_min", "Window coverage (fraction)", "Lead (min)"),
            ("workload", "lead_min", "Unmatched episodes/day", "Lead (min)"),
        ],
    ):
        scatter(ax, d, x, y, xl, yl)
    finish(
        fig,
        folder,
        "08_reliability",
        "F3 forecast native | matched configurations only, pooled display across horizons",
    )
    fig, axes = plt.subplots(2, 2, figsize=(14, 8), layout="constrained")
    a = w[(w.scenario == "primary_full") & w.detected.eq(1)].set_index("id")
    for j, (k, label) in enumerate(
        [("lead_min", "Lead (min)"), ("measured_longest_s", "Longest active (s)")]
    ):
        bars(axes[0, j], a[k], "Anomaly primary native", label)
        for color, (alg, g) in zip(COLORS, d.groupby("algorithm")):
            axes[1, j].scatter(g.hours, g[k], label=alg, color=color, alpha=0.7)
        axes[1, j].set(
            title="Supervised native", ylabel=label, xlabel="Horizon (hours)", xticks=[1, 6, 12, 24]
        )
        axes[1, j].legend()
    finish(
        fig, folder, "08_timing", "F3 matched warnings | separate tasks, F2 has no measured lead"
    )
