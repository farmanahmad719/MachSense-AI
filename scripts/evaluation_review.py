"""Build the four checked evaluation phases in a new directory."""

import json, sys, time, platform, subprocess
from importlib.metadata import version
from pathlib import Path
from itertools import product
import psutil
import pandas as pd
import numpy as np

from scripts import evaluation_evidence as e
from scripts.evaluation_evidence import A, S, D, I, K, O, H, V, T, ROOT, OUT
from src.consolidated_evaluation import (
    check,
    equal,
    unique,
    MODELS,
    SCENARIOS,
    GRID,
    SCOPES,
    verify_grid,
    registry,
    baseline,
    point,
    events,
    timing,
    reconcile,
    population,
    ratio,
)

KEY = ["id", "support"]
AN = ["model", "scenario"]
IDENT = [
    "scope",
    "id",
    "scenario",
    "support",
    "population",
    "algorithm",
    "configuration",
    "weight",
    "fold",
    "hours",
    "event",
]


def table(df, cols):
    return df[IDENT + cols.split()].copy()


def setup(get, hashes):
    folds = get(S / "fold_specification.json")
    check(
        folds["exclusive"]
        and folds["start"][:10] == "2020-02-01"
        and folds["horizons_hours"] == [1, 6, 12, 24],
        "start",
    )
    check(len(folds["folds"]) == 2, "folds")
    for i, f in enumerate(folds["folds"], 1):
        start, end = [("2020-05-01", "2020-06-01"), ("2020-06-01", "2020-07-11")][i - 1]
        check(
            f["fold"] == i
            and f["evaluation_event"] == f"F{i+1}"
            and f["train_events"] == ["F1", "F2"][:i]
            and f["train_end"] == f["evaluation_start"] == start + " 00:00:00"
            and f["evaluation_end"] == end + " 00:00:00",
            "fold specification",
        )
    policy = get(I / "alert_policy.json")
    ref = get(O / "threshold_registry.json")
    approval = get(O / "approval.json")
    check(
        hashes[policy["threshold_registry"]] == policy["sha256"]
        and hashes[approval["policy"]] == ref["policy"] == approval["sha256"]
        and ref["approval"] == hashes[(O / "approval.json").as_posix()],
        "threshold authorization",
    )
    check(
        (policy["persistence_seconds"], policy["max_gap_seconds"], policy["comparison"])
        == (30, 20, "strict >"),
        "policy",
    )
    summary = get(O / "threshold_summary.csv")
    ids = get(I / "model_registry.json")
    for group in (ids, ref["rows"], summary.id):
        unique(group, GRID, "registry grid")
    schemas = get(I / "feature_contract.json")["ordered_sets"]
    for key, row in ids.items():
        family, w, fold, h, c, event = GRID[key]
        check(
            (
                row["model_id"],
                row["family"],
                row["training_fold"],
                row["horizon_hours"],
                row["feature_set"],
                row["evaluated_event"],
                row["weighting"],
            )
            == (key, family, fold, h, c, event, "balanced" if w == "B" else "unweighted"),
            key,
        )
        check(
            row["features"] == schemas[c]
            and row["threshold_registry_sha256"] == policy["sha256"]
            and row["threshold"] == ref["rows"][key]["threshold"]
            and row["persistence_seconds"] == 30
            and row["max_gap_seconds"] == 20,
            key,
        )
        for file in [row["estimator"], row["scaler"]]:
            if file:
                check(hashes[file["path"]] == file["sha256"], key)
    reconcile(summary, pd.DataFrame(ref["rows"].values()), ["id"])
    models = get(A / "model_registry.json")
    unique([r["model"] for r in models], MODELS, "detectors")
    roles = get(A / "model_selection_decision.json")["roles"]
    for r in models:
        check(
            r["persistence_seconds"] == 30
            and r["max_gap_seconds"] == 20
            and r["direction"] == "higher, strict >"
            and len(r["features"]) == r["feature_count"],
            r["model"],
        )
        check(hashes[r["configuration"]] == r["configuration_sha256"], r["model"])
        for k, h in r["artifacts"].items():
            check(hashes[k] == h, k)
        r["role"] = roles[r["model"]]
        if r["family"] == "pca":
            r["components"] = json.loads((ROOT / r["configuration"]).read_bytes())["k"]
        r["score_type"] = {
            "Global": "max absolute z",
            "State": "state conditional max absolute z",
        }.get(
            r["model"],
            "negative sklearn score_samples" if r["model"].startswith("IF") else "SPE / d",
        )
    auth = get(H / "authorization_record.json")
    check(
        auth["verified"]
        and auth["candidates"] == ["Global", "IF-C", "PCA-C"]
        and hashes[auth["protocol"]] == auth["approved_sha256"],
        "historic approval",
    )
    readiness = get(V / "readiness_assessment.json")
    check(
        not readiness["independently_validated"] and not readiness["production_approved"],
        "readiness",
    )
    return (
        models,
        ids,
        dict(
            scopes=dict(
                zip(
                    SCOPES,
                    [
                        "Normal-reference deviations on validation F3",
                        "Uncalibrated rankings on F2 and F3",
                        "Published F4 comparison only, earlier exploration exposed the record",
                        "No independent validation available",
                    ],
                )
            ),
            folds=folds,
            persistence=policy,
            historical_authorization=auth["approved_sha256"],
            readiness=readiness,
            semantics=get(T / "output_contract.json"),
            schemas=schemas,
            target="t < onset <= t + H; t + H < B and t + H <= G; eligible non-active rows only",
            tolerance="atol=rtol=1e-10; equal missing values required",
        ),
    )


