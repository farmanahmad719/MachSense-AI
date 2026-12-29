# Notebook 06 · Step 6 · Analytical naive baselines

**All 16 analytical references verified. Eight synthetic tests passed. Real prediction and operational experiments remain pending approval.**

[Comparison and detailed metrics](reports/failure_prediction/steps_04_06/v1/naive_baseline_comparison.csv) · [Proposed protocol](reports/failure_prediction/steps_04_06/v1/proposed_supervised_evaluation_protocol.md) · [Machine-readable protocol](reports/failure_prediction/steps_04_06/v1/proposed_supervised_evaluation_protocol.json)

## Interpretation

Pair training and evaluation by fold, horizon and set using only verified Step 5 aggregate rows. For training counts P and N the constant score is P/(P+N). This is an unweighted descriptive reference. It cannot distinguish individual cases. With both evaluation classes present, all positive-negative pairs tie, so ROC-AUC is 0.5 and average precision equals evaluation prevalence. No cutoff is applied to that score.

For always-negative decisions the false negatives equal evaluation positives and true negatives equal evaluation negatives. Accuracy equals one minus evaluation prevalence. Across configurations it ranges from 96.32% to 99.87% despite missing every covered event. Recall and count-based F1 are zero, specificity is one and balanced accuracy is 0.5. Precision is undefined because there are no positive predictions. NA denotes an undefined value.

All 16 evaluation populations have positive monitored exposure and one covered event. Silence implies zero episodes, matches, unmatched alerts and unmatched alerts per monitored day. Event recall is zero. Episode precision and lead time are undefined. An event without observable warning time must be reported separately from a covered miss. No historical evaluator was run on predictions. Coverage and days are carried forward from Step 5.

A future candidate should improve ranking over prevalence on like-for-like exposure and provide actionable warning lead at a tolerable workload. Check common support and native availability. One event per evaluation permits only a limited transfer check. No horizon or model was selected. The held-out partition remains locked.

## Reproduction

From the repository root use the recorded Anaconda environment. Run modules scripts.forecast_folds, scripts.forecast_features and scripts.forecast_baselines in order with python -B -m. These refresh only their corresponding Step 4–6 aggregate tables and specifications. Run each matching synthetic suite before continuing, for example python -B -m unittest discover -s tests -p test_forecast_folds.py -v. The notebook reviews the saved evidence without accessing datasets. Its cells were executed in sequence in a shared Python namespace with captured output. Earlier notebooks and checksums are preserved.


[Companion notebook](notebooks/06_failure_prediction_steps_04_06.ipynb) · [Synthetic test log](reports/failure_prediction/steps_04_06/v1/tests_6.txt) · [Integrity record](reports/failure_prediction/steps_04_06/v1/artifact_integrity_manifest.json)
