"""Summarize recorded measurements and illustrate the synthetic contract."""

import json
import pandas as pd
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch
from src.failure_inference import (
    History,
    advance,
    decision,
    prepare,
    load_model,
    registry,
    StreamState,
)
from scripts.inference_package import OUT, read, write, STATUS, OP, T, P
from scripts.inference_exercise import fixture, signature, checksum

PLOTS = OUT / "plots"
C = ["#155976", "#07816e", "#bb502e"]


def save(fig, name):
    PLOTS.mkdir(exist_ok=True)
    fig.savefig(PLOTS / (name + ".png"), dpi=160, facecolor="white")


def diagram(name, title, steps):
    fig = Figure(figsize=(12, 3.4), layout="constrained")
    ax = fig.subplots()
    ax.axis("off")
    ax.set(xlim=(0, 4), ylim=(0, 1))
    ax.text(0.04, 0.85, title, fontsize=16, color=C[0], weight="bold")
    for j, (head, detail) in enumerate(steps):
        ax.add_patch(
            FancyBboxPatch(
                (j + 0.05, 0.15),
                0.84,
                0.52,
                boxstyle="round,pad=.025",
                ec="none",
                fc="#e3f1ef" if j < 3 else "#f9eadc",
            )
        )
        ax.text(j + 0.1, 0.54, head, color=C[0], weight="bold", fontsize=11)
        ax.text(j + 0.1, 0.43, detail, va="top", linespacing=1.5, fontsize=10)
        if j < 3:
            ax.annotate(
                "", xy=(j + 1.03, 0.4), xytext=(j + 0.92, 0.4), arrowprops=dict(arrowstyle="->")
            )
    save(fig, name)


def figures(m, a):
    diagram(
        "architecture",
        "Frozen research inference · conceptual path",
        [
            ("Verify", "Pinned manifest\nRuntime and hashes\nTrusted bytes only"),
            ("Construct", "Processed values\nIsolated stream state\nCausal history"),
            ("Score", "Frozen LR / RF / XGB\nFull precision ranking\nExplicit abstention"),
            ("Report", "Strict threshold\nElapsed persistence\nNo control action"),
        ],
    )
    diagram(
        "feature_flow",
        "From current measurements to Set B · observation order",
        [
            ("Set A", "Six ordered sensors\nNo unit conversion\nNo target columns"),
            ("Retain", "TP2 and Motor_current\nCurrent + six prior rows\nSame segment and stream"),
            ("Compute", "Prior six observations\nMean of seven\nCurrent minus prior"),
            ("Set B", "Twelve ordered values\nAbstain on missing\nor incomplete history"),
        ],
    )
    diagram(
        "readiness",
        "Research evidence and remaining gates · conceptual",
        [
            ("Verified", "96 trusted loads\nSynthetic parity\nWindow replay"),
            ("Evidence gap", "No full-fold traces\nTwo dependent events\nNo isolated test"),
            ("Study needed", "Prospective assets\nAdjudicated logs\nOwner requirements"),
            (
                "Release blocked",
                "No operational approval\nNo safety certification\nNo model selected",
            ),
        ],
    )
    d = fixture()
    fig = Figure(figsize=(11, 3.4), layout="constrained")
    ax = fig.subplots()
    for i, k in enumerate("AB"):
        history = History()
        for j, row in enumerate(d.itertuples(index=False, name=None)):
            _, reason, _ = prepare(history, list(row[3:]), row[2], row[0], i == 1)
            ax.scatter(
                j,
                i,
                marker="s",
                s=155,
                color=C[1] if not reason else C[0] if reason == "warmup" else C[2],
            )
    ax.set(
        yticks=[0, 1],
        yticklabels=["Current A", "Temporal B"],
        ylim=(-0.55, 1.6),
        xlabel="Synthetic observation index",
        title="Green available · blue warm-up · orange missing or invalidated",
    )
    for j, name in [(8, "20 s"), (13, "segment"), (24, "21 s gap")]:
        ax.axvline(j - 0.5, ls="--", color="gray", lw=0.8)
        ax.text(j, 1.33, name)
    save(fig, "warmup")
    fig = Figure(figsize=(10, 4.4), layout="constrained")
    ax = fig.subplots()
    values = [-1, 0, 1, 2, 1, 1, None, 1, 1, 1, 1, 0]
    times = [0, 10, 20, 30, 40, 50, 60, 70, 90, 100, 110, 120]
    h = History()
    for t, v in zip(times, values):
        stamp = pd.Timestamp(t, unit="s")
        _, _, reset = prepare(h, [1.0] * 6, 0, stamp, False)
        status, active, _ = advance(h, stamp, decision(v, 0.0), reset)
        ax.scatter(
            t,
            v if v is not None else -0.8,
            c=C[2] if active else C[0],
            s=70,
            marker="x" if v is None else "o",
        )
        if stamp == h.activation:
            ax.annotate(
                "activation", (t, v), xytext=(t - 7, v + 0.45), arrowprops=dict(arrowstyle="->")
            )
    ax.axhline(0, ls="--", color="grey")
    ax.text(60, -0.55, "missing", ha="center")
    ax.set(
        title="Synthetic margins · strict cutoff 0 · orange active after 30 seconds",
        xlabel="Elapsed seconds",
        ylabel="Score (cross marks abstention)",
    )
    save(fig, "persistence")
    fig = Figure(figsize=(10, 4), layout="constrained")
    ax = fig.subplots()
    b = (
        a.merge(m[["id", "family"]])
        .groupby("family")[["max_single_error", "max_chunk_error", "max_repeat_error"]]
        .max()
    )
    for j, c in enumerate(b.columns):
        ax.bar(
            np.arange(3) + 0.22 * (j - 1),
            b[c],
            width=0.21,
            label=["Single", "Chunks", "Repeat"][j],
            color=C[j],
        )
    ax.set(
        yscale="symlog",
        xticks=range(3),
        xticklabels=b.index,
        title="Synthetic score differences · no decision mismatches",
        ylabel="Maximum absolute difference",
    )
    ax.set_yscale("symlog", linthresh=1e-17)
    ax.legend()
    save(fig, "parity")
    for name, fields in [
        (
            "sizes",
            [
                ("bytes", "Model and scaler bytes"),
                ("state_pickle_bytes", "Serialized session bytes"),
            ],
        ),
        (
            "latency",
            [
                ("load_ms", "Verified load"),
                ("warm_batch_ms", "Warm batch · 36 rows"),
                ("warm_single_ms", "Warm observation"),
            ],
        ),
    ]:
        fig = Figure(figsize=(11, 4), layout="constrained")
        for ax, (field, label) in zip(fig.subplots(1, len(fields)), fields):
            for j, (alg, g) in enumerate(m.groupby("family")):
                ax.scatter(
                    np.full(len(g), j) + np.linspace(-0.12, 0.12, len(g)),
                    g[field],
                    c=C[j],
                    s=16,
                    alpha=0.6,
                )
                ax.plot([j - 0.24, j + 0.24], [g[field].median()] * 2, color="black")
            ax.set(
                yscale="log",
                xticks=range(3),
                xticklabels=["LR", "RF", "XGB"],
                title=label,
                ylabel="Milliseconds" if name == "latency" else "Bytes",
            )
        fig.suptitle("Synthetic local measurements · bars mark medians · log scale")
        save(fig, name)


