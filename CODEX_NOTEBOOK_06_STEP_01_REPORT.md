# MachSense AI · Notebook 06 · Step 1

**Recommendation — permit exploratory pipeline work only after approval. Defer probability calibration, reliability claims and deployment at all four horizons.** Two training episodes and one validation episode can expose a broken forecasting workflow. With one covered validation event, event recall can only be zero or one. Even distinct documented episodes may share a cause or asset history. Their statistical independence is unverified.

**PENDING_HUMAN_APPROVAL**

## 1.1 · Scope and integrity

Branch feature/state-aware-anomaly-detection at 0895772e89ea97a37a7754e0430fbbc402a39fc2. Pre-existing changes include the Step 14 report and untracked historical audit documents. No Git changes were staged. Notebook 06 began as a zero-byte placeholder between completed 01–05 and later evaluation and explainability notebooks. See environment.json for inventory, working status during generation and dependency versions. The audit used Anaconda Python 3.13.5 and {'numpy': '2.1.3', 'pandas': '2.2.3', 'pyarrow': '19.0.0', 'matplotlib': '3.10.0', 'scikit-learn': '1.6.1', 'joblib': '1.4.2', 'pytest': '8.3.4', 'scipy': '1.15.3', 'tabulate': '0.9.0'}. The default Python 3.12.4 lacked pytest.

The audit used configs/preprocessing_config.json, saved split and event tables, registry reports and Notebook 03 source. Only processed train and validation columns were read for row analysis. Model-ready schema metadata shows just 24 h on 838,521 and 262,665 rows respectively. Processed data has all four horizons on 856,832 and 287,137 rows. Matching 24 h counts alone cannot prove row identity. Raw, combined, test and mixed feature datasets were excluded.

All 289 SHA-256 comparisons matched, including configurations and artifacts for Global, State, IF-A/B/C and PCA-A/B/C and entries in both Step 15 manifests and the Step 16 manifest. Counts include repeated paths across manifests. Historical reports were hashed as bytes. No later observations or label files were opened. The before and final inventories compare notebooks 01–05, configurations, source Python files, models and historical reports. This tests local consistency, without an external signature or independent chain of custody. No detector changes, supervised fitting, threshold search, calibration, resampling or dataset regeneration occurred.

## 1.2 · Forecast definition

Anomaly detection flags deviations from a reference distribution. Failure detection identifies a current fault. Failure prediction forecasts an onset. Remaining useful life estimates time until failure, often with censoring. A probability forecast estimates conditional risk given information available at t. A ranking score alone has no guaranteed probability meaning.

Notebook 03 assigns the next strictly future onset by descending overwrite, then tests 0 < time to onset ≤ H. Thus y = 1 for any f in (t,t+H], zero only for a fully observable window without a qualifying documented onset. The full-window mask overrides even known positives. Active [start,end] rows are unavailable because intervention would already be late. The nearest event wins overlapping windows. No historical labels changed.

Notebook 03 masks t+H ≥ B at partition boundary B, and t+H > max sensor timestamp at record end. The saved split report gives 2020-09-01 03:59:50 as that endpoint. The mathematical requirement t+H ≤ G refers to inclusive maintenance coverage. The implementation substitutes the sensor endpoint and has no independent log-gap mask. Reproduction assumes continuous documentation to that proxy. If G or local log coverage is unknown, real risk labels remain unverified. Recording gaps reduce observation time without proving missing maintenance records. Final censoring was checked in code and synthetic tests only.

## 1.3 · Documented history

Duration is end minus onset. Hours from split start measure calendar opportunity only. F4 timing comes exclusively from saved event metadata. Its observed coverage remains locked. For F1–F3, assign positive rows to the nearest future onset. Use src/evaluate.py on eligible timestamps. Intersect adjacent same-segment intervals ≤20 seconds with [onset−H,onset) and the maturity limit. Sum seconds / 3,600 for hours, divide by H for coverage, subtract from H and multiply by 60 for missing minutes. Monitored and observed hours coincide here because inputs are already masked. First and last refer to positive samples. Excluding isolated endpoints can lose seconds even in dense windows. These estimates precede any feature or scoring losses.

