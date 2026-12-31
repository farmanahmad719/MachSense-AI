"""Deterministic development sampling. Do not read mixed partitions."""

import hashlib
import io
import json
import os
import pandas as pd
import platform
import pyarrow.parquet as pq
import sys
from importlib.metadata import version
from src import failure_inference as frozen, state_aware as state
from pathlib import Path
from src.explainability import (
    FP,
    OLD,
    R,
    ROOT,
    SENS,
    TOL,
    _registry,
    family,
    registry_row,
    sha,
    verified,
)


OUT = R / "explainable_ai/v1"
LOCAL = ROOT / "models/explainable_ai/v1"
SOURCES = {
    ROOT / "data" / p / (s + ".parquet")
    for p in ("processed", "model_ready")
    for s in ("train", "validation")
}
BANDS = [1440, 720, 360, 180, 60, 30, 15, 10, 5, 2, 1, 0]
EVENTS = {"F2": pd.Timestamp("2020-05-29 23:30:00"), "F3": pd.Timestamp("2020-06-05 10:00:00")}
SEED = 807
DEEP = ["Global", "State", "IF-C", "PCA-C"] + [
    f"{a}-U-F{i}-1h-B" for a in frozen.FAMILIES for i in (1, 2)
]


def guard(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes, Path)):
        return
    p = Path(os.path.abspath(os.fsdecode(args[0])))
    if (
        (p.is_relative_to(ROOT / "data") and p not in SOURCES)
        or p.is_relative_to(R / "heldout_evaluation")
        or p.suffix in [".npy", ".npz"]
    ):
        raise PermissionError(p)


def digest(p):
    return sha(p.read_bytes())


def save(name, x, folder=OUT):
    if isinstance(x, pd.DataFrame):
        x.to_csv(folder / (name + ".csv"), index=False, lineterminator="\n")
    else:
        (folder / (name + ".json")).write_text(
            json.dumps(x, default=str, indent=2, allow_nan=False), encoding="utf8"
        )


def read(path):
    return pd.read_csv(io.BytesIO(verified(path)), float_precision="round_trip")


def books():
    return {p.name: digest(p) for p in sorted((ROOT / "notebooks").glob("0[1-7]*ipynb"))}


def declare():
    OUT.mkdir(parents=True, exist_ok=True)
    LOCAL.mkdir(parents=True, exist_ok=True)
    rows = _registry()
    policy = dict(
        seed=SEED,
        normal="8 stratified by state then seeded fill, eligible and >24h from onset",
        bands_minutes=BANDS,
        windows="last available per (lower,upper] before event, common complete inputs",
        events=EVENTS,
        episode="first native matched and unmatched per model when retained",
        near="closest absolute margin among bounded cases only",
        backgrounds="two disjoint seeded draws of 32 complete February-March records, no evaluation labels; anomaly normal training only",
        stages=[
            "104 structural audits",
            "at most 21 cases per ID",
            "first eight common rows for secondary methods",
        ],
        deep=DEEP,
        tolerances=TOL,
        ties="stable schema order for display, average ranks and inclusive top-3 ties for comparisons",
        perturb="one feature or family at a time; median, quartiles, independent median; binary mode; smooth +0.001 training sd first analog",
        scope="development only; no tuning, calibration, fitting or operational decisions",
    )
    if (OUT / "explanation_scope.json").exists():
        assert json.loads((OUT / "explanation_scope.json").read_bytes()) == json.loads(
            json.dumps(policy, default=str)
        )
    save("explanation_scope", policy)
    save("explainability_registry", rows)
    save(
        "environment_information",
        dict(
            python=sys.version,
            platform=platform.platform(),
            packages={
                k: version(k)
                for k in "shap xgboost scikit-learn pandas numpy scipy joblib pyarrow nbclient nbformat psutil matplotlib".split()
            },
            books=books(),
        ),
    )
    save(
        "architecture",
        dict(
            input="verified registry + ordered development vector",
            branches=["unchanged frozen score", "separate method adapter"],
            checks=[
                "schema",
                "additivity or diagnostic identity",
                "group accounting",
                "abstain on failure",
            ],
            outputs=["ignored local contract", "bounded summaries"],
            actions=[],
        ),
    )
    cols = json.loads(verified(FP + "frozen_inference/v1/feature_contract.json"))["columns"]
    formulas = {r["name"]: r.get("formula", "current") for r in cols}
    prov = []
    for k, r in rows.items():
        for i, n in enumerate(r["features"]):
            s = family(n)
            suffix = n[len(s) :]
            formula = {
                "": "current",
                "_change_6": "current minus lag 6",
                "_lag_6": "six prior rows",
                "_rolling_mean_1min": "trailing 1 min mean including current",
                "_rolling_std_5min": "trailing 5 min sample sd including current",
                "_ema_deviation_30": "current minus span 30 EMA, adjust False, minimum 30",
                "_median_deviation_5min": "current minus prior 5 min median, left closed",
            }.get(suffix, formulas.get(n))
            assert formula
            prov.append(
                [
                    k,
                    i,
                    n,
                    s,
                    formula,
                    s in state.DIGITAL,
                    "04 segment" if "historical_report" in r else "06 side, segment, gap >20s",
                ]
            )
    save(
        "feature_provenance",
        pd.DataFrame(
            prov, columns=["model", "position", "feature", "sensor", "formula", "digital", "reset"]
        ),
    )


