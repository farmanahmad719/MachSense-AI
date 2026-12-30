# Repository organization review

**Branch** `feature/state-aware-anomaly-detection` · **Base** `ba0b62efb995ab9b9dc2a55e950234bd99f1d53a`

## Scope and inventory

| Measure | Before | After |
|---|---:|---:|
| Root files including dotfiles and local reports | 51 | 42 |
| Root CODEX Markdown reports | 41 | 32 |
| Root interview documents | 7 | 6 |
| Canonical notebook paths | 8 | 8 |

The original inventory contained 1224 tracked paths, nine untracked reports and 405 ignored paths. Ignored paths comprised 63 data entries, 328 model entries and 14 Python cache entries. Dataset inspection stopped at Git path listings. The original README and requirements file were empty. The README now documents static setup, implementation limits and results. The dependency file remains unchanged.

Before, the top-level directories were api, archive, audit, configs, dashboard, data, database, docs, examples, logs, models, notebooks, reports, scripts, src, streaming and tests. Four sealed anomaly guides were directly under docs. All directories and guides remain. The new structure adds the following destinations.

```text
docs/
  architecture/                 Inference components
  methodology/                  Evaluation units and fold interpretation
  reports/anomaly_detection/    Detector reports and index
  reports/failure_prediction/   Operational review and index
  audits/                       Preflight, cleanup, inventory and this review
  research/                     Prospective study requirements
study_material/                 Ignored local study notes
```

The migration first checked manifests, archived references, source and documentation links. Files with fixed hashes or incoming immutable relative links stayed in place. Filesystem moves kept the index untouched. Git will show tracked moves as deletions and untracked destinations until a later approved staging operation.

## All moves

| Original root file | Destination | Original status |
|---|---|---|
| `CODEX_NOTEBOOK_05_READABILITY_REPORT.md` | [docs/audits/anomaly_notebook_preflight.md](../../docs/audits/anomaly_notebook_preflight.md) | Untracked |
| `CODEX_NOTEBOOK_06_STEPS_07_09_INTERVIEW_PREP.md` | `study_material/CODEX_NOTEBOOK_06_STEPS_07_09_INTERVIEW_PREP.md` | Tracked |
| `CODEX_NOTEBOOK_06_STEPS_13_15_COMPLETE_REPORT_CLARIFIED.md` | [docs/reports/failure_prediction/operational_and_independent_review.md](../../docs/reports/failure_prediction/operational_and_independent_review.md) | Tracked |
| `CODEX_NOTEBOOK_CLEANUP_FINAL_REPORT.md` | [docs/audits/notebook_cleanup.md](../../docs/audits/notebook_cleanup.md) | Tracked |
| `CODEX_STEP_10_14_REPORT.md` | [docs/reports/anomaly_detection/statistical_baseline.md](../../docs/reports/anomaly_detection/statistical_baseline.md) | Untracked |
| `CODEX_STEP_10_15_REPORT.md` | [docs/reports/anomaly_detection/evaluation_policy.md](../../docs/reports/anomaly_detection/evaluation_policy.md) | Untracked |
| `CODEX_STEP_11_COMPLETE_REPORT.md` | [docs/reports/anomaly_detection/state_aware_detection.md](../../docs/reports/anomaly_detection/state_aware_detection.md) | Untracked |
| `CODEX_STEP_12_COMPLETE_REPORT.md` | [docs/reports/anomaly_detection/isolation_forest.md](../../docs/reports/anomaly_detection/isolation_forest.md) | Untracked |
| `CODEX_STEP_13_COMPLETE_REPORT.md` | [docs/reports/anomaly_detection/pca_reconstruction.md](../../docs/reports/anomaly_detection/pca_reconstruction.md) | Untracked |

The local study copy was verified before removing its tracked working-tree counterpart. Its SHA-256 is `1caecce546d010c3285cbbc51d1116ec5c3790c00f83476112df27678d11eb53`. The ignore rule covers the local folder. Previous commits still contain the study file. Six other study documents have historical hash requirements listed below. Mixed technical reports and archived notebook narratives retain their original evidence.

## Retained evidence

Twenty-seven root reports matched recorded digests. Five further paths are required by immutable links. Moving the sealed reports would invalidate direct path checks or their own relative links. A Python resolver alone cannot repair GitHub links inside immutable Markdown. The two untracked Step 14 supplements and modified comparison report remain exactly as found. The local audit linked by the preflight also remains untracked. These local versions are not guaranteed on a clean checkout.