| event_id   | start               | end                 | partition   | duration        |   hours_from_partition_start | nominal_hours   |
|:-----------|:--------------------|:--------------------|:------------|:----------------|-----------------------------:|:----------------|
| F1         | 2020-04-18 00:00:00 | 2020-04-18 23:59:00 | train       | 0 days 23:59:00 |                       1848   | 1/6/12/24       |
| F2         | 2020-05-29 23:30:00 | 2020-05-30 06:00:00 | train       | 0 days 06:30:00 |                       2855.5 | 1/6/12/24       |
| F3         | 2020-06-05 10:00:00 | 2020-06-07 14:30:00 | validation  | 2 days 04:30:00 |                        106   | 1/6/12/24       |
| F4         | 2020-07-15 14:30:00 | 2020-07-15 19:00:00 | locked      | 0 days 04:30:00 |                        110.5 | 1/6/12/24       |

## 1.4 · Warning support

| split      | Event   | Failure_start       |   Expected_hours |   Monitored_hours |   Observed_hours |   Unobserved_minutes |   Coverage_pct | Coverage   |   positive | first               | last                |
|:-----------|:--------|:--------------------|-----------------:|------------------:|-----------------:|---------------------:|---------------:|:-----------|-----------:|:--------------------|:--------------------|
| train      | F1      | 2020-04-18 00:00:00 |                1 |         0.9969444 |        0.9969444 |           0.1833333  |       99.69444 | Partial    |        298 | 2020-04-17 23:00:06 | 2020-04-17 23:59:49 |
| train      | F2      | 2020-05-29 23:30:00 |                1 |         0.9994444 |        0.9994444 |           0.03333333 |       99.94444 | Partial    |        363 | 2020-05-29 22:30:09 | 2020-05-29 23:29:58 |
| train      | F1      | 2020-04-18 00:00:00 |                6 |         5.996944  |        5.996944  |           0.1833333  |       99.94907 | Partial    |       1790 | 2020-04-17 18:00:10 | 2020-04-17 23:59:49 |
| train      | F2      | 2020-05-29 23:30:00 |                6 |         5.999444  |        5.999444  |           0.03333333 |       99.99074 | Partial    |       2179 | 2020-05-29 17:30:08 | 2020-05-29 23:29:58 |
| train      | F1      | 2020-04-18 00:00:00 |               12 |        11.99694   |       11.99694   |           0.1833333  |       99.97454 | Partial    |       3581 | 2020-04-17 12:00:03 | 2020-04-17 23:59:49 |
| train      | F2      | 2020-05-29 23:30:00 |               12 |        11.99944   |       11.99944   |           0.03333333 |       99.99537 | Partial    |       4358 | 2020-05-29 11:30:08 | 2020-05-29 23:29:58 |
| train      | F1      | 2020-04-18 00:00:00 |               24 |        19.94306   |       19.94306   |         243.4167     |       83.09606 | Partial    |       6301 | 2020-04-17 00:00:05 | 2020-04-17 23:59:49 |
| train      | F2      | 2020-05-29 23:30:00 |               24 |        20.54806   |       20.54806   |         207.1167     |       85.6169  | Partial    |       7466 | 2020-05-28 23:30:06 | 2020-05-29 23:29:58 |
| validation | F3      | 2020-06-05 10:00:00 |                1 |         0.9983333 |        0.9983333 |           0.1        |       99.83333 | Partial    |        363 | 2020-06-05 09:00:06 | 2020-06-05 09:59:54 |
| validation | F3      | 2020-06-05 10:00:00 |                6 |         5.998333  |        5.998333  |           0.1        |       99.97222 | Partial    |       2179 | 2020-06-05 04:00:06 | 2020-06-05 09:59:54 |
| validation | F3      | 2020-06-05 10:00:00 |               12 |        11.99833   |       11.99833   |           0.1        |       99.98611 | Partial    |       4358 | 2020-06-04 22:00:06 | 2020-06-05 09:59:54 |
| validation | F3      | 2020-06-05 10:00:00 |               24 |        23.99833   |       23.99833   |           0.1        |       99.99306 | Partial    |       8716 | 2020-06-04 10:00:07 | 2020-06-05 09:59:54 |

