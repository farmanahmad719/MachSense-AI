# Notebook 06 · Step 14 · Formal comparison

> **Model ID guide.** The third field identifies the chronological fold. In model IDs, `F1` means Fold 1 (evaluates failure event F2) and `F2` means Fold 2 (trains on events F1 and F2, evaluates failure event F3). The event column identifies the documented failure. See the [fold specification](reports/failure_prediction/steps_04_06/v1/fold_specification.json) and [decision matrix](reports/failure_prediction/formal_comparison/v1/decision_matrix.csv).
>
> Clarified reading copy of the [sealed original](CODEX_NOTEBOOK_06_STEP_14_REPORT.md). All identifiers and measurements are unchanged.

**Evidence is insufficient to select a production system.** Every configuration missed F2. F3 detections came with 3.37–40.10 unmatched episodes per monitored day. No agreed maintenance response time, inspection budget or cost ratio permits an acceptance decision.

[Decision matrix](reports/failure_prediction/formal_comparison/v1/decision_matrix.csv) · [Shared support](reports/failure_prediction/formal_comparison/v1/common_matrix.csv) · [Plots and reading guide](reports/failure_prediction/formal_comparison/v1/review.md) · [Research decision](reports/failure_prediction/formal_comparison/v1/research_decision.json)

## Comparable populations

The Step 13 manifest was sealed and verified before comparison. Each of 96 original IDs appears once per support. Ranking, point, exposure and episode columns use the same support within each row. The monitored denominator is eligible seconds / 86,400. Point recall uses positive rows. Event recall uses covered onsets. Episode precision uses evaluable episodes. Lead uses the first qualifying activation only when detected. Score availability is a fraction of eligible rows. Timings and bytes come from Steps 7–9. Throughput describes original batches, without a new benchmark.

The [Step 6 comparison](reports/failure_prediction/formal_comparison/v1/benchmark_comparison.csv) retains constant-score AP equal to local prevalence and AUC 0.5. The original constant value is training prevalence. Always-negative gives zero recall, zero F1, specificity 1, balanced accuracy 0.5, accuracy 1−prevalence, no episodes or workload and undefined precision, episode precision and lead. Shared rows use the verified B evaluation population with the candidate’s original training prevalence. Of 24 native AP gains, 12 yielded no detection. Nineteen detections occurred below prevalence. Calling frequently can intersect a long warning window even with poor ranking.

![Family summary](reports/failure_prediction/formal_comparison/v1/plots/heatmap.png)

## Event transfer and paired contrasts

The [768 pairs](reports/failure_prediction/formal_comparison/v1/paired_comparisons.csv) comprise 384 per support. Hold the remaining coordinates fixed. Report Δ = right − left and Δ / left only for a positive defined reference with a defined comparison. Differences in lead require two detections. Fold and horizon changes alter targets or cohorts. Shared support aligns feature sets within, never across, horizons. The 48 fold pairs per support are dependent because F2 enters fold 2 training.

| Shared-support contrast | Mean AP lift change | Mean event recall change | Mean unmatched/day change | Mean longest span change (s) |
|---|---:|---:|---:|---:|
| RF − LR | +0.005676 | +0.2813 | +11.562 | +26.31 |
| XGB − LR | +0.000575 | +0.3125 | +12.348 | +14.28 |
| XGB − RF | −0.005101 | +0.0313 | +0.786 | −12.03 |
| Temporal − raw | +0.000431 | +0.1042 | +0.899 | +7.44 |
| Unweighted − balanced | +0.004789 | +0.1042 | −0.414 | +7.85 |
| F3 − F2 | +0.006568 | +0.6458 | +18.093 | +28.94 |

These are equal-weight descriptions of grid contrasts. They do not measure statistical significance or causal improvements. Native LR, RF and XGB detected F3 in 4, 13 and 14 of 16 runs respectively. Their F3 median unmatched workloads were 3.04, 26.89 and 29.30 per monitored day. Across the 24-hour F3 cases, ten detected despite all falling below baseline AP. On Fold 2, the 24-hour model `RF-U-F2-24h-A` first activated 1,306.75 minutes before failure event F3 began, sustained at most 49 seconds and generated 40.10 unmatched episodes/day. The lead and workload plot shows why long lead alone cannot establish usefulness.

The [eight historical anomaly rows](reports/failure_prediction/formal_comparison/v1/anomaly_context.csv) come from the archived primary_full development summary. Three detected the single covered event. Their anomaly targets, reference populations and operating assumptions differ. They supply context only. No anomaly model was rerun and no held-out scores were opened.

## Descriptive frontiers

The [predeclared objectives](reports/failure_prediction/formal_comparison/v1/objectives.json) maximize event recall, longest observed warning span and AP lift while minimizing unmatched episodes/day. Compare identical fold, horizon and population only. Native A and B remain separate. The intersection permits all 12 variants together. Coverage is fixed within each stratum. Historical size and throughput appear separately. A dominates B if no objective is worse and at least one is better. Retain ties. Incomplete rows have no membership claim.

Across strata there are 40 native and 35 shared primary memberships. Conditional lead analysis restricts to detections, maximizes lead and longest span, and minimizes workload. It yields 19 native and 17 shared memberships. All misses remain visible with undefined lead. For example, the two unweighted one-hour F3 forests are both on the shared conditional frontier. A has lower workload and longer sustained activity. B activates earlier. A frontier point can still have missed the sole event in a stratum. The plotted two-axis projection cannot show all dominance coordinates.

## Failure modes and acceptance

[Run-level evidence](reports/failure_prediction/formal_comparison/v1/failure_mode_analysis.csv) separates observed ties and rate differences from explanations. Twelve short-horizon F2 forests showed extreme score concentration. Strict equality suppressed tied scores. Fifteen native runs had window exceedances without a matched activation. The F3 one-hour forest AP concentrated in the final 60 positive rows. All 24-hour rankings fell below prevalence. Temporal warm-up reduced availability. Training-to-evaluation exceedance shifted. This documents different distributions at the frozen cutoff. Operating-regime change, recovery contamination and event-specific learning remain hypotheses. Added training history and a new event occur together.

[Acceptance assessment](reports/failure_prediction/formal_comparison/v1/acceptance_criteria_assessment.csv) distinguishes reproducible offline behavior from unverified field latency, missing-sensor handling, log coverage, staffing, delay and safety requirements. No candidate is independently validated.

Nine tests passed, 0 failed, 0 skipped. Reproduce tables from the sealed Step 13 files using scripts.formal_review.matrix, paired, benchmark and pareto. Run python -B -m unittest discover -s tests -p test_formal_review.py. No new thresholds, score generation or model selection entered this step.
