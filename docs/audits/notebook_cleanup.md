# MachSense AI notebook cleanup

## Result

The current working notebooks each contain Goal, executable Python cells, and Final Conclusion. Historical snapshots retain the complete original narratives, positional references, and saved evidence. The new root AGENTS.md applies the formatting policy to completed working notebooks from 05 onward.

| Notebook | Total before → after | Markdown before → after | Code before → after | Preserved outputs | Embedded PNGs | Original Markdown words removed | Net word reduction | Interview sections | Prompt sections |
|---|---|---|---|---|---|---|---|---|---|
| 05 | 455 → 340 | 117 → 2 | 338 → 338 | 266 | 27 | 12,452 | 12,374 | 94 | 0 |
| 06 | 309 → 110 | 201 → 2 | 108 → 108 | 147 | 56 | 3,526 | 3,449 | 0 | 0 |

Word counts use whitespace splitting of the original Markdown, including headings and links. Net counts subtract the two new cells. Interview sections count original cells explicitly mentioning interviews, including interview concepts. Neither notebook contained a separately labeled prompt section. Report filenames containing CODEX were links. All historical Markdown was moved into separate reading copies under the audit directory. The original reports were left intact.

## Historical and working identities

### 05_anomaly_detection

- Original and current path is `notebooks/05_anomaly_detection.ipynb`
- Read-only original is `archive/notebooks/anomaly_detection/steps_01_16/v1/05_anomaly_detection.ipynb` with its adjacent `.sha256` file
- Original SHA-256 is `89d120813989870206ea0c61eca0269aa1111ab0ca21cef0471436d2a04b2bbe`
- Working SHA-256 is `2ea334a63f98c15b4d6b6f35ccc097f8e405658e288741cec638b7a7fa2c2462`
- [Full original index and ID to working index and ID mapping](../../audit/notebook_cleanup/v1/05_anomaly_detection.csv)
- [Historical reading copy](../../audit/notebook_cleanup/v1/05_anomaly_detection.md)

### 06_failure_prediction

- Original and current path is `notebooks/06_failure_prediction.ipynb`
- Read-only original is `archive/notebooks/failure_prediction/steps_01_16/v1/06_failure_prediction.ipynb` with its adjacent `.sha256` file
- Original SHA-256 is `22b8785bf0e858cd569a6662a0ec84480736f3e5ea7daac8a3686dad4241c74c`
- Working SHA-256 is `b3f052211f8e5ab34f116fb7973f3199e0bd8698bdbbde9e6217656582f22de7`
- [Full original index and ID to working index and ID mapping](../../audit/notebook_cleanup/v1/06_failure_prediction.csv)
- [Historical reading copy](../../audit/notebook_cleanup/v1/06_failure_prediction.md)

The maps use zero-based indices. Blank destinations identify retired Markdown. The two new boundary texts replace the old narrative. The original and working JSON manifests in [audit version 1](../../audit/notebook_cleanup/v1/) record each code cell's index, ID, execution count, SHA-256 of joined UTF-8 source and SHA-256 of key-sorted JSON outputs. The verifier also compares complete parsed cells, including metadata and outputs.

## Compatibility and source preservation

All 446 code cells retained their sequence and execution counts. All 413 output objects compare equal. Notebook 06 retained every code source. Notebook 05 retained 335 exact sources. The changes to the other three are listed below.

- Original 226 now lists replay prerequisites by stable ID in its opening comment. The parsed implementation is identical.
- Original 258 and 292 read the original Step 16 snapshot and verify its SHA-256 before extracting definitions at historical indices 248 and 280. Removing only this path and digest adaptation for comparison yields identical Python syntax trees.
- Original 6 received ID `anomaly-input-check-006`. All existing code IDs were retained. Historical validation still checks the original missing ID.

The archive resolver uses original path and digest. [The evidence map](../../audit/notebook_cleanup/v1/evidence.json) records the versions and original source copies for modified Python files. Existing migration records remain authoritative for earlier versions. No historical expected digest was rewritten.

| Dependency | Evidence used |
|---|---|
| Comparison, synthetic comparison fixtures, held-out helper extraction and anomaly final audit | Original 05 Step 16 and the original Git prefixes for Steps 13–15. The Step 15 checksum still uses its own Git blob. |
| Feasibility, target and temporal checks | Original 05, archived scripts, and existing Notebook 06 migration records |
| Development review and operational gate | Notebook 06 through Step 12 |
| Mentor review and inference package prerequisites | Notebook 06 through Step 15 |
| Final failure audit | Notebook 06 through Step 16 |
| Ranking, review appenders, feasibility publisher | Working or exported notebooks. Append paths retain code before the conclusion. The legacy ranking writer filters its transient insertion markers before saving and guards against reuse on completed work. |

## Verification