def source(kind, split):
    p = ROOT / "data" / kind / (split + ".parquet")
    if p not in SOURCES or p.resolve() != p:
        raise PermissionError(p)
    cols = [
        "timestamp",
        "segment_id",
        "dataset_split",
        "failure_label",
        "failure_within_24h",
    ] + SENS
    if kind == "model_ready":
        cols += registry_row("IF-C")["features"][6:]
    with p.open("rb") as stream:
        f = pq.ParquetFile(stream)
        for i in range(f.num_row_groups):
            s = f.metadata.row_group(i).column(0).statistics
            assert s and pd.Timestamp(s.max) < pd.Timestamp(
                "2020-06-01" if split == "train" else "2020-07-11"
            )
        d = f.read(columns=cols).to_pandas().set_index("timestamp")
    assert d.index.is_unique and d.index.is_monotonic_increasing and d.dataset_split.eq(split).all()
    return d


def ready(d, kind):
    if kind == "model_ready":
        return d.dropna(subset=registry_row("IF-C")["features"] + state.DIGITAL)
    d = d.copy()
    good = (
        (
            d.segment_id.eq(d.segment_id.shift())
            & d.index.to_series().diff().le(pd.Timedelta(seconds=20))
        )
        .rolling(6)
        .sum()
        .eq(6)
    )
    for s in ["TP2", "Motor_current"]:
        d[s + "_prior6"] = d[s].shift(6)
        d[s + "_mean7"] = d[s].rolling(7).mean()
        d[s + "_delta6"] = d[s] - d[s].shift(6)
    d = d.loc[good].dropna(subset=registry_row("LR-U-F1-1h-B")["features"])
    return d


def training(d, kind):
    d = ready(d.loc[d.index < "2020-04-01"], kind)
    if kind == "model_ready":
        d = d[d.failure_label.eq(0) & d.failure_within_24h.eq(0)]
    return d.sample(64, random_state=SEED)


def choose(d, event):
    t = EVENTS[event]
    normal = d[
        d.failure_label.eq(0) & d.failure_within_24h.eq(0) & (d.index < t - pd.Timedelta(days=1))
    ]
    normal = normal.sample(frac=1, random_state=SEED)
    unique = normal.drop_duplicates(state.DIGITAL)
    samples = {i: "normal" for i in unique.index.append(normal.index).unique()[:8]}
    for hi, lo in zip(BANDS, BANDS[1:]):
        sub = d.loc[
            (d.index >= t - pd.Timedelta(minutes=hi))
            & (d.index < t - pd.Timedelta(minutes=lo))
            & d.failure_label.eq(0)
        ]
        if len(sub):
            samples[sub.index[-1]] = "precursor"
    return samples


