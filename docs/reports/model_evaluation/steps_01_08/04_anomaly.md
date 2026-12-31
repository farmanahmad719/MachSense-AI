# Step 4 · Eight anomaly configurations

Compare anomaly rankings, persistence and monitored burden against the [historical validation comparison](../../../../reports/model_comparison/operational_comparison.csv). The [method registry](../../../../reports/model_evaluation/steps_01_08/v1/anomaly_methodology.json) retains the exact feature lists, roles, training references, calibration policies and thresholds.

## Scores

Global takes the largest absolute standardized deviation. State uses the same maximum with state-specific mean and scale conditioned on six switch bits. The [state configuration](../../../../reports/state_aware_baseline/state_aware_configuration.json) identifies five supported states, a 1,000-row minimum and scale tolerance 10⁻⁶. Rare, unseen or invalid states use the global reference. An invalid local scale uses the global channel. Invalid analog inputs interrupt scoring.

Isolation Forest uses negative sklearn score_samples. Shorter isolation paths contribute to larger anomalous scores. The historical orientation is unchanged. PCA standardizes with the saved scaler, reconstructs z and sums squared residuals to get SPE. The score is SPE divided by dimension. A, B and C use 6, 12 and 30 inputs with 4, 7 and 11 retained components. The temporal references contain 818,991 normal rows.

## Interpretation and checks

[Detector panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/04_detectors.png) distinguish primary_full, primary_common, budget_full and budget_common. Primary cutoffs use the finite normal validation 99th percentile. Budget cutoffs are the existing matched-alarm diagnostics. Global is the reference, IF-C and PCA-C are challengers. The remaining five are comparators.

[Matches and burden](../../../../reports/model_evaluation/steps_01_08/v1/plots/04_matches.png) show the same three F3 detections across all four scenarios. IF-C has 114 native primary episodes versus 92 under the budget diagnostic, with six matched episodes both times. Every native primary AP was below its local prevalence. The [32 records](../../../../reports/model_evaluation/steps_01_08/v1/anomaly_development_metrics.csv) reconcile counts, thresholds, exposure and coverage. Point coverage is 100% inside the common mask. That mask represents 99.306% of the original rows.

The [historical F4 table](../../../../reports/model_evaluation/steps_01_08/v1/anomaly_historical_holdout_context.csv) records a different three-candidate intersection. Only published aggregates were used. Prior exploration exposed later observations and the warning window was partially observed. No other detector was evaluated on F4.

## Reproduction

From the repository root, use the recorded Anaconda Python and run `python -B -m scripts.verify_evaluation`. Review the saved results in [Notebook 07](../../../../notebooks/07_model_evaluation.ipynb). The [complete report](complete_report.md) describes how to reproduce the aggregate tables in a separate directory without replacing v1.
