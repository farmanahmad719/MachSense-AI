# Notebook 05 readability preflight

**Stopped before editing.** The Step 16 [final checksum inventory](../../reports/anomaly_detection_final/final_checksums.json) binds the complete notebook to SHA-256 `89d120813989870206ea0c61eca0269aa1111ab0ca21cef0471436d2a04b2bbe`. The current file matches. Editing Markdown would invalidate that record.

The [Step 15 checksum inventory](../../reports/heldout_evaluation/final_checksums.json) records the earlier file before the Step 16 append. Its different digest is historical. The [held-out audit](../../src/heldout_evaluation.py#L84) also checks the original cell prefix against Git, including Markdown. The [feasibility baseline](../../reports/failure_prediction/feasibility/v1/before.json) records the current whole-file digest and [checks it on rerun](../../scripts/failure_feasibility.py#L145).

## Preflight evidence

Branch `feature/state-aware-anomaly-detection` at `0895772e89ea97a37a7754e0430fbbc402a39fc2`. Notebook Git status was clean. The notebook diff is empty. Existing unrelated workspace changes remain untouched.

| Measure | Before | After stop |
|---|---:|---:|
| File bytes | 3,443,611 | 3,443,611 |
| Cells | 455 | 455 |
| Code cells | 338 | 338 |
| Markdown cells | 117 | 117 |
| Whitespace-delimited Markdown words | 12,452 | 12,452 |

Zero cells simplified and 0% reduction. No technical notes were extracted. Notebook JSON parsed. nbformat validation completed with a warning about 1 cells missing IDs. IDs were recorded from the untouched JSON and absent IDs remain absent. All 5 frozen helper source hashes matched at indices 135, 165, 178, 248, 280. A byte-identical backup and `preflight.json` are in the local temporary directory `C:\Users\FARMAN~1\AppData\Local\Temp\MachSense-05-preflight-uwclq_hg`. The record stores zero-based indices, IDs, execution counts, SHA-256 of joined UTF-8 code sources and SHA-256 of compact sorted-key UTF-8 output JSON. Temporary files may be cleared by the OS.

The original remains byte-identical, preserving all cells and outputs. No datasets, models or notebook code were run or loaded for evaluation. No regression tests or downstream artifact revalidation were performed after the stop condition. All historical manifests remain unchanged. A separately named reading edition could preserve the frozen original if authorized.