## 1.5 · Target verification

Compare active masks with the event intervals, saved nullable targets with an independent interval calculation including missingness, and positive event IDs with nearest onset. Unavailable counts equal active plus nonactive boundary exclusions. Compare each longer target with the preceding shorter target on their known intersection. The first horizon has no predecessor. Zero inversions imply the full chain on common support. No discrepancy was found conditional on the endpoint assumption.

| split      |   hours |   active |   boundary_nonactive |   active_errors |   label_errors |   id_errors |   joint_previous |   inversions |   adjacent_positive_pairs |
|:-----------|--------:|---------:|---------------------:|----------------:|---------------:|------------:|-----------------:|-------------:|--------------------------:|
| train      |       1 |    11017 |                  302 |               0 |              0 |           0 |                0 |            0 |                       659 |
| train      |       6 |    11017 |                 2117 |               0 |              0 |           0 |           843698 |            0 |                      3967 |
| train      |      12 |    11017 |                 4297 |               0 |              0 |           0 |           841518 |            0 |                      7937 |
| train      |      24 |    11017 |                 7294 |               0 |              0 |           0 |           838521 |            0 |                     13760 |
| validation |       1 |    17315 |                  114 |               0 |              0 |           0 |                0 |            0 |                       362 |
| validation |       6 |    17315 |                  856 |               0 |              0 |           0 |           268966 |            0 |                      2178 |
| validation |      12 |    17315 |                 3035 |               0 |              0 |           0 |           266787 |            0 |                      4357 |
| validation |      24 |    17315 |                 7157 |               0 |              0 |           0 |           262665 |            0 |                      8715 |

## 1.6 · Imbalance

Each row uses one partition and one horizon. Eligible = nonmissing saved targets, positive = ones, negative = zeros, unavailable = partition total minus eligible. Prevalence = positive / eligible. Imbalance = negative / positive. Always-negative accuracy = negative / eligible. Ratios are fractions except explicitly marked percentages. Weighting, removing negatives or replicating positives changes row influence without increasing independent event support.

At 1 h, 661 training positives offer the shortest response window and the most severe imbalance. At 6 h, 3,969 positives offer longer lead with nearly complete coverage. At 12 h, 7,939 positives retain similar coverage. At 24 h, 13,767 positives include much more distant history but both training windows lose substantial time. Longer lead may help scheduling, yet the required intervention time is unknown. Keep all four as exploratory hypotheses and flag 24 h for coverage sensitivity. No empirical winner.

| split      |   hours |   eligible |   positive |   negative |   unavailable |   prevalence |   imbalance |   always_negative |   events |   min_coverage_pct |
|:-----------|--------:|-----------:|-----------:|-----------:|--------------:|-------------:|------------:|------------------:|---------:|-------------------:|
| train      |       1 |     845513 |        661 |     844852 |         11319 | 0.0007817739 |  1278.142   |         0.9992182 |        2 |           99.69444 |
| train      |       6 |     843698 |       3969 |     839729 |         13134 | 0.00470429   |   211.5719  |         0.9952957 |        2 |           99.94907 |
| train      |      12 |     841518 |       7939 |     833579 |         15314 | 0.009434142  |   104.998   |         0.9905659 |        2 |           99.97454 |
| train      |      24 |     838521 |      13767 |     824754 |         18311 | 0.01641819   |    59.90804 |         0.9835818 |        2 |           83.09606 |
| validation |       1 |     269708 |        363 |     269345 |         17429 | 0.0013459    |   741.9972  |         0.9986541 |        1 |           99.83333 |
| validation |       6 |     268966 |       2179 |     266787 |         18171 | 0.008101396  |   122.4355  |         0.9918986 |        1 |           99.97222 |
| validation |      12 |     266787 |       4358 |     262429 |         20350 | 0.01633513   |    60.21776 |         0.9836649 |        1 |           99.98611 |
| validation |      24 |     262665 |       8716 |     253949 |         24472 | 0.03318295   |    29.13596 |         0.966817  |        1 |           99.99306 |

