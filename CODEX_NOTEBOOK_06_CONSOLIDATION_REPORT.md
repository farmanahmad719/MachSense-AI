# Notebook 06 · Canonical migration

[Active notebook](notebooks/06_failure_prediction.ipynb) · [Migration manifest](reports/failure_prediction/consolidation/v2/migration_manifest.json) · [Cell map](reports/failure_prediction/consolidation/v2/cell_mapping.csv) · [Verification](reports/failure_prediction/consolidation/v2/verification.json)

## Final structure

The active directory now contains one Failure Prediction notebook. Steps 1–6 follow the existing chronological order. The first cell is a reading and development guide. The next 111 cells map one-to-one to the four experiment notebooks. The previous consolidated version supplied the shortened narrative, numbering and layout. Its results appear once. Only the guide and per-cell provenance changed from that version.

Append future approved work to the canonical path. Store separately versioned experiment snapshots and their manifests outside the working notebook directory. The migration checks bind historical copies only. Step 7 has not begun and the supervised protocol remains pending approval.

## Archived originals

Each file was copied and compared byte-for-byte before replacement or removal. The filenames below were originally under `notebooks/`. The four experimental snapshots matched the original recorded hashes. The previous consolidation had no frozen whole-file digest, so its digest was taken before migration.

| Original filename and archive link | Cells | Bytes | SHA-256 |
|---|---:|---:|---|
| [06_failure_prediction.ipynb](archive/notebooks/failure_prediction/06_failure_prediction.ipynb) | 43 | 1,092,058 | `dc910f54696df7c40b4c8ad29f489dce805d10cd1f7f1cf6941033ee8b855741` |
| [06_failure_prediction_consolidated.ipynb](archive/notebooks/failure_prediction/06_failure_prediction_consolidated.ipynb) | 112 | 1,146,334 | `c75f4d950c46da780996e5505903b578ed871a71c11ea71543baead7b6e4b6b3` |
| [06_failure_prediction_step_02.ipynb](archive/notebooks/failure_prediction/06_failure_prediction_step_02.ipynb) | 9 | 6,395 | `0c4ea59912dc40d386c1377854070c5c112140c12567b84d6be57e4d2a331d8b` |
| [06_failure_prediction_step_03.ipynb](archive/notebooks/failure_prediction/06_failure_prediction_step_03.ipynb) | 5 | 4,178 | `de9bf74e784319ad90e434b76c34fb403a51bbb7da29d6b3fc77d00870eba6be` |
| [06_failure_prediction_steps_04_06.ipynb](archive/notebooks/failure_prediction/06_failure_prediction_steps_04_06.ipynb) | 54 | 18,990 | `bea736f5639b97a68aadf3f7e0b24c70372c872eee758f21a0e04d6cb081141b` |

The [support archive](archive/notebooks/failure_prediction/support/) preserves the prior consolidation report and three original scripts. The scripts have a .snapshot extension to prevent accidental use as current entry points. Preserve these files unchanged. Git attributes disable line-ending conversion in the snapshot and migration directories.

## Integrity migration

- The original Step 1 notebook and the working notebook share a historical path. For historical checks, [the resolver](scripts/notebook06_archive.py) maps the exact original path and expected digest to a pinned snapshot. A mismatch or missing archive fails verification. There is no fallback to the live notebook. All five wrong-digest probes were rejected.
- [Step 2](scripts/verify_targets.py) and [Step 4](scripts/forecast_folds.py) use this resolver. After removal of companion paths, all 33 Step 2 input records matched the saved input map and all 808 Step 4 records matched. Step 3 checks aggregate reports directly. The original scripts retain their old manifest identities in the archive. Updated scripts have separate digests in the new verification record.
- [The Step 1 publisher](scripts/publish_feasibility.py) verifies historical evidence first and creates a unique export under reports/failure_prediction. It copies aggregate inputs and directs generated reports, figures, notebook and export manifest there. Exclusive creation protects the notebook destination. Its path logic and syntax were checked statically. The publisher was not executed.
- Historical manifests were neither edited nor regenerated. Verification covered the 756-entry historical baseline, all 76 Step 1–6 outputs and the earlier consolidation records, including their recorded notebook hashes. Counts overlap. From the project root run `python -B -m scripts.notebook06_archive` in the project environment to verify the archive and frozen evidence without executing notebooks.

## Preservation and limitations

All 40 code sources, execution counts and 40 saved outputs match the original cells and the earlier consolidation. Ten embedded figures, two linked images, five HTML table outputs and the Markdown warning table remain available. The zero-based map records historical paths, original indices, cell IDs and explicit archive locations. All 112 IDs are unique. Notebook schema validation, Python compilation, static name checks, import discovery and all 17 Markdown links passed.

No notebook code, historical experiment or model was run. No dataset was accessed. Runtime behavior was not retested. Original reports and archived notebooks retain their old links by design. Resolve old notebook references through the migration manifest. A generic checker that blindly hashes current paths will report differences. Use the archive-aware verifier. Archived notebooks are evidence copies and may depend on their original location for links. Use the canonical notebook for development.

## Git state

At HEAD `0895772e89ea97a37a7754e0430fbbc402a39fc2`, the canonical file already had local Step 1 changes. Its working copy now contains the complete six-step notebook. The four removed companions were untracked, so their removal does not appear as tracked deletions. The archive, migration evidence, report and resolver are unstaged. The modified reproduction scripts were already untracked. The pre-existing Step 14 report change and unrelated working files were left alone. No staging, branch switch, commit or push occurred.