def prepare(get, models, ids, hashes):
    a = get(A / "population_comparison.csv")
    unique(zip(a.model, a.scenario), product(MODELS, SCENARIOS), "anomaly populations")
    a = a.merge(
        pd.DataFrame(models)[
            ["model", "family", "score_type", "reference_rows", "calibration", "role"]
        ],
        on="model",
        validate="m:1",
    )
    a = a.rename(
        columns=dict(
            model="id", family="algorithm", valid="scored", normal="negative", seconds="exposure_s"
        )
    )
    a = a.assign(
        scope=SCOPES[0],
        event="F3",
        hours=24,
        fold=np.nan,
        configuration=np.nan,
        weight=np.nan,
        eligible=a.total,
        unavailable=a.excluded,
        train_n=a.reference_rows,
        support=np.where(a.scenario.str.endswith("full"), "native", "common"),
        population=np.where(a.scenario.str.endswith("full"), a.id, "eight-way intersection"),
        warning_fraction=a.warning_pct / 100,
        days=a.exposure_s / 86400,
        prevalence=a.positive / a.scored,
    )
    a["threshold_policy"] = np.where(
        a.scenario.str.startswith("primary"), "validation normal P99", "matched budget diagnostic"
    )
    s = pd.concat([get(D / "decision_matrix.csv"), get(D / "common_matrix.csv")], ignore_index=True)
    for label in ("native", "common"):
        verify_grid(s[s.support == label])
    check(len(s) == 192, "unexpected support")
    s = s.assign(
        scope=SCOPES[1],
        scenario=s.support,
        threshold_policy="training normal P99",
        score_type=s.id.map({k: v["score_type"] for k, v in ids.items()}),
    )
    fs = get(S / "fold_summary.csv")
    fa = get(S / "feature_availability.csv")
    for r in s.itertuples():
        f = fs[(fs.fold == r.fold) & (fs.hours == r.hours) & (fs.side == "evaluation")].iloc[0]
        check((f.raw, f.eligible, f.events) == (r.total, r.eligible, r.event), r.id)
        sub = fa[(fa.fold == r.fold) & (fa.hours == r.hours)]
        tr = sub[(sub.side == "train") & (sub.configuration == r.configuration)].iloc[0]
        check((r.train_n, r.train_pos) == (tr.ready, tr.positive), r.id)
        ev = sub[(sub.side == "evaluation") & (sub.configuration == r.configuration)].iloc[0]
        s.loc[r.Index, "feature_availability"] = ev.ready / r.eligible
        check(
            ev.eligible == r.eligible
            and r.unavailable == r.eligible - r.scored
            and r.excluded == r.total - r.eligible,
            r.id,
        )
        if r.support == "native":
            check(ev.ready == r.scored, r.id)
            equal([ev.exposure_days, ev.window_pct / 100], [r.days, r.warning_fraction], r.id)
        else:
            check(r.scored <= ev.ready and r.population == "intersection", r.id)
    s["positive"] = s.tp + s.fn
    s["negative"] = s.tn + s.fp
    s["source"] = np.where(
        s.support == "native",
        (D / "decision_matrix.csv").as_posix(),
        (D / "common_matrix.csv").as_posix(),
    )
    a["source"] = (A / "population_comparison.csv").as_posix()
    a["feature_availability"] = a.id.map(a[a.scenario == "primary_full"].set_index("id").coverage)
    pop = pd.concat([a, s], ignore_index=True)
    for r in pop.itertuples():
        check(r.positive + r.negative == r.scored, r.id)
        equal(population(r.eligible, r.scored, r.positive), [r.prevalence, r.coverage], r.id)
        equal(r.exposure_s / 86400, r.days, r.id)
    pop["eligibility_exclusions"] = pop.total - pop.eligible
    pop["support_exclusions"] = pop.eligible - pop.scored
    ref = a[(a.id == "Global") & (a.scenario == "primary_full")].iloc[0]
    check(ref.scored == ref.eligible, "full label support")
    pop["eligible_prevalence"] = ref.prevalence
    pop["eligible_positive"] = ref.positive
    for r in fs[fs.side == "evaluation"].itertuples():
        pop.loc[(pop.fold == r.fold) & (pop.hours == r.hours), "eligible_positive"] = r.positive
        pop.loc[(pop.fold == r.fold) & (pop.hours == r.hours), "eligible_prevalence"] = (
            r.positive / r.eligible
        )
    common = pop[pop.support == "common"]
    check(
        common.groupby(["scope", "scenario", "event", "hours"])[
            ["scored", "positive", "negative", "exposure_s"]
        ]
        .nunique()
        .eq(1)
        .all()
        .all(),
        "intersection",
    )
    hold = get(H / "aligned_validation_test_comparison.csv")
    hold = hold.pivot(index=AN, columns="metric", values="test").reset_index()
    unique(
        zip(hold.model, hold.scenario), product(["Global", "IF-C", "PCA-C"], SCENARIOS), "F4 scope"
    )
    hold = hold.assign(
        scope=SCOPES[2],
        event="F4",
        hours=24,
        support=np.where(hold.scenario.str.endswith("full"), "native", "common"),
        population=np.where(
            hold.scenario.str.endswith("full"), hold.model, "three-way intersection"
        ),
    )
    held = get(H / "common_population_summary.csv")
    for r in held.itertuples():
        h = hold[(hold.model == r.model) & (hold.scenario == r.scenario)].iloc[0]
        equal(
            [r.valid, r.positive, r.negative, r.seconds, r.warning_pct],
            [h.rows, h.tp + h.fn, h.tn + h.fp, h.Evaluable_monitored_seconds, h.warning_pct],
            r.model,
        )
    reg = pop[IDENT + ["source", "score_type", "threshold_policy"]].copy()
    hist = hold.rename(columns={"model": "id"})[
        ["scope", "id", "scenario", "support", "population", "hours", "event"]
    ]
    hist = hist.merge(
        a[["id", "scenario", "algorithm", "score_type", "threshold_policy"]], on=["id", "scenario"]
    )
    hist["source"] = (H / "aligned_validation_test_comparison.csv").as_posix()
    reg = pd.concat(
        [
            reg,
            hist,
            pd.DataFrame(
                [dict(scope=SCOPES[3], source=(V / "readiness_assessment.json").as_posix())]
            ),
        ],
        ignore_index=True,
    )
    reg["evidence_id"] = (
        reg.scope + "_" + reg.id.fillna("assessment") + "_" + reg.scenario.fillna("status")
    )
    reg["sha256"] = reg.source.map(hashes)
    reg["origin"] = np.where(reg.scope.isin([SCOPES[0], SCOPES[2]]), "05", "06")
    reg["authorization"] = reg.scope.map(
        dict(
            zip(
                SCOPES,
                [
                    "development aggregate",
                    "development aggregate",
                    "published aggregate only",
                    "status only",
                ],
            )
        )
    )
    reg["availability"] = np.where(reg.scope == SCOPES[3], "assessment only", "available")
    reg["limitations"] = reg.scope.map(
        dict(
            zip(
                SCOPES,
                [
                    "one validation event",
                    "two reused development events",
                    "partial coverage and prior exploration",
                    "no independent data",
                ],
            )
        )
    )
    registry(reg)
    return a, s, pop, hold, reg, fa, fs