## 1.7 · Temporal dependence

Compare valid adjacent rows in the same segment at most 20 seconds apart. Pearson correlation of TP2 with the previous reading exceeds 0.94 in both partitions. COMP changes count adjacent unequal switch values, a proxy for operating transitions. Breaks count all excluded adjacent pairs. Adjacent positive pairs share near-identical context, for example 659 pairs among 661 one-hour training positives. Rolling windows reuse measurements, and transitions or outages can mimic precursors. Random splits and shuffled folds would distribute the same episode across both sides. Avoid row-independent confidence intervals.

| split      |   adjacent_pairs |   breaks |   TP2_lag1 |   COMP_changes |
|:-----------|-----------------:|---------:|-----------:|---------------:|
| train      |           856637 |      194 |  0.9426096 |          19484 |
| validation |           287074 |       62 |  0.9543927 |           5974 |

## 1.8 · Proposed forward checks

Training starts February 1. Fit timestamps must precede exclusive_maturity_cut. Evaluation runs from evaluation_start inclusive to evaluation_end exclusive with the same maturity rule. Counts come from the corresponding existing split targets after masking. Purged_nonmissing counts additional discarded known labels. The June cut already has historical masking. The May cut removes 29 rows at both 1 and 6 hours because the intervening period contributes no extra known samples. Both classes survive. The initial draft accidentally reused validation counts for the June training side. The corrected generator asserts the June fit and evaluation counts against their respective partition totals. These are label-level feasibility checks only.

|   hours | train_start   | exclusive_maturity_cut   | evaluation_start   | evaluation_end   | fit_events   | eval_event   |   purged_nonmissing |   fit_pos |   fit_neg |   eval_pos |   eval_neg | separate   |
|--------:|:--------------|:-------------------------|:-------------------|:-----------------|:-------------|:-------------|--------------------:|----------:|----------:|-----------:|-----------:|:-----------|
|       1 | 2020-02-01    | 2020-04-30 23:00:00      | 2020-05-01         | 2020-06-01       | F1           | F2           |                  29 |       298 |    635048 |        363 |     209775 | True       |
|       6 | 2020-02-01    | 2020-04-30 18:00:00      | 2020-05-01         | 2020-06-01       | F1           | F2           |                  29 |      1790 |    633556 |       2179 |     206144 | True       |
|      12 | 2020-02-01    | 2020-04-30 12:00:00      | 2020-05-01         | 2020-06-01       | F1           | F2           |                 478 |      3581 |    631316 |       4358 |     201785 | True       |
|      24 | 2020-02-01    | 2020-04-30 00:00:00      | 2020-05-01         | 2020-06-01       | F1           | F2           |                3890 |      6301 |    625184 |       7466 |     195680 | True       |
|       1 | 2020-02-01    | 2020-05-31 23:00:00      | 2020-06-01         | 2020-07-11       | F1/F2        | F3           |                   0 |       661 |    844852 |        363 |     269345 | True       |
|       6 | 2020-02-01    | 2020-05-31 18:00:00      | 2020-06-01         | 2020-07-11       | F1/F2        | F3           |                   0 |      3969 |    839729 |       2179 |     266787 | True       |
|      12 | 2020-02-01    | 2020-05-31 12:00:00      | 2020-06-01         | 2020-07-11       | F1/F2        | F3           |                   0 |      7939 |    833579 |       4358 |     262429 | True       |
|      24 | 2020-02-01    | 2020-05-31 00:00:00      | 2020-06-01         | 2020-07-11       | F1/F2        | F3           |                   0 |     13767 |    824754 |       8716 |     253949 | True       |

## 1.9 · Feature eligibility

