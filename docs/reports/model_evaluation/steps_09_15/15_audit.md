# 15 · Final evaluation audit

All 15 steps are represented in the [working notebook](../../../../notebooks/07_model_evaluation.ipynb). The first ten Python cells and Goal compare exactly as JSON objects with the byte-preserving [snapshot](../../../../reports/model_evaluation/steps_09_15/v1/07_before.snapshot). All 17 code cells ran in a fresh Anaconda 3.13.5 kernel. The saved original outputs were retained. There are two Markdown cells, 19 unique IDs and 11 embedded images. Ten new high-resolution panels supplement the original 14. Schema, compilation and PNG checks passed.

## Scope and reconciliation

The [old inventory](../../../../reports/model_evaluation/steps_01_08/v1/artifact_verification.json) verifies 1,153 paths including 134 model or scaler files and lists 204 exclusions. The 237 evidence records cover 32 anomaly development rows, 192 forecast development rows, 12 published historical rows and one feasibility assessment. The scoped audit checked prior source digests, all original seals, detector identities, primary and diagnostic cutoff values and the forecast threshold registry. The [new inputs](../../../../reports/model_evaluation/steps_09_15/v1/aggregate_sources.json) add named, historically hashed development summaries and protocols. Model bytes were hashed without loading estimators.

The [derived totals](../../../../reports/model_evaluation/steps_09_15/v1/final_evaluation_summary.json) reproduce 3/8 primary anomaly hits, 0/48 F2 and 31/48 F3 native forecast hits, no two-event detection and 24/24 below-baseline 24 h rankings on each support. F2 and both are zero across both supports. Episodes partition exactly and the full workload, exposure, duration, paired transfer, budget and frontier outputs reproduce. The [audit record](../../../audits/model_evaluation/07_steps_09_15_v1.md) gives commands, exclusions and limitations.

## Interpretation

No new real scoring, fitting, threshold generation, tuning, calibration, restricted data access or benchmark modification occurred. The historical context remains confined to approved summaries. Earlier exploration and shared training history preclude a prospective reliability claim. All original roles and the supervised lock stand. No release, winner, commit, push or Notebook 08 work was authorized or performed.