def references(get, a, s, models):
    b = get(S / "naive_baseline_comparison.csv").set_index(
        ["fold", "hours", "configuration"], verify_integrity=True
    )
    rows = []
    for r in s.itertuples():
        z = baseline(r.train_pos, r.train_n, r.positive, r.negative, r.ap)
        equal(
            [r.lift, r.ratio, r.constant_auc],
            [z["ap_lift"], z["ap_ratio"], z["constant_auc"]],
            r.id,
        )
        ref = b.loc[r.fold, r.hours, r.configuration]
        equal(z["train_constant"], ref.train_prevalence, r.id)
        if r.support == "native":
            equal(
                [
                    ref.constant_ap,
                    ref.constant_roc_auc,
                    ref.accuracy,
                    ref.days,
                    ref.evaluation_prevalence,
                ],
                [r.prevalence, 0.5, z["always_accuracy"], r.days, r.prevalence],
                r.id,
            )
            equal(
                [
                    ref.precision,
                    ref.recall,
                    ref.specificity,
                    ref.f1,
                    ref.balanced_accuracy,
                    ref.episodes,
                    ref.matched,
                    ref.unmatched,
                    ref.event_recall,
                    ref.episode_precision,
                    ref.lead_seconds,
                ],
                [np.nan, 0, 1, 0, 0.5, 0, 0, 0, 0, np.nan, np.nan],
                r.id,
            )
        rows.append(
            dict(
                **z,
                always_episodes=0,
                always_detected=0,
                always_unmatched=0,
                always_workload=ratio(0, r.days),
                always_event_recall=ratio(0, r.covered),
                always_episode_precision=np.nan,
                always_lead_s=np.nan,
            )
        )
    base = pd.concat([table(s, "ap prevalence days"), pd.DataFrame(rows)], axis=1)
    z = a.rename(columns={"id": "model"})
    for name in ["point_level_comparison", "operational_comparison", "persistence_comparison"]:
        t = get(A / (name + ".csv"))
        if name == "point_level_comparison":
            t = t.rename(columns={"coverage": "within_mask_coverage"})
        reconcile(z, t, AN)
        z = z.merge(t, on=list(z.columns.intersection(t.columns)), validate="1:1")
    check(len(z) == 32, "anomaly joins")
    z = z.rename(
        columns=dict(
            model="id",
            average_precision="ap",
            roc_auc="auc",
            raw="raw_n",
            persistent="active_n",
            Total_failure_events="documented",
            Eligible_failure_events="covered",
            Zero_coverage_events="zero",
            Detected_failure_events="detected",
            Missed_failure_events="missed",
            Matched_episodes="matched",
            Unmatched_episodes="unmatched",
            Unevaluable_episodes="unevaluable",
            Unmatched_episodes_per_monitored_day="workload",
        )
    )
    m = {r["model"]: r for r in models}
    for r in z.itertuples():
        field = "budget_threshold" if r.scenario.startswith("budget") else "threshold"
        equal(r.within_mask_coverage, 1 if r.support == "common" else r.coverage, "within mask")
        equal(r.threshold, m[r.id][field], r.id)
        equal(
            [r.rows, r.Evaluable_monitored_seconds, r.Evaluable_monitored_days, r.episodes],
            [r.scored, r.exposure_s, r.days, r.Total_alert_episodes],
            r.id,
        )
    z["event_recall"] = z.Event_recall_pct / 100
    z["episode_precision"] = z.Episode_precision_pct / 100
    z["lift"] = z.ap - z.prevalence
    z["ratio"] = z.ap / z.prevalence.where(z.prevalence > 0)
    z["lead_min"] = z.lead_seconds / 60
    z["warning_s"] = z.warning_fraction * z.hours * 3600
    z["source"] = (A / "point_level_comparison.csv").as_posix()
    z["global_ap"] = z.scenario.map(z[z.id == "Global"].set_index("scenario").ap)
    z["delta_global_ap"] = np.where(
        (z.support == "common") | (z.scored == z.total), z.ap - z.global_ap, np.nan
    )
    return base, z


