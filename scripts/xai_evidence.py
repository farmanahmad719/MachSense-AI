"""Observed behavior and attribution are distinct evidence levels."""

import json
import numpy as np
import pandas as pd
from scripts.xai_review import csv, inputs
from scripts.xai_samples import DEEP, LOCAL, save
from src import state_aware as state
from src.explainability import Explainer, OLD, R, WARN, _registry, family


def events():
    metrics = csv("computational_metrics").set_index("model")
    examples = csv("local_explanation_summary")
    w = (
        pd.read_csv(OLD / "warning_reliability_summary.csv")
        .query("scenario in ['native','primary_full']")
        .set_index("id")
    )
    m = pd.read_csv(OLD / "supervised_native_metrics.csv").set_index("id")
    tie = pd.read_csv(R / "model_evaluation/steps_09_15/v1/score_tie_analysis.csv").set_index("id")
    records = sum([json.loads((LOCAL / f"cases{i}.json").read_bytes()) for i in range(1, 4)], [])
    output = []
    coverage = []
    signal = []
    mask = []
    outcome = []
    for k, r in _registry().items():
        f = r["kind"]
        x, meta, bg = inputs(k)
        event = r["evaluated_event"]
        t = metrics.loc[k]
        h = w.loc[k]
        subset = examples.query("model==@k")
        in_window = subset[(subset.lead_min > 0) & (subset.lead_min <= r["horizon_hours"] * 60)]
        outcome.append(
            dict(
                model=k,
                event=event,
                detected=int(h.detected),
                coverage=h.warning_fraction,
                lead=h.lead_min,
                longest=h.measured_longest_s,
                matched=int(h.matched),
                window_raw=h.window_raw,
                window_active=h.window_active,
                observed_cases=len(in_window),
                below=(in_window.margin < 0).sum(),
                equal=(in_window.margin == 0).sum(),
                above=(in_window.margin > 0).sum(),
                unavailable_rows=m.at[k, "unavailable"] if k in m.index else None,
                modal_share=tie.at[k, "mode_share"],
                ties=tie.at[k, "ties"],
            )
        )
        coverage.append(
            dict(
                model=k,
                role=r["role"],
                family=f,
                intrinsic={
                    "Global": "max",
                    "State": "lookup",
                    "PCA": "loadings",
                    "IF": "paths",
                    "LR": "coefficients",
                    "RF": "MDI",
                    "XGB": "gain",
                }[f],
                local=r["method"],
                global_summary="bounded mean absolute by stratum",
                rows=t.n,
                shap="path" if f in ["RF", "XGB"] else "not run",
                additivity="verified" if pd.notna(t.max_error) else "nonadditive",
                max_error=t.max_error,
                repeat=True,
                faithfulness=k in DEEP,
                background=k in DEEP and f in ["LR", "IF", "RF", "XGB"],
                interaction=k in DEEP and f in ["RF", "XGB"],
                limitations="enriched sample, no causal inference",
                unsupported=(
                    "isolation TreeSHAP on normalized score" if f == "IF" else "causal attribution"
                ),
            )
        )
        cases = [r for r in records if r["model_id"] == k]
        for i, row in enumerate(cases):
            if meta.shared_case[i] != "precursor":
                continue
            effects = row["sensor_group_contributions"]
            total = sum(map(abs, effects.values()))
            for sensor in state.ANALOG:
                terms = {
                    n: v for n, v in row["feature_contributions"].items() if family(n) == sensor
                }
                feat = max(terms, key=lambda n: abs(terms[n]))
                diff = x.iloc[i][sensor] - bg[sensor].iloc[:32].median()
                output.append(
                    dict(
                        model=k,
                        event=event,
                        timestamp=x.index[i],
                        lead_min=meta.lead_min[i],
                        within_horizon=meta.lead_min[i] <= 60 * r["horizon_hours"],
                        sensor=sensor,
                        vs_training_median=np.sign(diff),
                        feature=feat,
                        method=r["method"],
                        effect=effects[sensor],
                        share=abs(effects[sensor]) / total if total else None,
                        margin=row["threshold_margin"],
                        historical_detection=int(h.detected),
                        alternative="regime or sensor shift",
                        limit="sampled, no cause verified",
                    )
                )
        if k in ["Global", "LR-U-F1-1h-B", "LR-U-F2-1h-B"]:
            for sensor in state.ANALOG:
                for description, condition in [
                    ("normal", meta.shared_case == "normal"),
                    ("early", meta.shared_case.eq("precursor") & meta.lead_min.gt(60)),
                    ("late", meta.shared_case.eq("precursor") & meta.lead_min.le(60)),
                ]:
                    a = x[sensor].to_numpy()[condition]
                    signal.append(
                        dict(
                            source=meta.source[0],
                            event=event,
                            sensor=sensor,
                            band=description,
                            n=len(a),
                            mean_minus_training_median=a.mean() - bg[sensor][:32].median(),
                            states=meta.state[condition].nunique(),
                        )
                    )
        if k == "State":
            obj = Explainer(k)
            st, z = obj.conditional(x)
            glob = Explainer("Global")
            z0 = glob.values(x[state.ANALOG])[0]
            for i, code in enumerate(state.encode(x).cat.codes):
                for j, n in enumerate(state.ANALOG):
                    mask.append(
                        dict(
                            timestamp=x.index[i],
                            sensor=n,
                            state=meta.state[i],
                            support=int(obj.m["count"][code]),
                            mean=obj.m["mean"][code, j],
                            scale=obj.m["std"][code, j],
                            local_z=z.iloc[i, j],
                            global_z=z0[i, j],
                            reason=st.fallback_reason.iloc[i],
                        )
                    )
    details = pd.DataFrame(output)
    save("precursor_detail", details, LOCAL)
    details["band"] = np.where(details.lead_min <= 60, "last hour", "earlier")
    keys = [
        "model",
        "event",
        "band",
        "within_horizon",
        "sensor",
        "method",
        "historical_detection",
        "alternative",
        "limit",
    ]
    evidence = details.groupby(keys, as_index=False).agg(
        cases=("feature", "size"),
        typical_driver=("feature", lambda a: a.mode().iloc[0]),
        mean_effect=("effect", "mean"),
        mean_share=("share", "mean"),
        mean_margin=("margin", "mean"),
        above_training_median=("vs_training_median", lambda a: (a > 0).mean()),
    )
    for name, data in [
        ("failure_precursor_evidence", evidence),
        ("explainability_coverage_matrix", coverage),
        ("observed_changes", signal),
        ("state_reference_comparison", mask),
        ("alert_evidence", outcome),
    ]:
        save(name, pd.DataFrame(data))
    save(
        "root_cause_evidence_levels",
        dict(
            observed="Level 1 measured sensor and state changes",
            attributed="Level 2 model effect under specified reference",
            verified_cause=None,
            limit="Level 3 requires independent maintenance adjudication",
        ),
    )
    fields = {k: sorted({type(d[k]).__name__ for d in records}) for k in records[0]}
    save(
        "explanation_output_contract",
        dict(
            version="1.0",
            required=[
                n
                for n in fields
                if n not in ["segment", "event", "case", "input_hash", "episode_id"]
            ],
            research_extensions=["segment", "event", "case", "input_hash", "episode_id"],
            observed_types=fields,
            nullable_on_abstention=[
                "score",
                "threshold_margin",
                "base_value",
                "feature_contributions",
                "sensor_group_contributions",
                "dominant_sensors",
                "additivity_error",
            ],
            warning=WARN,
            unknown_alert=None,
        ),
    )
    out = pd.DataFrame(outcome)
    assert len(metrics) == 104 and out[out.model.isin(m.index)].groupby(
        "event"
    ).detected.sum().to_dict() == {"F2": 0, "F3": 31}
    assert out[~out.model.isin(m.index)].detected.sum() == 3
    save(
        "final_explainability_summary",
        dict(
            models=len(metrics),
            cases=len(records),
            additive=int(metrics.max_error.notna().sum()),
            matched=int(examples.case.eq("Matched").sum()),
            unmatched=int(examples.case.eq("Unmatched").sum()),
            repeated=int(csv("explanation_stability").experiment.eq("repeat").sum()),
            mechanical_cause=None,
            approved=False,
        ),
    )
