# Notebook 09 integrity audit

**RESEARCH_INTEGRATION_VERIFIED** applies to the local frozen research integration and synthetic fixtures only.

[Baseline](../../../reports/integrated_inference/v1/preflight.json) · [Versioned manifest](../../../reports/integrated_inference/v1/manifest.json) · [Test counts](../../../reports/integrated_inference/v1/tests.json) · [Test log](../../../reports/integrated_inference/v1/tests.txt) · [Adapter checks](../../../reports/integrated_inference/v1/coverage.json)

## Preservation

- The preflight recorded Git HEAD 1a9f8e76535e58268681acdb7a51e265f4b30a46 and the working tree. A modified CODEX_STEP_14_COMPLETE_REPORT.md, three untracked root Markdown files and the empty Notebook 09 scaffold preceded the work. The preflight script was already present when its status snapshot ran. No existing root report was edited.
- Compared 45 historical file hashes including 25 manifest-named files, working notebooks 01–08, archived notebooks and configuration files. The verification utility recomputes them before checking the new evidence set. No archive, prior notebook, threshold, model, scaler or historical report was regenerated.
- Frozen supervised loading checks the pinned package manifest, registry, runtime, threshold files, scaler and estimator bytes. The Notebook 08 ledger anchors model references. Anomaly checks include the protocol, registered schemas, detector configurations and statistical parameters. The IF background registry and selected development fixture digest were checked. No required artifact was absent.
- The dataset directory was excluded. Inference used synthetic rows. Authorized existing development fixtures supplied attribution references and historical regression cases. Reading historical checksum reports did not rerun event evaluation. No fitting, threshold adjustment, calibration or model selection was performed.

## Outcomes and exceptions

| Suite | Passed | Failed | Errors | Skipped |
|---|---:|---:|---:|---:|
| Integrated inference | 11 | 0 | 0 | 0 |
| Anomaly inference | 81 | 0 | 0 | 0 |
| Failure inference | 26 | 0 | 0 | 0 |
| Explainability | 31 | 0 | 0 | 0 |
| Total | 149 | 0 | 0 | 0 |

The [initial run](../../../reports/integrated_inference/v1/initial_tests.txt) had 148 passes and one error. The broad report guard prevented test_saved_results from reading final_checksums.json. Inspection confirmed the historical check hashes existing report evidence and verifies the preserved notebook prefix. The test runner permits that report directory while maintaining the dataset prohibition. The subsequent complete runs passed, including the 110-entry historical check. The separate synthetic runner also blocks the historical evaluation directory.

The default Python lacked XGBoost. The matching local Anaconda environment required no installation. A separate Jupyter kernel attempt stalled. The final notebook builder used in-process IPython to execute each cell and capture actual outputs. The notebook contains exactly two Markdown cells and 15 code cells with unique IDs, sequential counts and 13 embedded plots.

The 104-model check used two explained rows per model. The longer stream and performance samples use smaller explicit subsets documented in the [engineering report](../../reports/integrated_inference/README.md). Synthetic parity establishes engineering behavior only. The manifest covers the new implementation, notebook, reports and evidence except the manifest itself. Personal notes remain ignored. A digest comparison detects changes relative to a trusted copy and supplies no independent attestation.