def contrasts(s, pairs):
    check(
        len(pairs) == 768 and not pairs.duplicated(["support", "left_id", "right_id"]).any(),
        "pairs",
    )
    idx = s.set_index(KEY)
    left, right = [
        idx.loc[list(zip(pairs[c], pairs.support))].reset_index() for c in ["left_id", "right_id"]
    ]
    axes = ["fold", "hours", "configuration", "weight", "algorithm"]
    diff = left[axes].ne(right[axes])
    check(
        diff.sum(axis=1).eq(1).all() and (diff.idxmax(axis=1) == pairs.axis).all(), "pair alignment"
    )
    for k in pairs.filter(regex="^delta_"):
        col = k[6:]
        delta = right[col] - left[col]
        equal(delta, pairs[k], k)
        equal(delta / left[col].where(left[col] > 0), pairs["relative_" + col], col)
    pairs["AP_change_pp"] = 100 * pairs.delta_ap
    pairs["AP_change_percent"] = 100 * pairs.relative_ap
    pairs["balanced_minus_unweighted_ap"] = (-pairs.delta_ap).where(pairs.axis == "weight")
    pairs["comparison"] = np.where(pairs.same_evaluation_rows, "aligned", "context only")
    return pairs


def points(get, s, z, fa):
    for n in ["point_metrics", "operational_metrics", "sustained_warning", "exposure_summary"]:
        reconcile(s, get(O / (n + ".csv")), KEY)
    reconcile(s[s.support == "common"], get(O / "common_support_metrics.csv"), KEY)
    ranks = get(K / "comparison.csv")
    cuts = get(O / "threshold_summary.csv")
    for label in ["native", "common"]:
        d = s[s.support == label]
        reconcile(d, cuts, ["id"])
        ranks_local = ranks.rename(columns={"eval_events": "event"})
        if label == "common":
            ranks_local = (
                ranks_local[["id"] + [k for k in ranks if k.startswith("common_")]]
                .rename(columns=lambda k: k.removeprefix("common_"))
                .rename(columns={"n": "scored"})
            )
        else:
            ranks_local = ranks_local.rename(
                columns={"eval_n": "scored", "eval_pos": "positive", "eval_neg": "negative"}
            )
            equal(
                d.set_index("id").sort_index().coverage,
                ranks.set_index("id").sort_index().available_pct / 100,
                "availability",
            )
        reconcile(d, ranks_local, ["id"])
    pa = contrasts(s, get(D / "paired_comparisons.csv"))
    data = pd.concat([z, s], ignore_index=True)
    rows = []
    checks = []
    for r in data.itertuples():
        if r.scope == SCOPES[1]:
            sub = fa[(fa.fold == r.fold) & (fa.hours == r.hours) & (fa.side == "evaluation")]
            valid = (
                sub[sub.configuration == r.configuration]
                if r.support == "native"
                else sub[sub.ready == r.scored]
            )
            check(
                len(valid) > 0 and valid.positive.nunique() == 1 and valid.negative.nunique() == 1,
                r.id,
            )
            equal([r.positive, r.negative], [valid.iloc[0].positive, valid.iloc[0].negative], r.id)
        m = point(r.tp, r.fp, r.tn, r.fn, r.positive, r.negative, r.scored)
        check(r.raw_n == r.tp + r.fp and r.active_n <= r.raw_n, "threshold counts")
        for k, val in m.items():
            key = (
                "normal_exceedance"
                if k == "fpr" and r.scope == SCOPES[0]
                else "normal_rate" if k == "fpr" else k
            )
            ref = getattr(r, key, np.nan)
            present = k != "fnr" and not (k == "accuracy" and r.scope == SCOPES[0])
            if present:
                equal(val, ref, r.id + " " + k)
            checks.append(
                dict(
                    id=r.id,
                    scenario=r.scenario,
                    metric=k,
                    reported=ref,
                    derived=val,
                    difference=val - ref,
                    status="verified" if present else "derived only",
                )
            )
        rows.append(m)
    out = table(
        data, "scored positive negative tp fp tn fn raw_n active_n prevalence ap auc lift ratio"
    )
    out["raw_fraction"] = out.raw_n / out.scored
    return pd.concat([out, pd.DataFrame(rows)], axis=1), pd.DataFrame(checks), pa


