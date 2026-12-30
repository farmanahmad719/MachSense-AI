# Notebook 06 · Step 13 · Operational early warning

> **Model ID guide.** The third field identifies the chronological fold. In model IDs, `F1` means Fold 1 (evaluates failure event F2) and `F2` means Fold 2 (trains on events F1 and F2, evaluates failure event F3). The event column identifies the documented failure. See the [fold specification](reports/failure_prediction/steps_04_06/v1/fold_specification.json) and [decision matrix](reports/failure_prediction/formal_comparison/v1/decision_matrix.csv).
>
> Clarified reading copy of the [sealed original](CODEX_NOTEBOOK_06_STEP_13_REPORT.md). All identifiers and measurements are unchanged.

**No tested configuration warned on both documented development events.** Of 48 native configurations for each event, zero detected F2 and 31 detected F3. These are repeated analyses of two events. They are not 96 independent opportunities.

[Evidence and 15 figures](reports/failure_prediction/operational_evaluation/v1/review.md) · [Point results](reports/failure_prediction/operational_evaluation/v1/point_metrics.csv) · [Operational results](reports/failure_prediction/operational_evaluation/v1/operational_metrics.csv) · [Shared-support changes](reports/failure_prediction/operational_evaluation/v1/common_support_metrics.csv)

## Approval and reconstruction

The [separate authorization](reports/failure_prediction/operational_evaluation/v1/approval.json) binds the Step 12 JSON digest 33fadb3639cd13b4d5c5a946c8277fda89855579f6399507845029854443b0d7. Historical approval files remain unchanged. The archive verifier, Step 12 manifest, 96 configurations, 96 estimators, 32 fitted scalers and 96 score arrays passed verification. The original canonical notebook is preserved byte-for-byte in archive/notebooks/failure_prediction/steps_01_12/v1.

Only processed train and validation parquet files were opened as datasets. The shared partition iterator reads both files, including during the reference pass. Only original training rows enter scoring and threshold statistics. Hash verification reads evaluation files as bytes. Operational use of saved evaluation values began after the registry lock.

Training begins February 1, 2020 and ends exclusively May 1 or June 1. Evaluation uses May or June 1 through July 11 exclusive. The six same-time features form A. B adds the Step 5 causal history columns computed before masking within each side. Require inactive, known binary targets with t+H < partition end and t+H ≤ G. G is September 1, 2020 03:59:50 from sensor availability, without verified maintenance-log completeness. These retrospective masks would not all be known online.

Counts, event contributors, schema and maturity reconcile to historical evidence. Evaluation array timestamps and labels matched exactly. Original segment IDs are absent from NPZs. Unique processed timestamps restore segments, and exposure and coverage agree with Step 5 within 1e−9 days and 1e−8 percentage points. This checks segment-dependent results without claiming an independent per-row segment copy. Original AP, prevalence and ROC area agree to 1e−12 on both supports. No evaluation predictions were regenerated.

## Frozen references

LR used frozen scaling and signed decisions, RF used positive-class scores after checking class order, and XGBoost used raw margins. No fit occurred. For sorted finite training negatives use r = 0.99(n−1), i = floor(r), j = ceil(r), T = sᵢ + (r−i)(sⱼ−sᵢ). Stored values were promoted to float64 for interpolation and strict comparison to retain the threshold precision. A finite zero is valid. No nonfinite training scores occurred. Missing inputs abstain. An empty reference blocks threshold decisions.

All 96 thresholds were available from 624,380–844,852 negatives each. Registry SHA-256 is 6b302c5822644529a8d52d366462342df0cd937c7e458a52c1546c3d71a0179b. Realized training exceedance ranged from 0.2181% to 1.0001%. Up to 99.7819% tied exactly. Evaluation-negative exceedance ranged from 0.0167% to 9.5883%. The training panels show why a nominal percentile cannot control transferred workload.

## Decisions and persistence

