# MachSense AI · Model evaluation through Step 8

## Executive summary

**No supervised configuration detected both development failures.** Across 48 configurations per event, F2 had zero detections and F3 had 31. The same counts held on native and common support. A long lead could coincide with less than a minute of continuous warning and more than 40 unmatched episodes per monitored day. These findings do not establish reliability or identify a deployment candidate.

Three of eight primary anomaly configurations matched the single validation event. Their detection task differs from forecasting. The records support separate comparisons only.

## Completed work and evidence

1. [Scope and integrity](01_scope.md)
2. [Population and support audit](02_populations.md)
3. [Analytical and anomaly references](03_baselines.md)
4. [Eight anomaly configurations](04_anomaly.md)
5. [Supervised ranking and contrasts](05_supervised.md)
6. [Point-level reconciliation](06_points.md)
7. [Documented events and episodes](07_events.md)
8. [Early-warning effectiveness](08_warnings.md)

The [registry](../../../../reports/model_evaluation/steps_01_08/v1/evidence_registry.csv) indexes 237 records. These comprise 32 anomaly development scenarios, 192 supervised results, 12 historical anomaly aggregate records and one independent feasibility review. Each entry records source, digest, origin, authorization, score type and population. The [scope file](../../../../reports/model_evaluation/steps_01_08/v1/evaluation_scope.json) contains the fold, target, score and persistence contracts. A configuration appears under multiple supports, so neither the records nor rows are independent trials.

## Population and baselines

Training starts February 1, 2020. The first cut is May 1, followed by evaluation through May 31 on F2. The second cut is June 1, followed by evaluation until July 11 exclusive on F3. Training expands from F1 to F1 plus F2. The sensor endpoint is a maturity proxy, with maintenance coverage unconfirmed. Only inactive rows with mature known labels are eligible. Temporal inputs require history, and unavailable scores break monitoring.

The [support audit](../../../../reports/model_evaluation/steps_01_08/v1/common_support_audit.csv) reports the following intersections by event and horizon. Days are interval-based exposure. The positive column counts scored positives. The final column counts detections among 12 configurations at that horizon.

| Event | Hours | Eligible | Scored | Positive | Prevalence | Days | Window coverage | Detections |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| F2 | 1 | 210,138 | 209,820 | 363 | 0.1730% | 24.38 | 99.94% | 0 |
| F2 | 6 | 208,323 | 208,005 | 2,179 | 1.0476% | 24.17 | 99.99% | 0 |
| F2 | 12 | 206,143 | 205,825 | 4,358 | 2.1173% | 23.92 | 100% rounded | 0 |
| F2 | 24 | 203,146 | 202,840 | 7,448 | 3.6719% | 23.58 | 85.41% | 0 |
| F3 | 1 | 269,708 | 269,348 | 363 | 0.1348% | 31.47 | 99.83% | 7 |
| F3 | 6 | 268,966 | 268,606 | 2,179 | 0.8112% | 31.38 | 99.97% | 8 |
| F3 | 12 | 266,787 | 266,427 | 4,358 | 1.6357% | 31.13 | 99.99% | 6 |
| F3 | 24 | 262,665 | 262,311 | 8,716 | 3.3228% | 30.66 | 99.99% | 10 |

Raw A was fully available on eligible rows. Temporal B availability was at least 99.845%. High row availability can coexist with incomplete warning coverage. [Population figures](../../../../reports/model_evaluation/steps_01_08/v1/plots/02_population.png) show the F2 24-hour gap. Each intersection is local to a fold and horizon. Training histories and reference counts are separate.

The training constant ranged from 0.0469% to 1.6418% on native support. Its ROC area is 0.5 and AP equals local evaluation prevalence. Always-negative accuracy ranged from 96.32% to 99.87% despite zero covered-event recall. Precision and lead are undefined. The [baseline plots](../../../../reports/model_evaluation/steps_01_08/v1/plots/03_baselines.png) place AP against local prevalence to make this imbalance visible.

## Anomaly development

The [native primary records](../../../../reports/model_evaluation/steps_01_08/v1/anomaly_development_metrics.csv) describe F3. Global and the non-temporal comparators scored 262,665 validation rows. IF-C and PCA-C scored 260,842, also the eight-model intersection. Those denominators give prevalence of 3.3183% and 3.3415%. All eight primary AP values were below local prevalence.