- `python -B -m scripts.validate_notebooks` passed for both current files. JSON, nbformat schema, IDs, Python syntax, boundary headings, narrative scans and sealed cell records passed.
- `python -B -m scripts.verify_notebook_cleanup` passed. This checks the original sidecars, mappings, all protected cells, historical hash manifests, migration files, 890 consolidation checks including repeated paths, five helper hashes, frozen source records, Git prefixes, comparison and anomaly checksums, failure review stages, ranking artifacts, package files, model and threshold records.
- `python -B -m unittest discover -s tests -p test_notebook_format.py -v` passed all nine synthetic tests. No tests in that selection were skipped.
- Python source compilation and `git diff --check` passed. No staged changes.

Static checks cannot establish the meaning of arbitrary future prose. The working digests protect these two exact versions. Future approved extensions need separately versioned records. No notebook cells, generation pipelines, dataset-dependent tests, model tests, training, recalibration, scoring or held-out evaluations ran. No raw, processed or held-out datasets were opened. Verification read stored report and artifact bytes only. Historical archives are read-only local files with digest checks, without external write-once storage.

## Files and final Git status

The following full short status includes the report, source snapshots, mappings and scripts. The modified Step 14 report and untracked audit, readability, Step 10–14 and interview documents predated this cleanup. The two archive folders and their attributes and sidecars were created in the earlier snapshot phase and remained unchanged in this phase. Other entries belong to the cleanup. Nothing was staged, committed, pushed or merged. Notebook 07 was not started.

```text
 M .gitattributes
 M CODEX_STEP_14_COMPLETE_REPORT.md
 M notebooks/05_anomaly_detection.ipynb
 M notebooks/06_failure_prediction.ipynb
 M scripts/anomaly_audit.py
 M scripts/append_review.py
 M scripts/failure_audit.py
 M scripts/failure_feasibility.py
 M scripts/inference_package.py
 M scripts/notebook06_archive.py
 M scripts/operational_freeze.py
 M scripts/publish_feasibility.py
 M scripts/ranking_notebook.py
 M scripts/review_sections.py
 M scripts/step16_sections.py
 M scripts/verify_development_review.py
 M scripts/verify_mentor_review.py
 M src/heldout_evaluation.py
 M src/model_comparison.py
 M tests/test_model_comparison.py
?? AGENTS.md
?? CODEX_AUDIT.md
?? CODEX_NOTEBOOK_05_READABILITY_REPORT.md
?? CODEX_NOTEBOOK_CLEANUP_FINAL_REPORT.md
?? CODEX_STEP_10_14_REPORT.md
?? CODEX_STEP_10_15_REPORT.md
?? CODEX_STEP_11_COMPLETE_REPORT.md
?? CODEX_STEP_12_COMPLETE_REPORT.md
?? CODEX_STEP_13_COMPLETE_REPORT.md
?? CODEX_STEP_14_INTERVIEW_PREP.md
?? CODEX_STEP_14_PREFLIGHT_REPORT.md
?? archive/notebooks/anomaly_detection/.gitattributes
?? archive/notebooks/anomaly_detection/steps_01_16/v1/05_anomaly_detection.ipynb
?? archive/notebooks/anomaly_detection/steps_01_16/v1/05_anomaly_detection.ipynb.sha256
?? archive/notebooks/failure_prediction/steps_01_16/v1/06_failure_prediction.ipynb
?? archive/notebooks/failure_prediction/steps_01_16/v1/06_failure_prediction.ipynb.sha256
?? audit/notebook_cleanup/v1/05_anomaly_detection.csv
?? audit/notebook_cleanup/v1/05_anomaly_detection.md
?? audit/notebook_cleanup/v1/06_failure_prediction.csv
?? audit/notebook_cleanup/v1/06_failure_prediction.md
?? audit/notebook_cleanup/v1/evidence.json
?? audit/notebook_cleanup/v1/original.json
?? audit/notebook_cleanup/v1/sources/anomaly_audit.py.snapshot
?? audit/notebook_cleanup/v1/sources/append_review.py.snapshot
?? audit/notebook_cleanup/v1/sources/failure_audit.py.snapshot
?? audit/notebook_cleanup/v1/sources/failure_feasibility.py.snapshot
?? audit/notebook_cleanup/v1/sources/heldout_evaluation.py.snapshot
?? audit/notebook_cleanup/v1/sources/inference_package.py.snapshot
?? audit/notebook_cleanup/v1/sources/model_comparison.py.snapshot
?? audit/notebook_cleanup/v1/sources/notebook06_archive.py.snapshot
?? audit/notebook_cleanup/v1/sources/operational_freeze.py.snapshot
?? audit/notebook_cleanup/v1/sources/publish_feasibility.py.snapshot
?? audit/notebook_cleanup/v1/sources/ranking_notebook.py.snapshot
?? audit/notebook_cleanup/v1/sources/review_sections.py.snapshot
?? audit/notebook_cleanup/v1/sources/step16_sections.py.snapshot
?? audit/notebook_cleanup/v1/sources/test_model_comparison.py.snapshot
?? audit/notebook_cleanup/v1/sources/verify_development_review.py.snapshot
?? audit/notebook_cleanup/v1/sources/verify_mentor_review.py.snapshot
?? audit/notebook_cleanup/v1/working.json
?? scripts/notebook_history.py
?? scripts/validate_notebooks.py
?? scripts/verify_notebook_cleanup.py
?? tests/test_notebook_format.py

```