The availability and family files cover 814 names despite the reduction report's 856. The missing family is lag features. The selected registry contributes 33 lag names and the redundancy report another nine, consistent with 42 lag checks in final_temporal_causality_summary.csv. Keep this provenance discrepancy open. The reduction summary removes 11 low-availability and 318 redundant columns to reach 527. A historical selection flag never grants fold approval.

The audit combines those 856 names with registry metadata and explicit policy examples. Notebook 04's temporal reports support original measurements available at decision time, positive past lags, trailing rolling and robust statistics, backward changes, recursive past-only EWM, digital transitions and contemporaneous interactions as candidates. Require segment resets, warm-up, valid denominators and actual arrival by t. Reject centered windows and backfill. State deviations, support and reference frequencies require fold-specific training estimates. Investigate state duration and count resets. Missingness and gap flags may encode outages or maintenance practices. Require as-of availability and stability checks. No mixed-partition feature files were loaded or independently replayed.

Prohibit failure_label, all four failure_within_* columns, failure_event_id, next_failure_event_id, time_to_failure and its hours variant, future sensors, future statistics and post-failure information. Keep timestamp, segment_id and dataset_split as metadata. Defer anomaly scores pending chronological out-of-fold generation. A selected registry based on the full training period can leak May structure into the earlier fold.

| decision            |   count |
|:--------------------|--------:|
| Causal candidate    |     831 |
| Reference dependent |      23 |
| Leakage risk        |      13 |
| Prohibited          |      12 |
| Metadata only       |       3 |
| Investigate         |       3 |

## 1.10 · Evaluation

Use the same scored, eligible rows for numerator and denominator. Report missing predictions and coverage separately, including comparisons on common support. Keep undefined ratios missing.

- **Ranking**. Sweep score cutoffs to trace precision against recall. Average precision is Σ(Pᵢ × ΔRᵢ) in increasing recall order, with equal scores grouped. Compare with that split's prevalence. ROC-AUC is Pr(score⁺ > score⁻) + ½ Pr(tie) over positive-negative pairs. Require both classes for comparative ranking. Many negatives can hide a costly absolute false alarm count.
- **Point decisions**. At a predeclared cutoff before persistence, TP and FP count predicted positives with true labels one and zero. FN and TN count predicted negatives with labels one and zero. Precision = TP/(TP+FP), recall = TP/(TP+FN), specificity = TN/(TN+FP), F1 = 2TP/(2TP+FP+FN), balanced accuracy = (recall+specificity)/2. F1 ignores true negatives. Accuracy alone conceals total failure to warn.
- **Probabilities**. For n valid forecasts pᵢ, Brier = Σ(pᵢ−yᵢ)²/n. Log loss = −Σ[yᵢ ln pᵢ + (1−yᵢ) ln(1−pᵢ)]/n with zero-weight terms zero and a confidently wrong endpoint infinite. Report only for genuine probabilities. Both measure predictive loss, neither alone establishes calibration. One validation onset cannot support independent risk bins or calibration fitting.
- **Operations**. Event recall = distinct detected events / events with positive warning coverage. Also report all documented events and zero-coverage misses separately. Episode precision = matched / (matched + unmatched evaluable episodes). Lead = onset minus first matched activation, undefined for misses. Exposure days = summed clipped monitored interval seconds / 86,400. Workload = unmatched evaluable episodes / exposure days. Repeated alerts can increase episode counts without improving event recall. Report raw counts, coverage and lead per event alongside rates.

## 1.11 · Figures

### Three documented onsets in development

![Three documented onsets in development](reports/failure_prediction/feasibility/v1/figures/01.png)

Bars follow configured split dates. Diamonds locate saved onsets. F2 and F3 straddle June 1, so calendar separation alone gives little evidence of transfer. Bars include outages. F4 stays off the chart.

### Positive prevalence rises with horizon

![Positive prevalence rises with horizon](reports/failure_prediction/feasibility/v1/figures/02.png)

Positive divided by known targets. Validation exceeds training throughout, making split-specific ranking baselines essential. These are time-sample proportions, sensitive to recording density.

### Longer windows add rows around the same failures

