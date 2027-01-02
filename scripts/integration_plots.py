"""Render Notebook 09 evidence from measured results."""

import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd

P = Path("reports/integrated_inference/v1")


def read(name):
    return json.loads((P / (name + ".json")).read_bytes())


blue, teal, red, gray = "#225596", "#008578", "#bd481e", "#3d5469"
plt.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#ccd8df",
        "axes.labelcolor": gray,
        "text.color": "#112f4b",
        "axes.titleweight": "bold",
        "font.size": 10,
        "axes.grid": True,
        "grid.alpha": 0.17,
        "axes.axisbelow": True,
    }
)


def panel(name, title, n=1, height=3.2):
    global file
    file = name
    f, axes = plt.subplots(
        n, 1, figsize=(10, height), layout="constrained", squeeze=False
    )
    f.suptitle(
        title + "   /   Synthetic replay", ha="left", x=0.02, fontsize=15, weight="bold"
    )
    return axes[:, 0] if n > 1 else axes[0, 0]


def save():
    plt.savefig(P / (file + ".png"), dpi=145)
    plt.close()


def render():
    ax = panel("architecture", "Frozen inference and state", height=4)
    ax.axis("off")
    ax.set(xlim=(0, 10), ylim=(0, 5))

    def node(x, y, label, c=blue):
        ax.text(
            x,
            y,
            label,
            va="center",
            ha="center",
            color="white",
            bbox=dict(boxstyle="round,pad=.65", fc=c, ec="none"),
        )

    def edge(x, y, u, v):
        ax.annotate(
            "", (u, v), (x, y), arrowprops=dict(arrowstyle="->", lw=1.6, color=gray)
        )

    node(1, 3, "Telemetry\nvalidation")
    node(3.55, 3, "Asset history\ncausal features")
    node(6.15, 3, "Anomaly scores\nHorizon rankings", teal)
    node(8.9, 3, "Persistent alerts\nJSON records")
    node(3.55, 0.75, "Atomic checkpoint", gray)
    node(6.15, 0.75, "Attributions", gray)
    node(6.15, 4.6, "Verified registry", gray)
    for coords in [
        (1.75, 3, 2.65, 3),
        (4.48, 3, 5.25, 3),
        (7.1, 3, 7.95, 3),
        (3.55, 2.45, 3.55, 1.2),
        (6.15, 4.2, 6.15, 3.55),
        (6.15, 2.45, 6.15, 1.2),
        (6.95, .75, 8.9, 2.4),
    ]:
        edge(*coords)
    save()
    seq = read("sequential")
    a = seq[::2]
    b = seq[1::2]
    raw = [s for s in read("synthetic") if s["asset"] == "A"]
    raw = list(
        {
            s["timestamp"]: s
            for s in raw
            if s["timestamp"] in {o["timestamp"] for o in a}
        }.values()
    )
    t = (
        pd.to_datetime([o["timestamp"] for o in a]) - pd.Timestamp(a[0]["timestamp"])
    ).total_seconds()
    g = [o["anomaly"]["Global"] for o in a]
    ax, bits = panel("telemetry", "Drift, spikes, recovery and operating state", 2, 4)
    ax.plot(t, [s["TP2"] for s in raw], ".-", color=blue)
    ax.set_ylabel("TP2 · bar")
    bits.step(t, [s["COMP"] for s in raw], where="post", color=teal)
    bits.set(ylabel="COMP", xlabel="Event time (s)", yticks=[0, 1])
    for z in [ax, bits]:
        z.axvspan(510, 560, color=gray, alpha=0.15)
    save()
    ax = panel("anomaly", "Global reference")
    ax.plot(t, [s["score"] for s in g], ".-", color=blue)
    ax.axhline(g[0]["threshold"], ls="--", color=red, label="Primary threshold")
    ax.set(ylabel="Maximum absolute Z", xlabel="Event time (s)")
    ax.legend()
    save()
    ax = panel("persistence", "Single spike and sustained exceedance")
    for key, c in [("raw", blue), ("active", red)]:
        ax.step(
            t,
            [d["alert"][key] for d in g],
            where="post",
            label=key,
            color=c,
            lw=2,
            ls="--" if key == "active" else "-",
        )
    ax.set(xlim=(350, 500), ylim=(-0.1, 1.35), yticks=[0, 1], xlabel="Event time (s)")
    ax.legend(ncol=2)
    save()
    axes = panel("horizons", "LR · balanced fold 1 · temporal margins", 4, 6.4)
    for ax, (k, r) in zip(axes, a[0]["ranking"].items()):
        ax.plot(t, [o["ranking"][k]["score"] for o in a], color=teal)
        ax.set_ylabel(str(r["horizon_hours"]) + " h")
    axes[-1].set_xlabel("Event time (s)")
    save()
    ax = panel("availability", "Scorable observations by model")
    keys = ["Global", "IF-C", "PCA-C", "LR-B-F1-1h-B"]
    for i, k in enumerate(keys):
        ax.scatter(
            t,
            [i] * len(t),
            c=[
                teal if (o["anomaly"] | o["ranking"])[k]["available"] else "#d2dce1"
                for o in a
            ],
            marker="s",
            s=32,
        )
    ax.set(
        yticks=range(4),
        yticklabels=keys,
        xlabel="Event time (s)    ·    green = available    /    gray = warm-up or missing",
    )
    ax.margins(y=0.25)
    save()
    ax = panel("contributions", "Global signed deviations at 430 seconds")
    v = read("examples")[1]["anomaly"]["Global"]["explanation"]["feature_contributions"]
    ax.barh(
        list(v), list(v.values()), color=[teal if y >= 0 else red for y in v.values()]
    )
    ax.set_xlabel("Signed Z · model attribution only")
    save()
    ax = panel("parity", "Batch versus sequential scores")
    d = pd.DataFrame(read("parity")).groupby("model").error.max()
    ax.scatter(d.values, d.index, color=blue)
    ax.set_xlabel("Maximum absolute difference within each model")
    save()
    ax = panel("restart", "Checkpoint after accepted observation 88")
    rec = read("recovery")
    ax.plot(range(1, 129, 2), [s["score"] for s in g], color=blue, label="Continuous A")
    ax.scatter(
        range(89, 129, 2),
        rec["global_scores"][::2],
        edgecolors=red,
        facecolors="none",
        label="Restored A",
    )
    ax.axvline(88, color=gray, ls=":")
    ax.legend()
    ax.set(xlabel="Accepted observation", ylabel="Global score")
    save()
    df = pd.read_csv(P / "latency.csv")
    df = df[df.rep > 0]
    ax = panel("latency", "Warm call latency · Global and temporal LR")
    groups = df.groupby(["batch", "explain"])
    ax.boxplot(
        [v.wall_ms for _, v in groups],
        tick_labels=[f'{n} · {"XAI" if e else "scores"}' for (n, e), v in groups],
        medianprops=dict(color=red),
    )
    ax.set(ylabel="ms per call", xlabel="Batch size and output mode")
    save()
    ax = panel("throughput", "Warm throughput · Global and temporal LR")
    for e, v in pd.DataFrame(read("performance")).groupby("explain"):
        ax.plot(
            v.batch, v.rows_s, "o-", label="With attribution" if e else "Scores only"
        )
    ax.set(xlabel="Batch size", ylabel="Observations / second", xticks=[1, 8, 32])
    ax.legend()
    save()
    ax = panel("memory", "Serialized two-asset state")
    ax.plot(range(1, 129), np.array(rec["sizes"]) / 1024, color=teal)
    ax.set(xlabel="Accepted observation", ylabel="KiB")
    save()
    ax = panel("assets", "Independent streams · Global")
    for asset, x, c in [("A", a, blue), ("B", b, red)]:
        ax.plot(
            t,
            [s["anomaly"]["Global"]["score"] for s in x],
            label=asset,
            color=c,
            ls="-" if asset == "A" else "--",
        )
    ax.set(xlabel="Event time (s)", ylabel="Maximum absolute Z")
    ax.legend()
    save()


if __name__ == "__main__":
    render()

