# Step 1 · Scope and integrity

Separate deviation detection, horizon-specific ranking, historical context and evaluation feasibility before comparing numbers. A repeated observation can contribute to several tasks. Its presence in two reports never creates two independent failures.

## Evidence boundaries

The [registry](../../../../reports/model_evaluation/steps_01_08/v1/evidence_registry.csv) contains 32 detector records, 192 forecast records, 12 historical records and one feasibility assessment. The latter records the absence of an independent cohort. The [scope contract](../../../../reports/model_evaluation/steps_01_08/v1/evaluation_scope.json) preserves the folds, uncalibrated output contract, ordered feature sets and activation policy. Each evidence key combines task, configuration and scenario. Missing fold or horizon fields mean the field does not apply.

Eight anomaly configurations × four scenarios give 32. Three families × four horizons × two folds × two feature sets × two weighting choices give 96 forecast configurations. Each has native and within-fold, within-horizon common results. Three historical candidates × four scenarios give 12. Only the [published comparison](../../../../reports/heldout_evaluation/aligned_validation_test_comparison.csv) and published common population were used for F4 metrics. The historic approval identified Global, IF-C and PCA-C. It granted no authority for new evaluation.

## Verification

The [gate](../../../../scripts/evaluation_evidence.py) compares SHA-256 of bytes with the original expected value, including archived versions for reused paths. The [verification inventory](../../../../reports/model_evaluation/steps_01_08/v1/artifact_verification.json) contains 1,153 verified paths, including 134 model or scaler files, and five helper checks. The checks cover original notebook code, outputs, IDs, historical prefixes, source hashes, operational authorization, policies, model and threshold registries and contract files. No model was deserialized. The historical source records differ from the current cleaned notebook layouts.

The unrestricted historical verifier would also open restricted files. This review deliberately excluded 204 paths, including development arrays, a Parquet report and non-allowlisted historical files. Their contents were not verified. A missing or mismatched required source raises an error. The [environment](../../../../reports/model_evaluation/steps_01_08/v1/environment_information.json) identifies the Python and package versions. The Python open hook is a process-level safeguard, not an operating-system audit.

The [timeline](../../../../reports/model_evaluation/steps_01_08/v1/plots/02_timeline.png) explains why the development samples overlap. F2 appears in two roles. No independent transfer claim follows from the number of runs.

## Reproduction

From the repository root, use the recorded Anaconda Python and run `python -B -m scripts.verify_evaluation`. Review the saved results in [Notebook 07](../../../../notebooks/07_model_evaluation.ipynb). The [complete report](complete_report.md) describes how to reproduce the aggregate tables in a separate directory without replacing v1.