def prepare():
    manifest = []
    bg = {}
    access = {}
    for p in sorted(SOURCES):
        with p.open("rb") as stream:
            access[str(p.relative_to(ROOT))] = hashlib.file_digest(stream, "sha256").hexdigest()
    saved = read(FP + "operational_evaluation/v1/episode_evaluation.csv")
    metrics = pd.read_csv(OLD / "event_level_metrics.csv")
    for kind in ["model_ready", "processed"]:
        train = source(kind, "train")
        ref = training(train, kind)
        ref = ref[
            [
                c
                for c in ref
                if c in SENS
                or c in registry_row("IF-C")["features"]
                or c in registry_row("LR-U-F1-1h-B")["features"]
            ]
        ].astype(float)
        ref.to_csv(LOCAL / (kind + ".csv"))
        for j in [0, 1]:
            g = ref.iloc[32 * j : 32 * j + 32]
            bg[kind + str(j)] = dict(
                seed=SEED,
                n=len(g),
                start=g.index.min(),
                end=g.index.max(),
                states=state.encode(g).value_counts().loc[lambda x: x > 0].to_dict(),
                timestamps=list(g.index),
                digest=sha(g.to_csv().encode()),
                mask="complete, no evaluation labels",
            )
        for event in ["F3"] if kind == "model_ready" else ["F2", "F3"]:
            raw = train.loc["2020-05-01":] if event == "F2" else source(kind, "validation")
            d = ready(raw, kind)
            samples = choose(d, event)
            for k, r in _registry().items():
                if r["evaluated_event"] != event or ("historical_report" in r) != (
                    kind == "model_ready"
                ):
                    continue
                episodes = (
                    read(r["historical_report"] + "/episode_evaluation.csv")
                    if kind == "model_ready"
                    else saved[(saved.id == k) & (saved.support == "native")]
                )
                cases = dict(samples)
                ep = {}
                for status in ["Matched", "Unmatched"]:
                    part = episodes[episodes.Status == status].sort_values("Alert_start")
                    if len(part):
                        available = part[pd.to_datetime(part.Alert_start).isin(d.index)]
                        a = (available if len(available) else part).iloc[0]
                        stamp = pd.Timestamp(a.Alert_start)
                        if stamp in d.index:
                            cases[stamp] = status
                            ep[stamp] = int(a.alert_episode_id)
                        else:
                            access[k + " " + status] = "unavailable on complete support"
                x = d.loc[list(cases)].copy()
                if kind == "processed":
                    for t in x.index:

                        pos = raw.index.get_loc(t)
                        hist = raw.iloc[pos - 6 : pos + 1]
                        h = frozen.History()
                        for ts, row in hist.iterrows():
                            vec, reason, _ = frozen.prepare(
                                h, row[state.ANALOG].to_numpy(float), row.segment_id, ts, True
                            )
                        assert reason is None
                        x.loc[t, registry_row("LR-U-F1-1h-B")["features"]] = vec
                x[r["features"]].astype(float).to_csv(LOCAL / (k + ".csv"))
                m = metrics[
                    (metrics.id == k) & metrics.scenario.isin(["primary_full", "native"])
                ].iloc[0]
                for t, role in cases.items():
                    manifest.append(
                        dict(
                            model=k,
                            timestamp=t,
                            event=event,
                            case=role,
                            shared_case=samples.get(t),
                            segment=int(x.at[t, "segment_id"]),
                            episode=ep.get(t),
                            state=str(state.encode(x).loc[t]),
                            lead_min=(EVENTS[event] - t).total_seconds() / 60,
                            detected=int(m.detected),
                            coverage=m.warning_fraction,
                            source=kind,
                            input_hash=sha(x.loc[t, r["features"]].to_numpy(float).tobytes()),
                        )
                    )
            del d
    save("sampling_manifest", pd.DataFrame(manifest))
    save("background_registry", bg)
    save(
        "access_register",
        dict(
            inputs=access,
            denied="all other data paths, heldout reports and score arrays",
            prior_hashes="Notebook 07 artifact_verification.json",
            guard="Python open hook plus approved file handles, no OS-wide monitoring",
        ),
    )
