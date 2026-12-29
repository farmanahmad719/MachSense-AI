# Notebook 06 · Step 4 · Temporal validation

**Passed all 16 side and horizon checks and seven synthetic tests.** Both folds have two classes on each side. Each evaluation contains just one covered event, so fold results cannot establish reliability across independent failures.

## Expanding windows

Training begins February 1. Fold 1 ends training at May 1 and evaluates through May 31, 2020 (F1 → F2). Fold 2 ends training at June 1 and evaluates through July 10 (F1 and F2 → F3). Endpoints are exclusive. May reappears only as earlier history in the second fold. The two comparisons are dependent.

[Fold specification](reports/failure_prediction/steps_04_06/v1/fold_specification.json) · [Counts and timestamps](reports/failure_prediction/steps_04_06/v1/fold_summary.csv) · [Per-event coverage](reports/failure_prediction/steps_04_06/v1/fold_coverage.csv)

For each side, read only its authorized processed partition and retain binary inactive labels whose t + H precedes the side end and does not exceed the historical sensor endpoint. Verify increasing unique times, first and last eligible timestamps, event IDs, full event containment, class support and maturity. No shared positive event crossed a cut. For May training, an additional 29, 29, 478 and 3,890 known labels were purged at 1, 6, 12 and 24 hours. The June split already includes that censoring. Counts reconciled with the Step 1 proposals, Step 2 split populations and Step 3 fit counts.

Coverage uses the unchanged src/evaluate.py interval and warning functions. Break intervals at excluded rows, segment changes or gaps over 20 seconds. Sum interval intersections with each pre-onset window divided by H. Exposure sums eligible adjacent seconds divided by 86,400. The summary gives minimum event coverage. F2 has 85.62% coverage at 24 h and F3 has 99.99%. Unknown labels never count as negatives. The saved sensor endpoint does not verify maintenance-log continuity.

## Recovery and history

[Post-event timing](reports/failure_prediction/steps_04_06/v1/recovery.csv) shows that F1 and F2 resume in the same segment after just 6 and 4 seconds. F3 resumes 76,684 seconds later in another segment. Recording continuity does not establish a return to normal operation. No verified release times justify a specific embargo. Retain inactive observations provisionally and obtain maintenance release evidence before claiming recovery. A trailing window can include recent fault-period sensor values. No future maintenance annotation is used as an input or reset signal.

Restart history on each side and after discontinuities. Compute features before masking. Missing feature rows require abstention, interruption of alert persistence and separate accounting. No learned transformations were fitted.


[Companion notebook](notebooks/06_failure_prediction_steps_04_06.ipynb) · [Synthetic test log](reports/failure_prediction/steps_04_06/v1/tests_4.txt) · [Integrity record](reports/failure_prediction/steps_04_06/v1/artifact_integrity_manifest.json)