| Model | AP | ROC area | Episodes | Matched | Unmatched/day | Lead in seconds |
|---|---:|---:|---:|---:|---:|---:|
| Global | .02710 | .40515 | 50 | 1 | 1.596 | 551 |
| State | .02815 | .45375 | 2 | 0 | .065 | — |
| IF-A | .02337 | .34017 | 26 | 0 | .847 | — |
| IF-B | .02328 | .34622 | 22 | 0 | .717 | — |
| IF-C | .02790 | .38319 | 114 | 6 | 3.542 | 46,338 |
| PCA-A | .03191 | .50290 | 27 | 0 | .879 | — |
| PCA-B | .02992 | .47567 | 6 | 0 | .195 | — |
| PCA-C | .02551 | .39759 | 49 | 3 | 1.509 | 31,933 |

The [scenario comparison](../../../../reports/model_evaluation/steps_01_08/v1/plots/04_detectors.png) preserves primary_full, primary_common, budget_full and budget_common. Diagnostic cutoffs were taken directly from the historical registry. All four scenarios matched F3 for Global, IF-C and PCA-C only. An initial reconciliation exposed two meanings of coverage. Historical point coverage uses the mask supplied to scoring, while population coverage counts scorable observations over the full validation denominator. These are both retained and checked independently.

## Historical anomaly context only

Only [published F4 aggregates](../../../../reports/model_evaluation/steps_01_08/v1/anomaly_historical_holdout_context.csv) are included. In primary native results, Global, IF-C and PCA-C had AP of .05737, .09823 and .11307 and ROC areas of .84302, .86511 and .89635. Their earliest leads were 4,043, 46,633 and 22,096 seconds. Warning coverage was 70.96%, 70.60% and 70.60%. The three-candidate common population had 362,179 of 364,956 rows. Earlier exploratory work exposed later observations. The single partially covered event cannot establish transfer. No additional model was run and no held-out evaluation was repeated.

## Supervised development and point checks

The Cartesian grid contains LR, RF and XGB, four horizons, two folds, raw and temporal inputs and two weighting policies. Each of the 96 identities was checked once on each support. The [native](../../../../reports/model_evaluation/steps_01_08/v1/plots/05_ranking_native.png) and [common](../../../../reports/model_evaluation/steps_01_08/v1/plots/05_ranking_common.png) heatmaps display four configurations per mean. Only 24 AP results exceeded prevalence on each support. All 24-hour results fell below the corresponding baseline. Of 768 saved contrasts, 336 compare aligned rows and 432 provide context only. The [pair table](../../../../reports/model_evaluation/steps_01_08/v1/paired_comparisons.csv) distinguishes percentage points from percent.

All 224 raw confusion matrices reconcile. Of 1,792 derived measures, 1,536 had historical counterparts and 256 were derived only. Maximum absolute discrepancy was 1.11 × 10⁻¹⁶. The tolerance was 10⁻¹⁰ absolute and relative, with matching undefined values. The [common confusion panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/06_confusion.png) fix raw features and unweighted training at one hour for F3. On native support RF-U-F2-1h-A recorded 85 TP, 7,888 FP, 261,457 TN and 278 FN. Its 23.42% recall came with 1.07% precision. Persistent activity accounted for 832 of 7,973 raw exceedance rows. There was no curve reconstruction or independent-row uncertainty calculation.

## Events and warning reliability

The [transfer matrix](../../../../reports/model_evaluation/steps_01_08/v1/plots/07_transfer.png) shows 48 F2 misses and 17 F3 misses. On F3 the LR, RF and XGB families detected 4, 13 and 14 of 16 configurations respectively. Three F2 configurations had raw positive-window exceedances without matched activation. Twenty native runs had undefined episode precision. Multiple episodes give at most one detection per event. Unevaluable episodes do not enter precision. Unmatched episodes need investigation and cannot be labeled confirmed physical false alarms.

The [timing figures](../../../../reports/model_evaluation/steps_01_08/v1/plots/08_timing.png) compare first lead and longest sustained activity. Global, IF-C and PCA-C had total active times of 545, 595 and 89 seconds on F3, with longest spans of 545, 258 and 89 seconds. PCA-C had two matched single-observation activations with zero measured span.

The [reliability plots](../../../../reports/model_evaluation/steps_01_08/v1/plots/08_reliability.png) show the limits of lead alone. RF-U-F2-1h-A activated 551 seconds before F3 and recorded five matches, 318 total seconds and 129 continuous seconds at most. The last 60 positives supplied 93.56% of its AP. RF-U-F2-24h-A led by 1,306.75 minutes with 25 matches, 287 total seconds, 49 consecutive seconds at most and 1,231 unmatched episodes. Long lead does not establish a precursor or a useful response window.

Persistence qualification is not maintenance action time. Required response time, inspection capacity, error costs and maintenance-log completeness are unknown. No new persistence requirement, combined recall or model selection is justified.

