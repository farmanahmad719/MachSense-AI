# Proposed supervised evaluation protocol · Steps 1–6

**PENDING_HUMAN_APPROVAL**

## Heldout Locked

True

## Real Scoring

Pending separate approval

## Objective

Forecast a documented onset in (t,t+H] for H in 1, 6, 12, 24 hours. Only use existing nonmissing labels, outside inclusive active intervals, t+H < split end and t+H ≤ verified log end. Unknown coverage requires abstention. Historical endpoint is provisional.

## Horizons Hours

[1, 6, 12, 24]

## Scope

All four horizons for exploratory development only. Report each fold separately. No winner selection.

## Temporal

Both training windows begin February 1, 2020. Fold 1 evaluates F2 from May 1 to June 1 after training on F1. Fold 2 evaluates F3 from June 1 to July 11 after training on F1 and F2. All ends are exclusive. Historical G = September 1, 2020 at 03:59:50 is a sensor proxy only. Require continuous verified maintenance reporting for operational use. No verified release times. Retain inactive rows provisionally, audit first post-event sample and flag possible recovery effects. Exclude unknown outcomes. Abstain on unavailable features and break exposure and alert runs.

## Design

From February 1, 2020 expand to May 1 then June 1 at midnight. Evaluate May and then June 1 through July 11 exclusive. Use the May cut to place a full calendar block between evaluation start and F2 while leaving F1 in training. The June cut reproduces the historical split. Report separately. Neither cut establishes independent performance.

## Purge

Fit on rows strictly earlier than cut minus H. Keep each onset, warning interval and active episode together. End evaluation labels strictly before the next cut. Drop a fold if either class or the evaluation event is absent. Reset temporal state at cuts and gaps, require fresh history and report warm-up losses. No extra fixed embargo proposed because training never follows evaluation. Extend exclusion for measured reporting delays or unresolved maintenance recovery before use.

## Ordered Features

- **A** — TP2, H1, DV_pressure, Reservoirs, Oil_temperature, Motor_current
- **B** — TP2, H1, DV_pressure, Reservoirs, Oil_temperature, Motor_current, TP2_prior6, TP2_mean7, TP2_delta6, Motor_current_prior6, Motor_current_mean7, Motor_current_delta6

## Feature Contract

See feature_specification.json. Set B uses the sixth preceding sample, seven-sample trailing mean including current and current minus sixth preceding for TP2 and Motor_current.

## Readiness

Require observed binary inactive label, unique timestamp and matching segment, complete finite inputs. Record warm-up losses. Require both classes and each planned event with nonzero coverage on each side. Report abstention and common-support sensitivity.

## Preprocessing

- **Missing** — Require complete finite vector. No filling. Abstain and count losses.
- **Scaling** — If approved, estimate imputation and scaling on eligible training rows only.
- **Selection** — Fit variance, correlation filters, selection and any future state references on each eligible training side only. Freeze before evaluation. State features and anomaly scores excluded.
- **Weights** — After all masks recount training classes and events. Recalculate N/(2 Nc) or negative/positive per fold, horizon and set. Stop on lost class or event.
- **History** — Use full side before masks. Restart on side start, changed segment or gap over 20 s. Seven consecutive recorded rows for B. Missing values invalidate dependent statistics.
- **Inference** — Assume same-time sensors have arrived by decision time. Confirm latency before deployment.

## Weighting

Compare unit weights to N/(2 Nc) for logistic regression and random forest or negative/positive for XGBoost. Optional equal-event positive weight N/(2 E n_e) replaces class corrections. No stacking. Unweighted evaluation.

## Baselines

Always negative for point and episode references. Constant score is unweighted training prevalence after each feature mask. Analytical references only. No calibration claims.

## Metrics

Use the same scored, eligible rows for numerator and denominator. Report missing predictions and coverage separately, including comparisons on common support. Keep undefined ratios missing.

- **Ranking**. Sweep score cutoffs to trace precision against recall. Average precision is Σ(Pᵢ × ΔRᵢ) in increasing recall order, with equal scores grouped. Compare with that split's prevalence. ROC-AUC is Pr(score⁺ > score⁻) + ½ Pr(tie) over positive-negative pairs. Require both classes for comparative ranking. Many negatives can hide a costly absolute false alarm count.
- **Point decisions**. At a predeclared cutoff before persistence, TP and FP count predicted positives with true labels one and zero. FN and TN count predicted negatives with labels one and zero. Precision = TP/(TP+FP), recall = TP/(TP+FN), specificity = TN/(TN+FP), F1 = 2TP/(2TP+FP+FN), balanced accuracy = (recall+specificity)/2. F1 ignores true negatives. Accuracy alone conceals total failure to warn.
- **Probabilities**. For n valid forecasts pᵢ, Brier = Σ(pᵢ−yᵢ)²/n. Log loss = −Σ[yᵢ ln pᵢ + (1−yᵢ) ln(1−pᵢ)]/n with zero-weight terms zero and a confidently wrong endpoint infinite. Report only for genuine probabilities. Both measure predictive loss, neither alone establishes calibration. One validation onset cannot support independent risk bins or calibration fitting.
- **Operations**. Event recall = distinct detected events / events with positive warning coverage. Also report all documented events and zero-coverage misses separately. Episode precision = matched / (matched + unmatched evaluable episodes). Lead = onset minus first matched activation, undefined for misses. Exposure days = summed clipped monitored interval seconds / 86,400. Workload = unmatched evaluable episodes / exposure days. Repeated alerts can increase episode counts without improving event recall. Report raw counts, coverage and lead per event alongside rates.

## Operations

Reuse src/evaluate.py with horizon H. At a fixed approved cutoff require 30 s continuous exceedance. Reset on non-exceedance, missing score, segment change or gap over 20 s. Use activation time, never backdate. Match once to earliest covered onset in (activation, activation+H]. Exclude immature activations. Keep repeated episodes and count each event once. Compare common and native coverage.

## Thresholds

Predeclare cutoff, action lead, costs and alert budget before any scoring. No threshold fitting on F2 or F3. Any training-only tuning requires a separate approved design with event support.

## Restrictions

No learned fitting, optimization, calibration, sampling, real prediction or alert experiments authorized here. No test access. Earlier anomaly authorization does not transfer.

## Independence

Notebooks 01–02 explored the broader record. Step 15 exposed aspects of F4 for Global, IF-C and PCA-C only. The later split is locked and historically exposed. Require independently verified maintenance coverage and new prospectively isolated periods or assets with multiple separated episodes across operating regimes, frozen protocol and independent authorization before reliability claims.