Count scores strictly above T as raw positives. Precision = TP/(TP+FP), recall = TP/(TP+FN), specificity = TN/(TN+FP), F1 = 2TP/(2TP+FP+FN), balanced accuracy = (recall+specificity)/2. Accuracy = (TP+TN)/N and normal exceedance = FP/(FP+TN). Undefined denominators stay NA. On Fold 2, the one-hour model `RF-U-F2-1h-A` recorded 85 true-positive observations in the prediction window for failure event F3 (85 TP), 7,888 FP, 261,457 TN and 278 FN. Accuracy 96.97% coexisted with precision 1.07% and recall 23.42%.

Activate at the first observation at least 30 seconds after continuous exceedance began. Reset at non-exceedance, unavailable or excluded rows, segment changes, gaps over 20 seconds and fold boundaries. Each episode ends at its final active observation. Adjacent valid (a,b] intervals contribute max(0,min(b,B−H,G−H)−a) seconds. Divide summed exposure by 86,400 for days. Only consecutive active endpoints contribute sustained duration, clipped to [f−H,f). A single activation can therefore have zero duration.

The existing evaluator assigns each mature activation once to the earliest covered onset satisfying t < f ≤ t+H. Multiple episodes may match one event. Recall counts distinct detected covered events / covered events. Episode precision divides matches by matched plus unmatched evaluable episodes. Unmatched workload divides unmatched episodes by monitored days. Unmatched does not prove a physical false alarm. Earliest matched activation determines lead. Misses have undefined lead. Zero-coverage events are separated from misses.

## Event findings

| Event | Hours | Detected / 12 | Matched episodes | Median unmatched/day | Lead range in minutes | Maximum uninterrupted seconds |
|---|---:|---:|---:|---:|---|---:|
| F2 | 1 | 0 | 0 | 0.00 | NA | 0 |
| F2 | 6 | 0 | 0 | 0.08 | NA | 0 |
| F2 | 12 | 0 | 0 | 0.08 | NA | 0 |
| F2 | 24 | 0 | 0 | 3.58 | NA | 0 |
| F3 | 1 | 7 | 17 | 12.28 | 2.08–33.30 | 129 |
| F3 | 6 | 8 | 35 | 23.99 | 84.35–240.95 | 99 |
| F3 | 12 | 6 | 10 | 28.95 | 1.58–220.13 | 40 |
| F3 | 24 | 10 | 141 | 36.23 | 975.17–1326.73 | 159 |

Across native runs there were 30,288 episodes, 203 matched, 30,085 unmatched and zero unevaluable. Counts reuse time across runs. All 96 windows were partially observed (85.4120–99.9954%). Exposure ranged from 23.5784 to 31.5089 days. Seven detections had zero measured active duration after activation. No carry-in occurred. F2 had only eight raw positive-window exceedances across all runs and none persisted. F3 had 4,114. Differences could reflect event signatures, recovery or operating regime. The two folds cannot distinguish those mechanisms.

![One-hour F3 timelines](reports/failure_prediction/operational_evaluation/v1/plots/F3_1h.png)

The F3 one-hour unweighted forests matched five episodes each. A first activated 9.18 minutes before onset and B 16.62 minutes before onset. Both accumulated 318 active seconds across episodes. Their longest uninterrupted spans were 129 and 89 seconds, with 8.82 and 15.29 unmatched episodes/day. B activated before the final ten minutes despite AP concentrating late. Balanced A had 31 raw window exceedances and no activation. Balanced B had one isolated activation. On F2 the corresponding zero thresholds excluded every tied positive.

The coverage plots show near-complete row availability can coexist with missing warning time. Aligning A and B within each fold and horizon removed up to 360 rows, 3,598 seconds of exposure and 177 seconds of warning coverage. Rebuilding persistence changed 38 workloads by −0.2532 to +0.0536 episodes/day, with no detection or defined lead change. Training histories remained configuration-specific.

## Verification and reproduction

67 tests passed, 0 failed, 0 skipped. See [test log](reports/failure_prediction/operational_evaluation/v1/automated_tests.txt). Use the recorded Anaconda environment with python -B -m scripts.operational_plots for figure reproduction in an isolated working copy with the local ignored traces. The canonical notebook reads saved evidence only in the appended cells. The original ordered generation modules are scripts.operational_freeze then scripts.operational_review. Do not regenerate locked artifacts in place. Any new experiment requires its own authorization and version. These results do not establish industrial warning reliability.