def warning(get, s, z):
    ev = get(O / "event_detection.csv")
    reconcile(ev, get(O / "warning_coverage.csv"), KEY)
    reconcile(
        s,
        ev.rename(
            columns=dict(
                Event="event",
                Matched_episodes="matched",
                First_alert="first_activation",
                Lead_time_minutes="lead_min",
            )
        ),
        KEY,
    )
    ev = ev.set_index(KEY)
    s = s.copy()
    s["lead_seconds"] = s.lead_min * 60
    ep = get(O / "episode_evaluation.csv")
    an = get(A / "episode_reliability.csv").rename(
        columns=dict(
            model="id",
            status="Status",
            raw_start="exceedance_start",
            activation="Alert_start",
            last="last_active",
            post_seconds="duration_s",
        )
    )
    onset = an.onset.dropna().unique()
    check(len(onset) == 1 and set(an.event.dropna()) == {"F3"}, "anomaly event")
    groups = []
    for df, keys in [(ep, KEY), (an, ["id", "scenario"])]:
        for col in ["Alert_start", "last_active", "exceedance_start"]:
            df[col] = pd.to_datetime(df[col])
        check((df.Alert_start - df.exceedance_start).dt.total_seconds().ge(30).all(), "backdating")
        equal((df.last_active - df.Alert_start).dt.total_seconds(), df.duration_s, "episode spans")
        groups.append(dict(list(df.groupby(keys))))
    data = pd.concat([z, s], ignore_index=True)
    details = []
    for r in data.itertuples():
        a = r.scope == SCOPES[0]
        key = (r.id, r.scenario)
        episodes = groups[int(a)].get(key, an.iloc[:0] if a else ep.iloc[:0])
        if a:
            failure = pd.Timestamp(onset[0])
        else:
            event = ev.loc[key]
            failure = pd.Timestamp(event.Failure_start)
            equal(
                [event.Observed_hours * 3600, event.Coverage_pct / 100],
                [r.warning_s, r.warning_fraction],
                r.id,
            )
            check((event.Status == "Detected") == bool(r.detected), r.id)
        er, pr = events(
            r.documented,
            r.covered,
            r.zero,
            r.detected,
            r.missed,
            r.episodes,
            r.matched,
            r.unmatched,
            r.unevaluable,
        )
        equal(
            [er, pr, ratio(r.unmatched, r.days)],
            [r.event_recall, r.episode_precision, r.workload],
            r.id,
        )
        hits = episodes[episodes.Status == "Matched"].sort_values("Alert_start")
        check(
            len(episodes) == r.episodes
            and len(hits) == r.matched
            and episodes.Status.eq("Unmatched").sum() == r.unmatched,
            r.id,
        )
        first = hits.Alert_start.min()
        lead = (failure - first).total_seconds()
        equal(lead, r.lead_seconds, r.id)
        lo = failure - pd.Timedelta(hours=r.hours)
        active = episodes[(episodes.last_active >= lo) & (episodes.Alert_start < failure)]
        spans = (
            active.last_active.clip(upper=failure) - active.Alert_start.clip(lower=lo)
        ).dt.total_seconds()
        longest = spans.max() if len(spans) else 0
        total = spans.sum()
        if not a:
            equal([total, longest], [r.active_before_s, r.longest_s], r.id)
        coverage, minutes, hours = timing(r.hours, r.warning_s, r.detected, lead, longest, total)
        equal([coverage, minutes], [r.warning_fraction, r.lead_min], r.id)
        details.append(
            dict(
                failure_onset=failure,
                first_matched_activation=first,
                first_matched_run_start=hits.exceedance_start.min(),
                last_matched_active=hits.last_active.max(),
                first_qualification_s=(first - hits.exceedance_start.min()).total_seconds(),
                matched_active_observations=hits.active_rows.sum(),
                lead_hours=hours,
                measured_longest_s=longest,
                measured_total_s=total,
                matched_singletons=int(hits.duration_s.eq(0).sum()),
            )
        )
    native = s[s.support == "native"]
    for label, d in s.groupby("support"):
        check(
            d.groupby("event").size().to_dict() == {"F2": 48, "F3": 48}
            and d.groupby("event").detected.sum().to_dict() == {"F2": 0, "F3": 31},
            label,
        )
    matrix = native.pivot(
        index=["algorithm", "configuration", "weight", "hours"], columns="event", values="detected"
    )
    check(len(matrix) == 48 and not matrix.eq(1).all(axis=1).any(), "transfer")
    outcome = table(
        data,
        "documented covered zero detected missed event_recall episodes matched unmatched unevaluable episode_precision warning_fraction warning_s exposure_s days workload",
    )
    warn = pd.concat(
        [
            table(
                data,
                "raw_n active_n recall detected matched unmatched workload warning_fraction lead_seconds lead_min window_raw window_active",
            ),
            pd.DataFrame(details),
        ],
        axis=1,
    )
    return outcome, matrix.reset_index(), warn


