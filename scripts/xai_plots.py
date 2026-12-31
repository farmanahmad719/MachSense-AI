"""Bounded diagnostics. Panels keep each family's score units separate."""

import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scripts.xai_review import csv, inputs
from scripts.xai_samples import LOCAL, OUT





D = OUT / "plots"
COL = dict(
    Global="#214f83",
    State="#ad5825",
    IF="#8252a0",
    PCA="#087f74",
    LR="#2469a1",
    RF="#c35a16",
    XGB="#087461",
)


def panels(title, n=2, h=5):
    fig, ax = plt.subplots(1, n, figsize=(7 * n, h), layout="constrained", squeeze=False)
    fig.suptitle(title, fontsize=15, color="#153653", weight="bold")
    for a in ax.flat:
        a.spines[["right", "top"]].set_visible(False)
    return ax[0]


def finish(name):
    plt.savefig(D / (name + ".png"), dpi=220, bbox_inches="tight")
    plt.close()


def heat(ax, d, title, div=False, annot=False):
    ax.set_facecolor("#d9dce2")
    sns.heatmap(
        d,
        ax=ax,
        cmap="RdBu_r" if div else "Blues",
        center=0 if div else None,
        annot=annot,
        fmt=".2g",
        xticklabels=True,
        yticklabels=True,
    )
    ax.set_title(title)
    ax.tick_params(axis="both", labelsize=8)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=55, ha="right")
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)


def bar(ax, d, title, label, f):
    d.sort_values().plot.barh(ax=ax, color=COL[f])
    ax.set(title=title, xlabel=label, ylabel="")


