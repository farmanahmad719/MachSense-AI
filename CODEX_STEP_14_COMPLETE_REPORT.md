# Step 14 — Validation model comparison

The [decision matrix](reports/model_comparison/candidate_decision_matrix.csv) compares eight frozen detectors. Only three matched the single reused validation event. Global remains the reference. IF-C and PCA-C are provisional challengers.

| Detector | Warning lead | Unmatched episodes on common exposure |
| --- | ---: | ---: |
| Global | 9 min 11 s | 41 |
| IF-C | 12 h 52 min 18 s | 108 |
| PCA-C | 8 h 52 min 13 s | 46 |

IF-C warned earliest and produced the most unmatched episodes. PCA-C had five more unmatched episodes than Global. State, IF-A, IF-B, PCA-A and PCA-B missed the event. One event cannot establish reliable detection rates. Unmatched episodes require review before classifying them as false alarms.

## Verification and reproducibility

The notebook adds 40 cells after the 327 cells from Step 13. The [run log](reports/model_comparison/phase_checkpoints.csv) records five completed phases and 146 passing tests. The [manifest](reports/model_comparison/artifact_integrity_manifest.json) covers 84 files. Git preserves their raw bytes.

After the recorded run, the historical cell check was pinned to commit deb9065 so it continues to work after committing the new cells. Reruns require that commit in local history. Run the unit suite with `python -m unittest discover -s tests`.

## Decision pending

No winner was selected. Keep the held-out partition locked until the [research protocol](reports/model_comparison/heldout_test_protocol.md) receives human approval. Review useful warning duration, maintenance record coverage and the cost of unmatched episodes before deployment decisions.