def build(folder):
    from scripts import evaluation_plots as plots

    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    images = folder / "plots"
    images.mkdir()
    checkpoints = []
    inputs = set()
    process = psutil.Process()

    def save(name, value):
        if isinstance(value, pd.DataFrame):
            value.to_csv(folder / (name + ".csv"), index=False, lineterminator="\n", mode="x")
        else:
            with (folder / (name + ".json")).open("x", encoding="utf8") as f:
                json.dump(value, f, indent=2, sort_keys=True, allow_nan=False)

    def begin():
        inputs.clear()
        return time.perf_counter(), set(folder.rglob("*"))

    def end(steps, summary, limit):
        files = sorted(
            p.relative_to(folder).as_posix() for p in set(folder.rglob("*")) - prior if p.is_file()
        )
        checkpoints.append(
            dict(
                steps=steps,
                status="pass",
                inputs=sorted(inputs),
                outputs=files,
                checks=summary,
                limitations=limit,
                elapsed_s=round(time.perf_counter() - start, 3),
                rss_bytes=process.memory_info().rss,
            )
        )
        print(steps, summary, flush=True)

    def get(path):
        inputs.add(path.as_posix())
        return e.load(path, hashes)

    start, prior = begin()
    audit = e.audit()
    hashes = audit["verified"]
    models, ids, scope = setup(get, hashes)
    a, s, pop, hold, reg, fa, fs = prepare(get, models, ids, hashes)
    save(
        "environment_information",
        dict(
            python=sys.version,
            platform=platform.platform(),
            packages={
                p: version(p)
                for p in [
                    "numpy",
                    "pandas",
                    "matplotlib",
                    "psutil",
                    "ipykernel",
                    "nbformat",
                    "nbclient",
                    "jupyter_client",
                    "ipython",
                ]
            },
            branch=subprocess.check_output(["git", "branch", "--show-current"], text=True).strip(),
            head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            access="Python open hook in build and notebook. Aggregate allowlist, original binaries hashed only. No OS-wide monitoring.",
        ),
    )
    save("evaluation_scope", scope)
    save(
        "threshold_references",
        get(O / "threshold_summary.csv")[
            ["id", "fold", "hours", "normal_n", "threshold", "rate", "tie_share"]
        ],
    )
    save("evidence_registry", reg)
    save("artifact_verification", audit)
    save("training_and_feature_support", fa)
    save("target_populations", fs)
    pop["covered"] = pop.covered.fillna(pop.warning_fraction.gt(0).astype(int))
    pop["zero"] = pop.zero.fillna(1 - pop.covered)
    pop = table(
        pop,
        "train_n eligible eligible_positive scored positive negative eligible_prevalence prevalence feature_availability coverage eligibility_exclusions support_exclusions exposure_s days covered zero warning_fraction",
    )
    save("population_audit", pop)
    save("common_support_audit", pop[pop.support == "common"])
    save(
        "historical_common_support",
        get(H / "common_population_summary.csv").assign(scope=SCOPES[2]),
    )
    plots.populations(images, fs, s)
    end(
        [1, 2],
        f"{len(hashes)} paths, {len(reg)} evidence records, 224 development strata",
        "No array reads. Fold 2 reuses F2.",
    )
    start, prior = begin()
    inputs.update(["population_audit.csv", "evaluation_scope.json", "evidence_registry.csv"])
    base, z = references(get, a, s, models)
    save("baseline_comparison", base)
    save("anomaly_methodology", models)
    save(
        "supervised_methodology",
        {
            k: {
                f: v[f]
                for f in (
                    "features",
                    "score_type",
                    "orientation",
                    "threshold",
                    "calibration_status",
                    "threshold_registry_sha256",
                )
            }
            for k, v in ids.items()
        },
    )
    save("anomaly_development_metrics", z)
    save("anomaly_historical_holdout_context", hold)
    plots.baselines(images, base, z)
    plots.anomaly(images, z)
    end(
        [3, 4],
        "192 analytical references, 32 anomaly strata, 12 published F4 strata",
        "F4 context only. Validation informed shortlist.",
    )
    start, prior = begin()
    inputs.update(
        [
            "anomaly_development_metrics.csv",
            "training_and_feature_support.csv",
            "population_audit.csv",
        ]
    )
    pt, checks, pa = points(get, s, z, fa)
    for label, d in s.groupby("support"):
        save("supervised_" + label + "_metrics", d)
    save("paired_comparisons", pa)
    save("point_level_metrics", pt)
    save("point_metric_verification", checks)
    plots.supervised(images, s)
    plots.point_plots(images, pt)
    end(
        [5, 6],
        f'96 per support, 768 contrasts, {checks.status.eq("verified").sum()} published metric checks',
        "No curve reconstruction. Adjacent rows dependent.",
    )
    start, prior = begin()
    inputs.update(
        [
            "supervised_native_metrics.csv",
            "supervised_common_metrics.csv",
            "anomaly_development_metrics.csv",
        ]
    )
    outcome, matrix, warn = warning(get, s, z)
    save("event_level_metrics", outcome)
    save("event_detection_matrix", matrix)
    save("warning_reliability_summary", warn)
    save(
        "anomaly_event_matrix",
        z.pivot(index="id", columns="scenario", values="detected").reset_index(),
    )
    save(
        "warning_lead_summary",
        table(
            warn,
            "detected failure_onset first_matched_run_start first_matched_activation lead_seconds lead_min lead_hours",
        ),
    )
    save(
        "warning_duration_summary",
        table(
            warn,
            "detected matched measured_longest_s measured_total_s matched_active_observations last_matched_active matched_singletons",
        ),
    )
    save(
        "evidence_limitations",
        pd.DataFrame(
            [
                ("independent validation", "unavailable", "No independent event cohort"),
                ("held-out replay", "prohibited", "Published three-candidate comparison only"),
                ("maintenance reporting", "unverified", "Sensor endpoint is a proxy"),
                ("actionability", "unknown", "No response time, costs or inspection budget"),
                ("ranking curves", "omitted", "No pointwise reconstruction from summary areas"),
                (
                    "first raw observation",
                    "limited",
                    "Start of first matched run only. No threshold traces",
                ),
                ("held-out timing trace", "omitted", "No row or episode reads for F4"),
                (
                    "anomaly eligible positives",
                    "reference",
                    "Global denominator; point prevalence uses scored support",
                ),
            ],
            columns=["topic", "status", "reason"],
        ),
    )
    native = lambda d: d[(d.support == "native") & (d.scope == SCOPES[1])]
    plots.event_plots(images, native(outcome), matrix, native(pt))
    plots.leads(images, warn)
    end(
        [7, 8],
        "F2 0/48, F3 31/48, both 0/48. Checked alert spans and leads.",
        "Two events only. Action time unknown.",
    )
    save("phase_checkpoints", checkpoints)
    save("table_digests", {p.name: e.digest(p) for p in folder.glob("*.csv")})


if __name__ == "__main__":
    sys.addaudithook(e.guard)
    build(ROOT / OUT)