![Longer windows add rows around the same failures](reports/failure_prediction/feasibility/v1/figures/03.png)

Counts sum saved ones. Training grows from 661 to 13,767, increasing row support while event diversity stays fixed. Consecutive rows share a label source.

### One event supplies every validation positive

![One event supplies every validation positive](reports/failure_prediction/feasibility/v1/figures/04.png)

Group positive rows by nearest qualifying onset. F2 contributes more than F1 at every horizon, so row weighting favors F2. Different sample cadence and gaps prevent interpreting this as severity.

### The one-hour target has the steepest imbalance

![The one-hour target has the steepest imbalance](reports/failure_prediction/feasibility/v1/figures/05.png)

Known zeros divided by ones. Training has about 1,278 negatives per positive at one hour, explaining why accuracy rewards silence. Ratios cannot establish alert workload.

### Day-ahead windows lose hours of training history

![Day-ahead windows lose hours of training history](reports/failure_prediction/feasibility/v1/figures/06.png)

Sum eligible interval intersections and divide by nominal duration. F1 and F2 lose roughly four and three-and-a-half hours at 24 h. This limits observable lead time. Rounding can hide seconds and feature availability may reduce coverage further.

### Expanding training history (blue) and evaluation (orange)

![Expanding training history (blue) and evaluation (orange)](reports/failure_prediction/feasibility/v1/figures/07.png)

Intervals come from proposed calendar cuts. Both evaluation blocks contain a different event, enabling a forward check. Training periods overlap and the horizon purge is smaller than this scale.

### Synthetic boundary example  |  exclude the last H hours

![Synthetic boundary example  |  exclude the last H hours](reports/failure_prediction/feasibility/v1/figures/08.png)

Subtract H from a hypothetical cut at zero. Orange starts at equality, preventing a training outcome from reaching evaluation. Longer horizons cost more time. Actual row losses depend on gaps and prior masks.

### Feature decisions before fold-specific checks

![Feature decisions before fold-specific checks](reports/failure_prediction/feasibility/v1/figures/09.png)

Count each unique audit name once, including policy examples. Causal candidates dominate, but their selection and reference history still need review. Counts do not measure independent information.

### Feasibility by horizon  |  approval pending

![Feasibility by horizon  |  approval pending](reports/failure_prediction/feasibility/v1/figures/10.png)

Count contributing training and validation events and take minimum training coverage. Every row has two and one events, respectively. That supports a pipeline experiment only. Judgments reflect evidence limits and do not predict performance.

## 1.12 · Guarded regression

202 passed, 0 failed, 98 skipped. The isolated suite passed 26 checks. Existing suites passed 176. Three suites require fitting anomaly detectors during setup and were skipped. Python file access beneath repository data was blocked during tests and pandas and Arrow parquet readers were disabled. Existing synthetic mock tests do not grant real data access. See tests.xml for cases. This guard covers the exercised Python paths and is not an OS sandbox.

| suite                                       |   passed |   failed |   skipped |
|:--------------------------------------------|---------:|---------:|----------:|
| scripts.check_feasibility                   |       26 |        0 |         0 |
| tests.test_anomaly_inference.Alerts         |       21 |        0 |         0 |
| tests.test_anomaly_inference.Inference      |       39 |        0 |         0 |
| tests.test_anomaly_inference.Registry       |       21 |        0 |         0 |
| tests.test_evaluation.EvaluationTests       |       12 |        0 |         0 |
| tests.test_heldout_evaluation.FrozenTests   |       47 |        0 |         0 |
| tests.test_isolation_forest.ForestTests     |        0 |        0 |        27 |
| tests.test_model_comparison.ComparisonTests |       36 |        0 |         0 |
| tests.test_pca_detector.PCATests            |        0 |        0 |        45 |
| tests.test_state_aware.StateTests           |        0 |        0 |        26 |

## 1.13 · Decision

**Recommendation — permit exploratory pipeline work only after approval. Defer probability calibration, reliability claims and deployment at all four horizons.** Two training episodes and one validation episode can expose a broken forecasting workflow. With one covered validation event, event recall can only be zero or one. Even distinct documented episodes may share a cause or asset history. Their statistical independence is unverified.