def draw():
    D.mkdir(exist_ok=True)
    sns.set_theme(style="white", font_scale=0.91)
    raw = sum([json.loads((LOCAL / f"cases{i}.json").read_bytes()) for i in range(1, 4)], [])

    def mat(k, field="feature_contributions"):
        return pd.DataFrame([r[field] for r in raw if r["model_id"] == k])

    a, b = panels("01   |   Research explanation path and evidence boundaries")
    for ax, title, labels in [
        (
            a,
            "Read-only inference",
            [
                "Verified artifact and ordered inputs",
                "Frozen score and unchanged threshold",
                "Method-specific attribution",
                "Check identity or abstain",
                "Local contract and bounded summaries",
            ],
        ),
        (
            b,
            "Separate evidence levels",
            [
                "1   Recorded sensor behavior",
                "2   Effect on frozen model output",
                "3   Mechanical cause unverified",
                "Independent inspection required",
                "No automatic action",
            ],
        ),
    ]:
        ax.axis("off")
        ax.set_title(title)
        for i, label in enumerate(labels):
            ax.text(
                0.5,
                0.9 - 0.19 * i,
                label,
                transform=ax.transAxes,
                ha="center",
                va="center",
                bbox=dict(
                    boxstyle="round,pad=.55", fc="#e2f0f5" if i < 2 else "#f6edda", ec="none"
                ),
            )
            if i < 4:
                ax.text(
                    0.5,
                    0.80 - 0.19 * i,
                    "↓" if ax == a else "·",
                    transform=ax.transAxes,
                    ha="center",
                )
    finish("01_architecture")
    sta = csv("statistical_attribution")
    z = sta.query("model=='Global'")
    a, b = panels("02   |   Global · F3 development · 21 selected observations")
    heat(a, mat("Global").rename_axis("Case index"), "Signed Z by sensor", True)
    bar(b, mat("Global").iloc[19].abs(), "Matched activation · 09:50:49", "Absolute Z", "Global")
    finish("02_signed")
    a, b = panels("02   |   Dominance under the frozen maximum rule · selected Global cases")
    bar(a, z.dominant.value_counts(), "Maximum driver", "Cases", "Global")
    b.hist(z.gap, bins=9, color=COL["Global"])
    b.set(
        xlabel="Largest minus second absolute Z",
        ylabel="Cases",
        title="Separation of the two leading sensors",
    )
    finish("02_dominance")
    q = csv("state_reference_comparison")
    q = q[q.timestamp.isin(sta.query("model=='State' and case=='precursor'").timestamp)].copy()
    q.timestamp = q.timestamp.str[5:]
    a, b = panels("03   |   F3 · June 5 before 10:00 · same observations")
    for ax, key in [(a, "global_z"), (b, "local_z")]:
        heat(
            ax,
            q.pivot(index="timestamp", columns="sensor", values=key),
            key.replace("_", " ").title() + " · signed units",
            True,
        )
    finish("03_masking")
    a, b = panels("03   |   State support and reference selection · F3 development")
    st = sta[sta.model == "State"]
    bar(
        a,
        st.groupby("state").support.first(),
        "Lookup support by bit key",
        "Training rows (log)",
        "State",
    )
    a.set_xscale("log")
    for k, g in st.groupby("fallback"):
        b.scatter(g.global_score, g.score, label=k)
    b.legend()
    b.set(
        xlabel="Global maximum |Z|",
        ylabel="Conditional maximum |Z|",
        title="Selected cases by fallback reason",
    )
    finish("03_support")
    a, b = panels("04   |   Isolation Forest · F3 selected cases")
    for k, g in csv("isolation_paths").groupby("model"):
        a.hist(g["mean"], alpha=0.5, label=k, bins=7)
    a.legend()
    a.set(
        xlabel="Mean effective depth (splits)",
        ylabel="Cases",
        title="Path lengths with leaf correction",
    )
    bar(
        b,
        csv("isolation_forest_attribution")
        .query("model=='IF-C'")
        .set_index("feature")
        .mean_abs.nlargest(9),
        "IF-C · median replacement",
        "Mean absolute score change",
        "IF",
    )
    finish("04_isolation")
    a, b = panels("05   |   PCA-C · F3 selected cases", h=6)
    d = csv("PCA-C_residuals", LOCAL)
    cols = mat("PCA-C").mean().nlargest(10).index
    heat(a, mat("PCA-C")[cols].rename_axis("Case index"), "Squared residual / 30 · leading terms")
    bar(
        b,
        mat("PCA-C", "sensor_group_contributions").mean(),
        "Exact grouped contributions",
        "Mean scaled MSE contribution",
        "PCA",
    )
    finish("05_residuals")
    a, b = panels("05   |   PCA-C · frozen basis and first matched activation", h=6)
    pc = csv("pca_components").query("model=='PCA-C'")
    heat(
        a,
        pc.pivot(index="feature", columns="component", values="loading"),
        "Signed component loadings",
        True,
    )
    ex = d[d.timestamp == d.timestamp.unique()[19]].set_index("feature").loc[cols]
    ex[["scaled", "reconstructed"]].plot.barh(ax=b)
    b.set(xlabel="Standardized units", title="Reconstruction at activation")
    finish("05_loadings")
    a, b = panels("05–06   |   Frozen structure and coefficient stability")
    for k, p in csv("pca_components").groupby("model"):
        a.plot(p.groupby("component").variance.first().cumsum(), marker="o", label=k)
    a.legend()
    a.set(xlabel="Retained components", ylabel="Cumulative variance fraction", ylim=(0, 1.05))
    bar(
        b,
        csv("configuration_stability")
        .query("family=='LR' and coordinate=='training_fold' and metric=='values'")
        .set_index("model")
        .sign_reversals,
        "Matched logistic coefficients",
        "Sign reversals across folds",
        "LR",
    )
    finish("06_structure")
    a, b = panels("06   |   Logistic regression · temporal B · uncalibrated margin")
    co = csv("logistic_regression_coefficients")
    heat(
        a,
        co[co.model.str.endswith("-B")].pivot(index="model", columns="feature", values="beta"),
        "Standardized coefficients",
        True,
    )
    bar(
        b,
        mat("LR-U-F2-1h-B").iloc[18],
        "F3 · final sampled observation",
        "Signed margin contribution",
        "LR",
    )
    finish("06_linear")
    a, b = panels("07   |   Random Forest · temporal B · structural diagnostics")
    rf = csv("random_forest_feature_importance")
    heat(
        a,
        rf[rf.model.str.endswith("-B")].pivot(index="model", columns="feature", values="tree_sd"),
        "Tree importance standard deviation",
    )
    rr = rf.drop_duplicates("model").merge(csv("alert_evidence"), on="model")
    b.scatter(rr.mean_depth, rr.modal_share, c=COL["RF"])
    b.set(
        xlabel="Mean maximum tree depth",
        ylabel="Historical native modal score share",
        title="Concentration by model",
    )
    finish("07_forest")
    key = "XGB-U-F2-1h-B"
    v = mat(key).iloc[:19]
    x = inputs(key)[0].iloc[:19]
    a, b = panels("08   |   XGBoost · F3 · 1 h · unweighted B")
    gain = csv("xgboost_feature_importance").query("model==@key").set_index("feature")
    bar(a, gain.gain, "Frozen split statistics", "Average gain", "XGB")
    bar(b, v.abs().mean(), "19 shared development cases", "Mean absolute margin attribution", "XGB")
    finish("08_gain")
    import shap

    cases = [r for r in raw if r["model_id"] == key][:19]
    exp = shap.Explanation(
        values=v.values,
        base_values=np.array([r["base_value"] for r in cases]),
        data=x.values,
        feature_names=list(v),
    )
    shap.plots.beeswarm(exp, show=False, max_display=12, plot_size=(10, 6))
    plt.xlabel("SHAP contribution to raw margin")
    plt.title("XGB-U-F2-1h-B · F3 · 19 shared cases")
    finish("09_beeswarm")
    shap.plots.waterfall(
        shap.Explanation(
            values=v.iloc[-1].to_numpy(), base_values=cases[-1]["base_value"], feature_names=list(v)
        ),
        show=False,
        max_display=9,
    )
    plt.gcf().suptitle("XGB-U-F2-1h-B · F3 · 09:59:54 · raw margin", y=1.08)
    finish("09_waterfall")
    a, b = panels("10   |   XGB-U-F2-1h-B · F3 · raw margin")
    feature = v.abs().mean().idxmax()
    a.scatter(x[feature], v[feature], color=COL["XGB"])
    a.set(
        xlabel=feature + " (recorded units)",
        ylabel="SHAP margin contribution",
        title="Dependence · shared observations",
    )
    heat(
        b,
        csv("feature_interaction_summary")
        .query("model==@key")
        .pivot(index="feature", columns="other", values="mean_abs"),
        "Mean absolute interaction · 8 normal cases",
    )
    finish("10_interactions")
    a, b = panels("11   |   Selected development scores · unweighted 1 h temporal B")
    l = csv("local_explanation_summary")
    for ax, i in [(a, 1), (b, 2)]:
        d = l[(l.model == f"RF-U-F{i}-1h-B") & (l.case == "precursor")]
        ax.scatter(d.lead_min, d.margin, color=COL["RF"])
        ax.axhline(0, ls="--", color="gray")
        ax.set_xscale("log")
        ax.invert_xaxis()
        ax.set(
            xlabel="Minutes before onset (log)",
            ylabel="Forest score minus cutoff",
            title=f"Fold {i} · F{i+1} · includes earlier context",
        )
    finish("11_margins")
    a, b = panels("11   |   Historical activations and missed windows")
    z = l.query("model in ['Global','IF-C','PCA-C'] and case in ['Matched','Unmatched']").copy()
    z["relative"] = z.margin / z.threshold
    z.pivot(index="model", columns="case", values="relative").plot.barh(ax=a)
    a.set(xlabel="Margin / positive cutoff", title="F3 · sampled primary activations")
    miss = csv("alert_evidence").query("event=='F2'").set_index("model")
    miss[["below", "equal", "above"]].groupby(miss.index.str.split("-").str[0]).sum().plot.barh(
        stacked=True, ax=b
    )
    b.set(xlabel="Sampled in-horizon configuration rows", title="F2 · relation to frozen cutoff")
    finish("11_activation")
    a, b = panels("12   |   Temporal representation · development cases")
    t = csv("temporal_attribution").query("temporal_features>0 and family in ['LR','RF','XGB']")
    for ax, e in [(a, "F2"), (b, "F3")]:
        heat(
            ax,
            t[t.event == e].pivot_table(
                index=["family", "population"], columns="hours", values="temporal_share"
            ),
            e + " · mean temporal share by horizon (h)",
            annot=True,
        )
    finish("12_temporal")
    a, b = panels("13   |   Robustness · first eight normal cases per representative")
    stab = csv("explanation_stability").query("level=='feature' and experiment!='repeat'")
    heat(
        a,
        stab.pivot_table(index="model", columns="experiment", values="spearman"),
        "Mean rank correlation · gray unavailable",
        True,
        True,
    )
    for n, g in stab.groupby("experiment"):
        b.hist(g.jaccard.dropna(), bins=np.linspace(0, 1, 11), alpha=0.5, label=n)
    b.legend()
    b.set(xlabel="Top-three Jaccard with ties", ylabel="Defined comparisons")
    finish("13_stability")
    a, b = panels("13   |   Training backgrounds and replacement checks")
    bg = stab.query("experiment=='background'")
    bar(
        a,
        bg.groupby("model").jaccard.mean(),
        "Two disjoint training draws",
        "Mean top-three Jaccard",
        "LR",
    )
    q = csv("faithfulness_analysis")
    q.difference = q.difference.abs()
    d = q.pivot_table(index="model", columns="strategy", values="difference")
    heat(
        b,
        d.div(d.max(axis=1).replace(0, np.nan), axis=0),
        "Mean absolute change / row max · gray undefined",
        annot=True,
    )
    finish("13_faithfulness")
    a, b = panels("14   |   Analog sensor shares · unweighted 1 h temporal B · gray undefined", h=7)
    ev = csv("precursor_detail", LOCAL)
    for ax, i in [(a, 1), (b, 2)]:
        g = ev[ev.model == f"XGB-U-F{i}-1h-B"]
        heat(
            ax,
            g.pivot(index="lead_min", columns="sensor", values="share")
            .sort_index(ascending=False)
            .round(4)
            .rename_axis("Lead (minutes)")
            .rename(index=lambda v: round(v, 2)),
            f"F{i+1} · absolute net / total absolute net",
            annot=True,
        )
    finish("14_precursors")
    a, b = panels("14   |   F3 · common timestamps · fold 2, 1 h")
    ab = csv("cross_model_agreement")
    keys = [k for k in ab.model.unique().tolist() + ab.other.unique().tolist() if "-F2-1h-" in k]
    keys = sorted(set(keys))
    grid = pd.DataFrame(np.nan, index=keys, columns=keys)
    for r in ab[ab.model.isin(keys) & ab.other.isin(keys)].itertuples():
        grid.loc[r.model, r.other] = grid.loc[r.other, r.model] = r.spearman
    heat(a, grid, "Sensor rank agreement · self omitted", True)
    g = ev[(ev.model.isin(keys)) & (ev.lead_min <= 60)]
    heat(
        b,
        g.pivot_table(index="model", columns="sensor", values="share"),
        "Mean late-window sensor share",
    )
    finish("14_agreement")
    a, b = panels("15   |   Research batch costs · preloaded models")
    t = csv("computational_metrics")
    for f, g in t.groupby("family"):
        a.scatter(g.inference_ms, g.explanation_total_ms, label=f, color=COL[f])
        if g.max_error.notna().any():
            b.scatter(g.explanation_total_ms, g.max_error / g.tolerance, label=f, color=COL[f])
    a.set(
        xscale="log", yscale="log", xlabel="Score only (ms/row)", ylabel="Full explanation (ms/row)"
    )
    b.set(
        xscale="log",
        xlabel="Full explanation (ms/row)",
        ylabel="Maximum error / tolerance",
        title="Additive methods",
    )
    a.legend()
    b.legend()
    finish("15_cost")


