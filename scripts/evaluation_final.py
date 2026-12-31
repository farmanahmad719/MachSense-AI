"""Read sealed aggregates only. Rebuild into an empty directory."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from scripts import evaluation_evidence as e
from src.consolidated_evaluation import verify_grid

OUT = e.ROOT / "reports/model_evaluation/steps_09_15/v1"
OLD = e.ROOT / e.OUT
KEY = "scope id scenario support population algorithm configuration weight fold hours event".split()
PAIR = "algorithm configuration weight hours support population".split()
MET = "prevalence ap lift ratio auc precision recall event_recall warning_fraction workload lead_min measured_total_s measured_longest_s coverage exposure_s episodes normal_rate".split()
GROUP = "scope scenario event fold hours support population".split()
FINAL = e.R / "anomaly_detection_final"
EXTRA = {
    e.A / "score_tie_summary.csv",
    e.A / "computational_benchmark.csv",
    e.A / "pareto_frontiers.csv",
    e.T / "scores.csv",
    e.I / "computational_metrics.csv",
    e.D / "pareto_analysis.csv",
    FINAL / "computational_benchmark.csv",
    e.V / "prospective_evaluation_protocol.json",
    FINAL / "runtime_environment.json",
    e.I / "runtime.json",
}


def divide(n, d):
    return np.nan if pd.isna(d) or d <= 0 or pd.isna(n) else n / d


def relative(n, ref, key, other):
    e.require(key == other, "benchmark mismatch")
    return divide(n, ref)


def operational(m, u, seconds, detected, covered):
    return divide(m, m + u), divide(u, divide(seconds, 86400)), divide(detected, covered)


def transfer(s):
    for support in ("native", "common"):
        part = s[s.support == support]
        verify_grid(part)
        expected = part.configuration if support == "native" else "intersection"
        e.require(part.population.eq(expected).all(), "population")
    e.require(s.event.eq(s.fold.map({1: "F2", 2: "F3"})).all(), "event")
    a, b = [s[s.fold == i].set_index(PAIR).sort_index() for i in (1, 2)]
    e.require(len(a) == 96 and a.index.is_unique and a.index.equals(b.index), "coordinates")
    diff = b[MET] - a[MET]
    diff.loc[(a.detected == 0) | (b.detected == 0), "lead_min"] = np.nan
    cols = ["id", "train_n", "detected"] + MET
    return pd.concat(
        [a[cols].add_prefix("F2_"), b[cols].add_prefix("F3_"), diff.add_prefix("delta_")], axis=1
    ).reset_index()


def frontier(g):
    e.require(len(g[GROUP + ["scored", "exposure_s"]].drop_duplicates()) == 1, "incompatible")
    obj = g[
        ["event_recall", "warning_fraction", "lift", "measured_longest_s", "workload"]
    ].to_numpy()
    x = obj * [1, 1, 1, 1, -1]
    valid = np.isfinite(x).all(1)
    result = []
    for row, ok in zip(x, valid):
        better = valid & (x >= row).all(1) & (x > row).any(1)
        status = (
            "missing objective"
            if not ok
            else "no peer" if valid.sum() < 2 else "dominated" if better.any() else "frontier"
        )
        result.append((status, ",".join(sorted(g.id[better]))))
    return g.assign(status=[r[0] for r in result], dominators=[r[1] for r in result])


def protocol(base):
    e.require(base["heldout_access"] is False and not base["future_data"]["collected"], "boundary")
    return dict(
        status="PROPOSED_UNSIGNED",
        approved=False,
        inherited=base,
        stages=[
            "Independent custody and log review",
            "Freeze criteria and registry",
            "Chronological mature evaluation",
            "Independent review across assets",
            "Approve response and shadow trial",
            "Monitor gaps, latency and workload",
            "Stop and roll back on breach",
            "Separate human release decision",
        ],
    )


def build(dest):
    hashes = json.loads((OLD / "artifact_verification.json").read_bytes())["verified"]
    seals = json.loads((OLD / "artifact_integrity_manifest.json").read_bytes())["sha256"]
    used = {}

    def read(p):
        old = p.is_relative_to(e.OUT)
        e.require(old or p in EXTRA or p in e.ALLOWED, p)
        path = e.ROOT / p
        e.require(path.resolve() == path, p)
        used[p.as_posix()] = e.verified(path, (seals if old else hashes)[p.as_posix()])
        return (
            json.loads(path.read_bytes())
            if p.suffix == ".json"
            else pd.read_csv(path, float_precision="round_trip")
        )

    def old(name):
        return read(e.OUT / (name + ".csv"))

    def save(name, data):
        if isinstance(data, pd.DataFrame):
            data.to_csv(dest / (name + ".csv"), index=False, mode="x", lineterminator="\n")
        else:
            with (dest / (name + ".json")).open("x", encoding="utf8") as f:
                json.dump(data, f, indent=2, sort_keys=True, allow_nan=False)

    w = old("event_level_metrics")
    for name, fields in [
        ("warning_reliability_summary", ["lead_min", "measured_total_s", "measured_longest_s"]),
        ("population_audit", ["eligible", "scored", "coverage"]),
    ]:
        w = w.merge(old(name)[KEY + fields], on=KEY, validate="1:1")
    e.require(
        len(w) == 224 and w.episodes.eq(w.matched + w.unmatched + w.unevaluable).all(), "episodes"
    )
    w["evaluable"] = w.matched + w.unmatched
    np.testing.assert_allclose(w.days, w.exposure_s / 86400)
    for r in w.itertuples():
        np.testing.assert_allclose(
            operational(r.matched, r.unmatched, r.exposure_s, r.detected, r.covered),
            [r.episode_precision, r.workload, r.event_recall],
        )
    save("operational_workload", w)
    save("maintenance_burden_scenarios", burden(w))
    a = old("anomaly_development_metrics")
    s = pd.concat([old("supervised_" + k + "_metrics") for k in ["native", "common"]])
    a["normal_rate"] = a.normal_exceedance
    z = pd.concat([a, s], ignore_index=True).merge(
        w[KEY + ["measured_total_s", "measured_longest_s"]], on=KEY, validate="1:1"
    )
    e.require(len(z) == 224 and z.loc[z.detected == 0, "lead_min"].isna().all(), "lead")
    np.testing.assert_allclose(z.ap - z.prevalence, z.lift, atol=1e-12)
    np.testing.assert_allclose(z.ap / z.prevalence, z.ratio)
    z["availability_loss"] = 1 - z.scored / z.eligible
    np.testing.assert_allclose(1 - z.availability_loss, z.coverage)
    z["policy"] = (
        z.scenario.str.split("_").str[0].replace({"native": "forecast", "common": "forecast"})
    )
    t = transfer(z[z.policy == "forecast"])
    save("generalization_comparison", t)
    save(
        "transfer_stability",
        t.pivot(
            index=PAIR[:4],
            columns="support",
            values=["F2_detected", "F3_detected", "delta_lift", "delta_workload"],
        ).pipe(flatten),
    )
    for axis, levels, keys, name in [
        ("support", ["native", "common"], ["id", "policy"], "robustness_analysis"),
        ("policy", ["primary", "budget"], ["id", "support"], "alarm_budget"),
    ]:
        l, r = [z[z[axis] == v].set_index(keys).sort_index() for v in levels]
        e.require(l.index.equals(r.index) and l.index.is_unique, "alignment")
        cols = MET + ["availability_loss", "scored"]
        save(
            name,
            pd.concat(
                [
                    l[cols].add_prefix(levels[0] + "_"),
                    r[cols].add_prefix(levels[1] + "_"),
                    (r[cols] - l[cols]).add_prefix("delta_"),
                ],
                axis=1,
            ).reset_index(),
        )
    save("sensitivity", old("paired_comparisons"))
    cuts = read(e.O / "threshold_summary.csv")
    diag = read(e.T / "scores.csv")
    q = s[s.support == "native"].merge(
        diag["id distinct repeated_fraction mode_share mode_pos mode_neg".split()],
        on="id",
        validate="1:1",
    )
    q = q.merge(
        cuts[["id", "equal", "distinct", "modal_share"]].add_prefix("ref_"),
        left_on="id",
        right_on="ref_id",
        validate="1:1",
    )
    u = read(e.A / "score_tie_summary.csv").rename(
        columns={"model": "id", "scenario": "tie_population"}
    )
    u = a[a.scenario == "primary_full"].merge(u, on="id", validate="1:1")
    u["mode_share"] = u.largest / u.negative
    u["repeated_fraction"] = u.repeated_rows / u.negative
    q["tie_population"] = "native scored"
    ties = pd.concat([q, u])
    ties["evaluation_rate"] = ties.raw_n / ties.scored
    e.require(len(ties) == 104, "ties")
    save(
        "score_tie_analysis",
        ties[
            KEY
            + "tie_population distinct repeated_fraction mode_share mode_pos mode_neg ties ref_equal ref_distinct ref_modal_share rate normal_rate evaluation_rate".split()
        ],
    )
    ab = read(e.A / "computational_benchmark.csv").rename(
        columns={"model": "id", "scenario": "batch"}
    )
    ab["relative_runtime"] = ab.inference_seconds.map(
        lambda x: relative(
            x,
            ab.set_index("id").at["Global", "inference_seconds"],
            ab.batch.unique().item(),
            "first 32768 common",
        )
    )
    ab["relative_size"] = ab.artifact_bytes / ab.set_index("id").at["Global", "artifact_bytes"]
    ab["batch_mean_ms"] = ab.inference_seconds * 1000 / 32768
    one = read(FINAL / "computational_benchmark.csv")
    save("anomaly_interface", one)
    ab["warm_single_ms"] = ab.id.map(one[one.operation == "one"].set_index("model").median_s) * 1000
    sb = read(e.I / "computational_metrics.csv")
    sb = sb.merge(
        s[s.support == "native"][["id", "train_s", "score_s", "scored", "throughput", "bytes"]],
        on=["id", "bytes"],
        validate="1:1",
    )
    e.require(len(sb) == 96 and len(ab) == 8, "benchmarks")
    sb["batch_mean_ms"] = 1000 * sb.score_s / sb.scored
    np.testing.assert_allclose(sb.throughput, sb.scored / sb.score_s)
    sb["features"] = sb.feature_set.map(
        {k: len(v) for k, v in read(e.I / "feature_contract.json")["ordered_sets"].items()}
    )
    sb["context"] = sb.feature_set.map({"A": "current", "B": "seven consecutive"})
    sb["batch"] = "36 synthetic interface rows"
    sb["artifact_bytes"] = sb.pop("bytes")
    bench = pd.concat([ab, sb], ignore_index=True)
    save("computational_efficiency", bench)
    save(
        "benchmark_comparability",
        dict(
            anomaly_interface=read(FINAL / "runtime_environment.json"),
            forecast_interface=read(e.I / "runtime.json"),
            strata=[
                "anomaly comparison 32768 common",
                "anomaly final by operation and n",
                "forecast ranking by scored population",
                "forecast frozen interface 36",
            ],
            cross_environment_ratios=False,
        ),
    )
    z = z.merge(
        bench.drop(columns=["train_s", "score_s", "scored", "throughput"]), on="id", validate="m:1"
    )
    e.require(len(z) == 224, "matrix")
    for group, name in [(True, "supervised"), (False, "anomaly")]:
        save(
            name + "_decision_matrix", z[z.policy.eq("forecast") == group].dropna(axis=1, how="all")
        )
    p = pd.concat([frontier(g) for _, g in z.groupby(GROUP, dropna=False)])
    prior = read(e.D / "pareto_analysis.csv")
    p = p.merge(
        prior[["id", "support", "front", "conditional_front"]],
        on=["id", "support"],
        how="left",
        validate="m:1",
    )
    hist = read(e.A / "pareto_frontiers.csv")
    save("historical_frontiers", hist)
    ops = hist[hist.frontier == "operations"].rename(
        columns={"model": "id", "status": "operations_status"}
    )
    p = p.merge(
        ops[["id", "scenario", "operations_status"]],
        on=["id", "scenario"],
        how="left",
        validate="1:1",
    )
    p["changed"] = (p.status.eq("frontier") != p.front).where(p.front.notna())
    save(
        "pareto_analysis",
        p[
            KEY
            + "event_recall warning_fraction lift measured_longest_s workload status dominators front conditional_front operations_status changed".split()
        ],
    )
    readiness = read(e.V / "readiness_assessment.json")
    e.require(
        not any(
            readiness[k]
            for k in ["independently_validated", "production_approved", "heldout_access"]
        ),
        "approval",
    )
    save("prospective_protocol", protocol(read(e.V / "prospective_evaluation_protocol.json")))
    assessment(save, readiness)
    summary = dict(
        primary=int(a[a.scenario == "primary_full"].detected.sum()),
        F2=int(t.F2_detected.sum()),
        F3=int(t[t.support == "native"].F3_detected.sum()),
        both=int((t.F2_detected * t.F3_detected).sum()),
        below_24h=int((s.hours.eq(24) & s.lift.lt(0)).sum()),
    )
    e.require(list(summary.values()) == [3, 0, 31, 0, 48], "historical reconciliation")
    save("final_evaluation_summary", dict(summary, rows=len(z), pairs=len(t) // 2, selection=False))
    save("aggregate_sources", used)


def flatten(df):
    df.columns = ["_".join(x) for x in df.columns]
    return df.reset_index()


def burden(w):
    return pd.concat(
        [
            w[KEY + ["workload"]].assign(assumed_minutes=m, minutes_day=w.workload * m)
            for m in (1, 5, 10)
        ]
    )


def assessment(save, readiness):
    verified, partial, unknown, absent, pending = (
        "VERIFIED_WITHIN_RESEARCH_SCOPE",
        "PARTIALLY_VERIFIED",
        "NOT_VERIFIED",
        "NOT_AVAILABLE",
        "PENDING_OWNER_APPROVAL",
    )
    rows = [
        ("Detection consistency", partial, "Two dependent events, no dual detection"),
        ("Actionable duration", pending, "Owner must define intervention time"),
        ("Inspection budget", pending, "No approved maximum workload"),
        ("Maintenance log coverage", unknown, "Reporting gaps unknown"),
        ("Delivery latency", unknown, "Receipt clocks unverified"),
        ("Streaming parity", partial, "Offline fixtures only"),
        ("Missing inputs", partial, "Abstention and resets specified"),
        ("Independent events", absent, "No prospective failures"),
        ("Independent assets", absent, "No external fleet"),
        ("Operator response", pending, "Escalation procedure unsigned"),
        ("Safety review", unknown, "No operational clearance"),
        ("Reproducibility", verified, "Scoped aggregate replay"),
    ]
    save("acceptance_assessment", pd.DataFrame(rows, columns=["criterion", "status", "reason"]))
    save(
        "independent_evidence_gaps",
        pd.DataFrame(
            rows[:-1]
            + [
                ("Recovery time", unknown, "Verify maintenance release times"),
                ("Historical exposure", partial, "Broad EDA and reused F2"),
            ],
            columns=["gap", "status", "reason"],
        ),
    )
    save(
        "deployment_readiness",
        dict(
            historical=readiness,
            stages={
                "Research reproducibility": verified,
                "Offline performance": partial,
                "Independent validation": absent,
                "Engineering integration": partial,
                "Operational acceptance": pending,
                "Production authorization": unknown,
            },
        ),
    )


if __name__ == "__main__":
    sys.addaudithook(e.guard)
    build(Path(sys.argv[1]))