## Reproduction and audit

Use the repository root, full Git history, registered local model binaries and [recorded Anaconda environment](../../../../reports/model_evaluation/steps_01_08/v1/environment_information.json). The following checks read saved evidence and synthetic fixtures.

```powershell
& ~/anaconda3/python.exe -B -m scripts.validate_notebooks
& ~/anaconda3/python.exe -B -m scripts.verify_evaluation
& ~/anaconda3/python.exe -B -m unittest discover -s tests -p test_consolidated_evaluation.py -v
& ~/anaconda3/python.exe -B -m unittest discover -s tests -p test_evaluation.py -v
& ~/anaconda3/python.exe -B -m unittest discover -s tests -p test_notebook_format.py -v
```

For a fresh aggregate build, choose a nonexistent output directory. The entry point refuses an existing destination. Compare the regenerated CSV digests with the published table digests. A second build in a new temporary directory reproduced all 22 CSV files byte for byte. Timing and memory are run-specific. The notebook reads v1 and does not write evidence.

```powershell
& ~/anaconda3/python.exe -B -c "import sys,tempfile,pathlib; from scripts.evaluation_review import build,e; sys.addaudithook(e.guard); p=pathlib.Path(tempfile.mkdtemp())/'review'; build(p); print(p)"
```

[Phase records](../../../../reports/model_evaluation/steps_01_08/v1/phase_checkpoints.json) show four passes in 5.136, 1.220, 1.796 and 2.331 seconds. The largest phase-end resident memory sample was 239,349,760 bytes. This is not a peak measurement. The [test log](../../../../reports/model_evaluation/steps_01_08/v1/automated_tests.txt) records 23 new tests, 12 evaluator tests and nine formatting tests, all passing with zero failures, errors or skips.

The [verification ledger](../../../../reports/model_evaluation/steps_01_08/v1/artifact_verification.json) records 1,153 verified paths including 134 model or scaler files checked as bytes, notebook snapshots and five frozen helpers. The legacy unrestricted verifier was not executed in full. It would read disallowed files. The gate excluded 204 paths including score arrays, non-allowlisted historical evidence and a Parquet report. Their digests were not recomputed. The Python hook and source allowlist cover the review process and notebook code, without proving absence of access by unrelated processes or native system calls. No dataset, held-out row trace or estimator was loaded. No scoring, fitting, threshold generation, recalibration or new held-out evaluation took place.

[Notebook 07](../../../../notebooks/07_model_evaluation.ipynb) executed in a fresh Python 3.13.5 Jupyter kernel with temporary runtime directories after sandbox startup issues. It contains Goal, ten executed Python cells, five embedded figures and Final Conclusion. IDs are unique. Fourteen figures are saved. The initial execution attempts produced no notebook output file.

## Working tree and review decision

The starting branch was `feature/state-aware-anomaly-detection` at `657bce4af823050773608508b592b82d1aa03cf6`. Changes comprise Notebook 07, scoped byte-preserving attributes, the [metric module](../../../../src/consolidated_evaluation.py), [evidence gate](../../../../scripts/evaluation_evidence.py), [review builder](../../../../scripts/evaluation_review.py), [plots](../../../../scripts/evaluation_plots.py), [verifier](../../../../scripts/verify_evaluation.py), [tests](../../../../tests/test_consolidated_evaluation.py), these nine reports and the [v1 outputs](../../../../reports/model_evaluation/steps_01_08/v1/). The artifact manifest covers these new deliverables except itself and the shared Git attributes.

Steps 1–8 are ready for mentor review. Independent validation, operational acceptance and unrestricted historical replay remain unavailable. Step 9 requires review and authorization. Steps 9–15 and Notebook 08 remain untouched. No branch switch, staging, commit, merge or push occurred.

Final short status includes the pre-existing Step 14 report modification and three unrelated untracked documents.

```text
## feature/state-aware-anomaly-detection...origin/feature/state-aware-anomaly-detection
 M .gitattributes
 M CODEX_STEP_14_COMPLETE_REPORT.md
 M notebooks/07_model_evaluation.ipynb
?? CODEX_AUDIT.md
?? CODEX_STEP_14_INTERVIEW_PREP.md
?? CODEX_STEP_14_PREFLIGHT_REPORT.md
?? docs/reports/model_evaluation/
?? reports/model_evaluation/
?? scripts/evaluation_evidence.py
?? scripts/evaluation_plots.py
?? scripts/evaluation_review.py
?? scripts/verify_evaluation.py
?? src/consolidated_evaluation.py
?? tests/test_consolidated_evaluation.py
```