|   hours |   eligible_train |   eligible_validation |   events_train |   events_validation |   min_coverage_pct_train |   min_coverage_pct_validation |
|--------:|-----------------:|----------------------:|---------------:|--------------------:|-------------------------:|------------------------------:|
|       1 |           845513 |                269708 |              2 |                   1 |                 99.69444 |                      99.83333 |
|       6 |           843698 |                268966 |              2 |                   1 |                 99.94907 |                      99.97222 |
|      12 |           841518 |                266787 |              2 |                   1 |                 99.97454 |                      99.98611 |
|      24 |           838521 |                262665 |              2 |                   1 |                 83.09606 |                      99.99306 |

[Full decision matrix](reports/failure_prediction/feasibility/v1/feasibility_decision_matrix.csv)

## 1.14 · Draft protocol

PENDING_HUMAN_APPROVAL

Forecast a documented onset in (t,t+H] for H in 1, 6, 12, 24 hours. Only use existing nonmissing labels, outside inclusive active intervals, t+H < split end and t+H ≤ verified log end. Unknown coverage requires abstention. Historical endpoint is provisional.

From February 1, 2020 expand to May 1 then June 1 at midnight. Evaluate May and then June 1 through July 11 exclusive. Use the May cut to place a full calendar block between evaluation start and F2 while leaving F1 in training. The June cut reproduces the historical split. Report separately. Neither cut establishes independent performance.

Fit on rows strictly earlier than cut minus H. Keep each onset, warning interval and active episode together. End evaluation labels strictly before the next cut. Drop a fold if either class or the evaluation event is absent. Reset temporal state at cuts and gaps, require fresh history and report warm-up losses. No extra fixed embargo proposed because training never follows evaluation. Extend exclusion for measured reporting delays or unresolved maintenance recovery before use.

Use only approved as-of sensors and trailing features. Fit imputation, scaling, redundancy filtering, selection, state references and any future estimator solely on the mature training portion of each fold. Freeze before evaluation. Exclude targets, identifiers, timestamps, future or post-event information, unresolved missingness and anomaly scores. Recheck both class counts and monitoring after feature masks.

Reuse src/evaluate.py with horizon H. At a fixed approved cutoff require 30 s continuous exceedance. Reset on non-exceedance, missing score, segment change or gap over 20 s. Use activation time, never backdate. Match once to earliest covered onset in (activation, activation+H]. Exclude immature activations. Keep repeated episodes and count each event once. Compare common and native coverage.

Step 1 permits no fitting, tuning, calibration, resampling, anomaly changes or later data access. Any follow-up requires a separate decision. Predeclare horizons, costs, action lead requirements and cutoff before evaluating. Do not optimize on F3 or choose a winner from these folds.

Notebooks 01–02 explored the broader record. Step 15 exposed aspects of F4 for Global, IF-C and PCA-C only. The later split is locked and historically exposed. Require independently verified maintenance coverage and new prospectively isolated periods or assets with multiple separated episodes across operating regimes, frozen protocol and independent authorization before reliability claims.

## 1.15 · Reproduction

[Versioned evidence](reports/failure_prediction/feasibility/v1/) · [Protocol](reports/failure_prediction/feasibility/v1/proposed_evaluation_protocol.md) · [Integrity](reports/failure_prediction/feasibility/v1/artifact_integrity_manifest.json) · [Interview preparation](CODEX_NOTEBOOK_06_STEP_01_INTERVIEW_PREP.md)

From the repository root in the recorded Anaconda environment run these commands in sequence. They refresh v1 outputs and the generated Notebook 06. Preserve later edits separately before rerunning. The notebook itself reads only v1 summaries. Stop for mentor review.

```powershell
& ~/anaconda3/python.exe -B -m scripts.failure_feasibility
& ~/anaconda3/python.exe -B -m scripts.check_feasibility
& ~/anaconda3/python.exe -B -m scripts.publish_feasibility
```