| Retained root path | Checksum record or fixed dependency |
|---|---|
| `CODEX_AUDIT.md` | Fixed relative link in the Step 14 preflight and study supplement |
| `CODEX_NOTEBOOK_06_COMPLETE_REPORT.md` | `reports/failure_prediction/frozen_inference/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_CONSOLIDATION_REPORT.md` | Archived notebooks and the immutable Notebook 06 reading copy link here |
| `CODEX_NOTEBOOK_06_FINAL_INTERVIEW_PREP.md` | `reports/failure_prediction/frozen_inference/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_STEPS_13_15_COMPLETE_REPORT.md` | `mentor_review_v1.json` |
| `CODEX_NOTEBOOK_06_STEPS_13_15_INTERVIEW_PREP.md` | `mentor_review_v1.json` |
| `CODEX_NOTEBOOK_06_STEP_01_INTERVIEW_PREP.md` | `reports/failure_prediction/feasibility/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_01_REPORT.md` | `reports/failure_prediction/feasibility/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_02_REPORT.md` | `reports/failure_prediction/target_verification/v1/manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_03_REPORT.md` | `reports/failure_prediction/class_imbalance/v1/manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_04_REPORT.md` | `reports/failure_prediction/steps_04_06/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_05_REPORT.md` | `reports/failure_prediction/steps_04_06/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_06_REPORT.md` | `reports/failure_prediction/steps_04_06/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_07_REPORT.md` | Fixed link in the sealed Notebook 06 complete review. Only the obsolete study link was removed. |
| `CODEX_NOTEBOOK_06_STEP_08_REPORT.md` | Fixed link in the sealed Notebook 06 complete review. Only the obsolete study link was removed. |
| `CODEX_NOTEBOOK_06_STEP_09_REPORT.md` | Fixed link in the sealed Notebook 06 complete review. Only the obsolete study link was removed. |
| `CODEX_NOTEBOOK_06_STEP_10_REPORT.md` | `reports/failure_prediction/steps_10_12/v1/manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_11_REPORT.md` | `reports/failure_prediction/steps_10_12/v1/manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_12_REPORT.md` | `reports/failure_prediction/steps_10_12/v1/manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_13_REPORT.md` | `mentor_review_v1.json`, `reports/failure_prediction/operational_evaluation/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_13_REPORT_CLARIFIED.md` | `reports/failure_prediction/frozen_inference/v1/preflight.json` |
| `CODEX_NOTEBOOK_06_STEP_14_REPORT.md` | `mentor_review_v1.json`, `reports/failure_prediction/formal_comparison/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_14_REPORT_CLARIFIED.md` | `reports/failure_prediction/frozen_inference/v1/preflight.json` |
| `CODEX_NOTEBOOK_06_STEP_15_REPORT.md` | `mentor_review_v1.json`, `reports/failure_prediction/independent_evaluation/v1/artifact_integrity_manifest.json` |
| `CODEX_NOTEBOOK_06_STEP_16_REPORT.md` | `reports/failure_prediction/frozen_inference/v1/artifact_integrity_manifest.json` |
| `CODEX_STEP_14_COMPLETE_REPORT.md` | `reports/heldout_evaluation/protocol_verification.json` |
| `CODEX_STEP_14_INTERVIEW_PREP.md` | `reports/heldout_evaluation/protocol_verification.json` |
| `CODEX_STEP_14_PREFLIGHT_REPORT.md` | `reports/heldout_evaluation/protocol_verification.json` |
| `CODEX_STEP_15_COMPLETE_REPORT.md` | `reports/anomaly_detection_final/step15_integrity_verification.json`, `reports/heldout_evaluation/final_checksums.json` |
| `CODEX_STEP_15_INTERVIEW_PREP.md` | `reports/anomaly_detection_final/step15_integrity_verification.json`, `reports/heldout_evaluation/final_checksums.json` |
| `CODEX_STEP_16_COMPLETE_REPORT.md` | `reports/anomaly_detection_final/final_checksums.json` |
| `CODEX_STEP_16_INTERVIEW_PREP.md` | `reports/anomaly_detection_final/final_checksums.json` |

The [checksum reference inventory](checksum_references.csv) indexes 1482 repository paths referenced by JSON hash records, archive mappings and sidecars, including ignored paths by name. It is a discovery index. Some records concern prior versions of the same name. The original manifests and archive mappings remain authoritative. No existing record, source snapshot, archive, model, threshold, feature, prediction, dataset, configuration, protocol or experimental conclusion changed.

All four guides in docs remain sealed under the anomaly final checksums. Prospective evaluation documents stay beside their digests under reports. The [research guide](../research/README.md) links to those originals. No new path resolver was required.

## References and overlap