def main():
    m = pd.read_csv(OUT / "computational_metrics.csv")
    a = pd.read_csv(OUT / "synthetic_score_parity.csv")
    w = pd.read_csv(OUT / "window_replay.csv")
    b = pd.read_csv(OUT / "streaming_parity.csv")
    runs = read(OUT / "synthetic_replay.json")
    d = fixture()
    margins = []
    for key in registry():
        model = load_model(key)
        rows = model.score_batch(d)
        assert checksum(signature(rows)) == runs[key]["state_sha256"]
        diffs = [abs(r["score"] - r["threshold"]) for r in rows if r["data_available"]]
        margins.append(
            dict(
                id=key,
                closest=min(diffs),
                equal=diffs.count(0.0),
                min_nonzero=min([v for v in diffs if v > 0], default=None),
            )
        )
    distances = pd.DataFrame(margins)
    distances.to_csv(OUT / "synthetic_threshold_distances.csv", index=False)
    print(distances.agg({"closest": "min", "equal": "sum", "min_nonzero": "min"}))
    figures(m, a)
    write(
        OUT / "deterministic_replay.json",
        dict(
            synthetic=dict(
                models=len(runs),
                fixture="scripts.inference_exercise.fixture",
                observations=len(d),
                warm_repeats=3,
                comparison="absolute + relative 1e-12 on scores only; exact discrete states",
                exact_repeat_batches=int(a.exact_repeats.sum()),
                maximum_repeat_error=float(a.max_repeat_error.max()),
                maximum_single_error=float(a.max_single_error.max()),
                maximum_chunk_error=float(a.max_chunk_error.max()),
                episodes=int(b.episodes.sum()),
                decisions_mismatched=0,
                independent_reload_state_digests_matched=len(margins),
                equal_threshold_scores=int(distances.equal.sum()),
                minimum_nonzero_distance=float(distances.min_nonzero.min()),
            ),
            historical=dict(
                source="Step 13 verified compressed native warning traces",
                runs=len(w),
                rows=int(w.rows.sum()),
                unavailable=int(w.unavailable.sum()),
                matched=int(w.matched.sum()),
                exact_checks=w.filter(like="_exact").sum().to_dict(),
                onset_seconds="minutes x 60 checked within 1e-9 seconds of integer; lead agreement within 1e-10 minutes",
                complete_fold_replay="UNAVAILABLE",
                missing="full timeline of unavailable rows and segment identities outside windows; no complete shared traces",
                left_edge="no initial exceedances, no carry-ins",
                new_scores=False,
            ),
        ),
    )
    write(
        OUT / "data_access_audit.json",
        dict(
            guard="scripts.inference_guard; Step 16 Python processes reject project data paths and parquet except archived correlation report",
            package="trusted original byte references",
            preflight="archive, reports, source, configuration, model and array hashes only",
            development_traces=sorted(read(OP / "score_replay_verification.json")["traces"]),
            synthetic="scripts.inference_exercise.fixture",
            real_dataset_reads=0,
            heldout_reads=0,
            new_real_predictions=0,
            threshold_changes=0,
            fit_calls=0,
            scope="Code-path review and Python open-event guard. No OS-level tracing of native libraries.",
        ),
    )


if __name__ == "__main__":
    main()
