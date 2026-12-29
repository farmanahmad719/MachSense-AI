# Supervised evaluation draft

**PENDING_HUMAN_APPROVAL**

## Objective

Forecast a documented onset in (t,t+H] for H in 1, 6, 12, 24 hours. Only use existing nonmissing labels, outside inclusive active intervals, t+H < split end and t+H ≤ verified log end. Unknown coverage requires abstention. Historical endpoint is provisional.

## Design

From February 1, 2020 expand to May 1 then June 1 at midnight. Evaluate May and then June 1 through July 11 exclusive. Use the May cut to place a full calendar block between evaluation start and F2 while leaving F1 in training. The June cut reproduces the historical split. Report separately. Neither cut establishes independent performance.

## Purge

Fit on rows strictly earlier than cut minus H. Keep each onset, warning interval and active episode together. End evaluation labels strictly before the next cut. Drop a fold if either class or the evaluation event is absent. Reset temporal state at cuts and gaps, require fresh history and report warm-up losses. No extra fixed embargo proposed because training never follows evaluation. Extend exclusion for measured reporting delays or unresolved maintenance recovery before use.

## Inputs

Use only approved as-of sensors and trailing features. Fit imputation, scaling, redundancy filtering, selection, state references and any future estimator solely on the mature training portion of each fold. Freeze before evaluation. Exclude targets, identifiers, timestamps, future or post-event information, unresolved missingness and anomaly scores. Recheck both class counts and monitoring after feature masks.

## Operations

Reuse src/evaluate.py with horizon H. At a fixed approved cutoff require 30 s continuous exceedance. Reset on non-exceedance, missing score, segment change or gap over 20 s. Use activation time, never backdate. Match once to earliest covered onset in (activation, activation+H]. Exclude immature activations. Keep repeated episodes and count each event once. Compare common and native coverage.

## Metrics

Use the same scored, eligible rows for numerator and denominator. Report missing predictions and coverage separately, including comparisons on common support. Keep undefined ratios missing.

- **Ranking**. Sweep score cutoffs to trace precision against recall. Average precision is Σ(Pᵢ × ΔRᵢ) in increasing recall order, with equal scores grouped. Compare with that split's prevalence. ROC-AUC is Pr(score⁺ > score⁻) + ½ Pr(tie) over positive-negative pairs. Require both classes for comparative ranking. Many negatives can hide a costly absolute false alarm count.
- **Point decisions**. At a predeclared cutoff before persistence, TP and FP count predicted positives with true labels one and zero. FN and TN count predicted negatives with labels one and zero. Precision = TP/(TP+FP), recall = TP/(TP+FN), specificity = TN/(TN+FP), F1 = 2TP/(2TP+FP+FN), balanced accuracy = (recall+specificity)/2. F1 ignores true negatives. Accuracy alone conceals total failure to warn.
- **Probabilities**. For n valid forecasts pᵢ, Brier = Σ(pᵢ−yᵢ)²/n. Log loss = −Σ[yᵢ ln pᵢ + (1−yᵢ) ln(1−pᵢ)]/n with zero-weight terms zero and a confidently wrong endpoint infinite. Report only for genuine probabilities. Both measure predictive loss, neither alone establishes calibration. One validation onset cannot support independent risk bins or calibration fitting.
- **Operations**. Event recall = distinct detected events / events with positive warning coverage. Also report all documented events and zero-coverage misses separately. Episode precision = matched / (matched + unmatched evaluable episodes). Lead = onset minus first matched activation, undefined for misses. Exposure days = summed clipped monitored interval seconds / 86,400. Workload = unmatched evaluable episodes / exposure days. Repeated alerts can increase episode counts without improving event recall. Report raw counts, coverage and lead per event alongside rates.

## Restrictions

Step 1 permits no fitting, tuning, calibration, resampling, anomaly changes or later data access. Any follow-up requires a separate decision. Predeclare horizons, costs, action lead requirements and cutoff before evaluating. Do not optimize on F3 or choose a winner from these folds.

## Independence

Notebooks 01–02 explored the broader record. Step 15 exposed aspects of F4 for Global, IF-C and PCA-C only. The later split is locked and historically exposed. Require independently verified maintenance coverage and new prospectively isolated periods or assets with multiple separated episodes across operating regimes, frozen protocol and independent authorization before reliability claims.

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