def extra():
    a, b = panels("14   |   F3 · observed movement and attributed sensor share", h=6)
    d = (
        csv("observed_changes")
        .query("source=='model_ready'")
        .pivot(index="sensor", columns="band", values="mean_minus_training_median")
    )
    heat(
        a,
        d[["normal", "early", "late"]].map(np.sign),
        "Sign vs training median · direction only",
        True,
        True,
    )
    q = csv("precursor_detail", LOCAL).query(
        "model in ['Global','State','IF-A','IF-B','IF-C','PCA-A','PCA-B','PCA-C'] and lead_min<=60"
    )
    heat(
        b,
        q.pivot_table(index="model", columns="sensor", values="share"),
        "Mean net share in last hour",
        annot=True,
    )
    finish("14_observed")
    a, b = panels("04   |   IF-C · replacement diagnostics · F3 development")
    bar(
        a,
        csv("sensor_family_attribution")
        .query("model=='IF-C' and population=='shared'")
        .set_index("feature")
        .mean_abs,
        "Whole sensor family replacement",
        "Mean absolute score change",
        "IF",
    )
    rows = json.loads((LOCAL / "cases2.json").read_bytes())
    row = next(r for r in rows if r["model_id"] == "IF-C" and r["case"] == "Matched")
    s = pd.Series(row["feature_contributions"])
    bar(
        b,
        s.loc[s.abs().nlargest(8).index],
        "First matched activation",
        "Original minus modified score",
        "IF",
    )
    finish("04_groups")
    a, b = panels("13   |   Model changes and background sensitivity")
    d = csv("configuration_stability").query("metric=='values' and coordinate!='kind'")
    heat(
        a,
        d.pivot_table(index="family", columns="coordinate", values="spearman"),
        "Mean feature rank correlation",
        True,
        True,
    )
    q = csv("explanation_stability").query("experiment=='background'")
    heat(
        b,
        q.pivot_table(index="model", columns="level", values="spearman"),
        "Mean rank correlation across references",
        True,
        True,
    )
    finish("13_ranks")

    a, b = panels("02–03   |   F3 · signed deviations at the same sampled times")
    d = csv("state_reference_comparison")
    meta = csv("sampling_manifest").query("model=='State' and shared_case=='precursor'")
    d = d.merge(meta[["timestamp", "lead_min"]], on="timestamp")
    for ax, metric in [(a, "global_z"), (b, "local_z")]:
        for sensor, g in d.groupby("sensor"):
            ax.scatter(g.lead_min, g[metric], label=sensor, s=30)
        ax.set_xscale("log")
        ax.invert_xaxis()
        ax.axhline(0, lw=0.6, color="gray")
        ax.set(
            xlabel="Minutes before F3 (log)",
            ylabel="Signed Z",
            title=metric.replace("_", " ").title(),
        )
        ax.legend(fontsize=8, ncol=2)
    finish("03_timeline")
    a, b = panels("10   |   F3 · shared sample · path-dependent tree contributions")
    for ax, k in [(a, "RF-U-F2-1h-B"), (b, "XGB-U-F2-1h-B")]:
        g = (
            csv("feature_attribution")
            .query("model==@k and population=='shared'")
            .set_index("feature")
        )
        bar(ax, g.mean_abs, k, "Mean absolute " + g.space.iloc[0], k.split("-")[0])
    finish("10_importance")