- Rebased relative links in eight public moves. Removed only the link to the ignored study file in the three ranking reports for Steps 07–09. The [README](../../README.md) links to the new technical guides and indexes. [AGENTS.md](../../AGENTS.md) retains notebook instructions and adds the repository policy.
- No Python source, test, notebook or historical generator changed. The hash-protected ranking report generator includes a historical study link. Its notebook dependency rejects generation on the completed notebook. Do not reuse historical generators to publish new documentation.
- The root report set had no byte-identical Markdown duplicates. The Step 13 and 14 clarifications and the combined Steps 13–15 clarification explain fold identifiers. Their sealed counterparts and the complete sixteen-step review serve different verification and review purposes. Earlier consolidation and cleanup documents record distinct migrations. Preflight and readability notes retain their original historical context.
- Five pre-existing links in sealed Step 02–06 reports refer to retired working notebooks. Their verified replacements are the [Step 02 archive](../../archive/notebooks/failure_prediction/06_failure_prediction_step_02.ipynb), [Step 03 archive](../../archive/notebooks/failure_prediction/06_failure_prediction_step_03.ipynb) and [Steps 04–06 archive](../../archive/notebooks/failure_prediction/06_failure_prediction_steps_04_06.ipynb). The [migration manifest](../../reports/failure_prediction/consolidation/v2/migration_manifest.json) resolves all three. Original links are unchanged.

## Verification

Anaconda Python 3.13.5 with nbformat 5.10.4 ran the following checks from the project root.

| Check | Result |
|---|---|
| `scripts.validate_notebooks` | Passed for 340 and 110 cells, two Markdown cells each |
| `scripts.verify_notebook_cleanup` | Passed protected code and outputs, historical helper hashes, Git prefixes, original sidecars, model and threshold records |
| `scripts.notebook06_archive` | Passed 890 comparisons including nine archive entries and repeated references |
| `unittest discover -s tests -p test_notebook_format.py -v` | Nine passed, zero skipped |
| Local Markdown links | New and modified destinations resolve. Five legacy links documented above |
| Working tree | `git diff --check` passed and index unchanged |

The source, configuration, notebook, archive, audit and test files matched the initial byte inventory. No modified Python sources required compilation. No notebook cells, data pipelines, training, scoring, evaluation or model-dependent tests ran. Notebook 07 remains untouched. No staging, commit, push, merge or history rewrite occurred.

## Initial Git status

```text
 M CODEX_STEP_14_COMPLETE_REPORT.md
?? CODEX_AUDIT.md
?? CODEX_NOTEBOOK_05_READABILITY_REPORT.md
?? CODEX_STEP_10_14_REPORT.md
?? CODEX_STEP_10_15_REPORT.md
?? CODEX_STEP_11_COMPLETE_REPORT.md
?? CODEX_STEP_12_COMPLETE_REPORT.md
?? CODEX_STEP_13_COMPLETE_REPORT.md
?? CODEX_STEP_14_INTERVIEW_PREP.md
?? CODEX_STEP_14_PREFLIGHT_REPORT.md
```

## Final Git status

The following includes individual untracked destinations. The ignored study copy is intentionally absent.

```text
 M .gitignore
 M AGENTS.md
 D CODEX_NOTEBOOK_06_STEPS_07_09_INTERVIEW_PREP.md
 D CODEX_NOTEBOOK_06_STEPS_13_15_COMPLETE_REPORT_CLARIFIED.md
 M CODEX_NOTEBOOK_06_STEP_07_REPORT.md
 M CODEX_NOTEBOOK_06_STEP_08_REPORT.md
 M CODEX_NOTEBOOK_06_STEP_09_REPORT.md
 D CODEX_NOTEBOOK_CLEANUP_FINAL_REPORT.md
 M CODEX_STEP_14_COMPLETE_REPORT.md
 M README.md
?? CODEX_AUDIT.md
?? CODEX_STEP_14_INTERVIEW_PREP.md
?? CODEX_STEP_14_PREFLIGHT_REPORT.md
?? docs/architecture/README.md
?? docs/audits/anomaly_notebook_preflight.md
?? docs/audits/checksum_references.csv
?? docs/audits/notebook_cleanup.md
?? docs/audits/repository_organization_report.md
?? docs/methodology/README.md
?? docs/reports/anomaly_detection/README.md
?? docs/reports/anomaly_detection/evaluation_policy.md
?? docs/reports/anomaly_detection/isolation_forest.md
?? docs/reports/anomaly_detection/pca_reconstruction.md
?? docs/reports/anomaly_detection/state_aware_detection.md
?? docs/reports/anomaly_detection/statistical_baseline.md
?? docs/reports/failure_prediction/README.md
?? docs/reports/failure_prediction/operational_and_independent_review.md
?? docs/research/README.md
```
