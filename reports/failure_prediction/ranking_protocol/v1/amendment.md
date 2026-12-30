# Notebook 06 protocol amendment v1 · 2026-12-30

The user authorizes exploratory LR, RF and XGBoost training and ranking through Step 9 on the two Step 4 chronological folds only. This extends the Step 6 proposal without changing historical approvals. Labels remain conditional on documented-event coverage. The held-out partition stays locked.

Run all 4 horizons × 2 folds × 2 ordered Step 5 feature sets × 2 weighting strategies per algorithm sequentially. Freeze settings.json before any fit. Require full eligible finite vectors, train-only scaling for LR and one weighting correction at most. Compare native and intersected evaluation timestamps against exact prevalence and chance AUC. Record failures. Verify serialized scores before advancing.

No optimization, threshold tuning, calibration, operational evaluation, model or horizon selection, deployment or further steps.
