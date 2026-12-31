# Step 6 · Point-level reconciliation

Verify raw decisions against [point counts](../../../../reports/failure_prediction/operational_evaluation/v1/point_metrics.csv) and [anomaly point evidence](../../../../reports/model_comparison/point_level_comparison.csv). Persistence is a later decision. Raw and active row counts stay separate in [derived metrics](../../../../reports/model_evaluation/steps_01_08/v1/point_level_metrics.csv).

## Denominators

TP + FN equals scored positives, TN + FP equals scored negatives and their sum is N scored. Accuracy is (TP + TN)/N. Precision is TP/(TP + FP), recall is TP/(TP + FN), specificity is TN/(TN + FP), F1 is 2TP/(2TP + FP + FN), and balanced accuracy averages recall and specificity. FPR and FNR divide FP by negatives and FN by positives. A zero denominator produces missing data.

ROC area gives the probability a positive outranks a negative plus half the probability of a tie. AP sums precision times each recall increment at distinct score cutoffs. Ties enter together. The historical areas are retained. No curves were reconstructed. Adjacent rows share events and preclude naive independent-row confidence intervals.

## Results

The [verification ledger](../../../../reports/model_evaluation/steps_01_08/v1/point_metric_verification.csv) has 1,536 matched measures and 256 derived-only values across 224 strata. Missing values must agree. Maximum observed absolute difference was 1.11 × 10⁻¹⁶. Absolute and relative tolerances of 10⁻¹⁰ allow CSV rounding while preserving count checks.

[Confusion panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/06_confusion.png) fix Fold 2, one hour, unweighted raw inputs and common support for every family. On **native** support RF-U-F2-1h-A has TP 85, FP 7,888, TN 261,457 and FN 278. Point recall is 23.42% with 1.07% precision. Of 7,973 raw exceedances, 832 rows were active after persistence. [Point panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/06_points.png) show why ordinary accuracy can obscure missed positives. Native accuracy reaches 99.81% while maximum balanced accuracy is 60.24%. Neither measures whether an operator received an actionable warning.

## Reproduction

From the repository root, use the recorded Anaconda Python and run `python -B -m scripts.verify_evaluation`. Review the saved results in [Notebook 07](../../../../notebooks/07_model_evaluation.ipynb). The [complete report](complete_report.md) describes how to reproduce the aggregate tables in a separate directory without replacing v1.
