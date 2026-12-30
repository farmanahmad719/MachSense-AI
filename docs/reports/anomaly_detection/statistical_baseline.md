# MachSense AI — Step 10.14 baseline engineering corrections

Work stayed on `feature/state-aware-anomaly-detection` at `c9a0ed0`. Tasks A and B are implemented. Tasks C and D are read-only investigations. No Step 11 work, test observations, full feature matrices, pipeline regeneration, dataset writes, commits or pushes were involved.

## 1. Files and cells

Cell numbers below are zero-based JSON indices in [Notebook 05](../../../notebooks/05_anomaly_detection.ipynb), not kernel execution counts. No cells were inserted or removed.

| Cells | Before | After and reason |
|---|---|---|
| 3, 5, 7 | Working directory with one special case, two validation path names | Walk up from the resolved working directory looking for both the preprocessing configuration and Notebook 05. Fail clearly if absent. Define the directory tree early and use one VALIDATION_PATH for schema and data reads. |
| 115, 127, 129 | Relative reports directory for statistics, correlation and inventory files | Every writer uses REPORTS_DIR so starting in notebooks cannot redirect output. |
| 134 | Literal ddof inside the fit | Name baseline_ddof once and reuse its value of zero in fitting and serialization. |
| 142 | Recomputed root and validation path | Reuse cell 5 and keep the file check and projected read. |
| 172 | Literal quantile inside selection | Name experimental_quantile once for selection and configuration. The value remains 0.99. |
| 197, 198, 200, 201 | Rebuilt directory paths for discovery and failure metadata | Use DATA_DIR and REPORTS_DIR for discovery, failure events, gap summary and distribution. |
| 221 | Relative baseline output directory | Use the canonical directory, guard against numerical drift, export parameters and verify replay. |
| 223, 224 | Hand-copied settings and six expected files | Write runtime settings and provenance and check all seven artifacts, including the CSV. |
| 225 | Late Git-root search, reassignment and directory creation after writes | Keep diagnostic prints. Cell 3 already defines these paths and 221 creates the directory before export. |

Other deliverables are [baseline_parameters.csv](../../../reports/statistical_baseline/baseline_parameters.csv), [baseline_configuration.json](../../../reports/statistical_baseline/baseline_configuration.json) and this report. No other notebook changed.

## 2. Path behavior

The two project markers distinguish this checkout from an arbitrary folder called notebooks and work without Git metadata. Cell 3 derives DATA_DIR, MODEL_READY_DIR, CONFIG_DIR, PREPROCESSING_CONFIG_PATH, REPORTS_DIR, BASELINE_REPORT_DIR, PARAMETERS_PATH and BASELINE_CONFIG_PATH. Cell 5 derives the three partition filenames. Existing processed and robust auxiliary lookups already descend from DATA_DIR. Other discovery loops already use the project root. Relative paths stored in JSON are relative to the repository root, making them portable between machines.

The historical evaluation writer in 222 already uses BASELINE_REPORT_DIR. It was neither changed nor run. The same applies to the evaluation algorithms. Existing plot annotations and checks specific to this experiment were left alone.

## 3. Reference fitting and configuration

Cell 134 retained only six-decimal display output. The broader anomaly statistics use another population (775,194 rows for TP2). Neither could recover the original full precision. The user approved a lightweight refit. The harness projected only TP2, H1, DV_pressure, Reservoirs, Oil_temperature, Motor_current, failure_label and failure_within_24h from model-ready training. All 838,521 rows had finite sensors. Requiring both labels to equal zero left 824,754 normal rows. No validation data entered the fit.

The fit still calls pandas mean and std(ddof=0) on the original float32 reference, then squares the fitted standard deviation for variance. Dividing by N defines this population convention. Cell 135 still standardizes in float64, takes the maximum absolute Z-score and identifies its sensor. The 253,949 finite normal validation observations calibrate the empirical 99th percentile with linear interpolation. Strict exceedance, 30-second persistence, 20-second maximum gap and 24-hour horizon are unchanged. All original JSON key values were checked for equality before export. The new fields describe the file, count, dtype, variance convention, runtime, training rules and validation population.

## 4. Validation performed

- Parsed the notebook JSON and all 224 Python cells among 227 cells. nbformat validation on a copy completed with a pre-existing missing-ID warning for cell 6. The original cell metadata, outputs and execution counts were preserved, including historical outputs that predate the new checks.
- Executed cells 3 and 5 from both real working directories. Both resolved the same root and parameter destination, and the partition existence checks passed. Only the test filename was checked. A temporary synthetic layout rejected missing markers and resolved its notebooks child correctly after both markers were supplied.
- In an isolated Python harness, used the feature and column definitions from 130 and 131 and substituted the approved eight-column training read. Executed 132–136, 142, 145–148, 160, 172, 221 and 223–225 with display suppressed. Cell 136's synthetic scoring test passed. Validation used 10 columns and all 262,665 rows were finite. This was partial execution. The broad feature analysis, plots, alert pipeline and historical result writer were not run.
- Initial harness attempts omitted the validation column list and then requested a training timestamp in cell 143. The final harness took the list from 131 and skipped 143 because training timestamps were outside the approved projection. That cross-split assertion was not rerun.
- The default Python 3.12 environment (pandas 2.3.3, NumPy 2.5.1) produced a different calibration value, 3.155660069682515. The equality check stopped that attempt before writing. The installed Anaconda Python 3.13.5 matched the notebook metadata. With pandas 2.2.3, NumPy 2.1.3 and Bottleneck 1.4.2 enabled, all displayed fitted statistics matched and the threshold reproduced **3.1443386793426074** exactly. The specific library responsible for the difference was not isolated. Float32 reductions can depend on implementation and summation order.
- A deliberately perturbed in-memory threshold triggered the export guard before writing. The seven expected files were nonempty and the JSON reloaded equal to the runtime dictionary. Compared the five historical CSVs against HEAD with line endings normalized. All matched.

## 5. Parameter serialization verification

The six ordered rows contain Sensor, Mean, Std, Variance, Reference_count and ddof. Promoting fitted numbers to float64 before formatting with 17 significant digits preserves the exact numeric value of each original float32 estimate. It does not change the fit. Use pandas read_csv with index_col="Sensor" and float_precision="round_trip". The stored variance reflects squaring in the fit dtype, so recomputing it in double precision may differ slightly.

The helper checks existing values before replacement and verifies the reloaded table exactly, including order, counts and ddof. A temporary two-sensor example in deliberately nonalphabetical order passed. The notebook compares signed Z-scores, maxima and dominant sensors on every thousandth reference row (825 rows). Both numerical tolerances are 1e-12 because replay uses identical inputs and float64 arithmetic. Sensor labels must agree exactly.

An additional independent replay on all 262,665 validation observations gave **maximum absolute score difference 0.0** and identical dominant sensors. This establishes lossless replay of the approved refit. There is no archived full-precision historical parameter vector for a direct bitwise comparison to the former kernel.

## 6. Boundary censoring investigation

Notebook 03 cells 63 and 71–72 define horizon labels and censor any prediction whose horizon reaches or crosses the next split. The configured validation interval is [2020-06-01 00:00:00, 2020-07-11 00:00:00). The processed validation partition has 287,137 timestamps from June 1 00:32:02 to July 10 23:59:56. The latter timestamp is the observed endpoint, distinct from the exclusive calendar boundary.

Notebook 04 cell 282 keeps nonfailure rows with a binary target. There were 17,315 active failure rows and 7,157 rows in the final masked day. Applying the filter to processed validation reproduced the entire ordered model-ready timestamp sequence exactly. Its last eligible prediction is July 9 23:59:50. Its horizon ends July 10 23:59:50, six seconds before the last processed observation.

Notebook 05 cells 196, 204 and 215–217 use the last eligible prediction as validation_end. Episode status requires a match or a horizon ending by that timestamp. Exposure is clipped at validation_end minus another 24 hours, July 8 23:59:50. That subtracts the horizon twice for this partition.

Monitoring exposure measures time actually represented by adjacent observations. Using cells 163, 195 and 206 as the specification, the audit summed positive intervals of at most 20 seconds within one segment, clipping the right endpoint to the cutoff and discarding negative contributions. The historical denominator was reproduced exactly. Active failures and recording gaps do not contribute a continuous day of exposure.

| Quantity | Historical policy | Investigation only, single censoring |
|---|---:|---:|
| Observed eligible seconds | 2,578,043 | 2,652,559 |
| Monitored days | 29.838461 | 30.700914 |
| Matched / unmatched / unevaluable | 1 / 48 / 1 | 1 / 49 / 0 |
| Unmatched per monitored day | 1.608662 | 1.596044 |
| Episode precision | 1/49 = 2.0408% | 1/50 = 2.0000% |

The difference is 74,516 seconds (20 h 41 min 56 s). Episode 50 starts July 9 23:20:01 and its horizon ends July 10 23:20:01, inside observed validation. All 50 episode horizons end by the processed endpoint. Only episode 50 changes classification. These are counterfactual calculations from saved episodes, not replacement results.

**Proposed rule.** Let B be the exclusive split boundary, G the last reliable ground-truth time and H the horizon. Require t + H < B and t + H <= G. For each valid interval (a,b], sum max(0, min(b, B-H, G-H) - a) in seconds. Here G-H is July 9 23:59:56, later than the last eligible prediction. All eligible intervals therefore count. Apply the same endpoint logic to unmatched episode eligibility. This assumes documented event coverage through G. Sensor timestamps alone cannot prove maintenance-log completeness, and gaps still limit observable exposure.

## 7. Event matching investigation

Cell 204 selects events starting after the first validation observation whose warning window begins by the last eligible observation. Cell 212 matches against all failure_event_reference records using activation in [start minus 24 hours, start). Cell 214 reports only validation_events. Cell 215 takes matched episode IDs from the broader matching table. This is a real inconsistency in scope.

The read-only comparison checked all 50 saved activations against each documented event window. F1 and F2 were earlier, and F4's warning window began after validation. All three had zero matches. F3 alone qualified and matched episode 33 at June 5 09:50:49, 551 seconds before 10:00:00. Both collections therefore give the same match, one detected event out of one and unchanged lead time. Only event metadata was needed.

**Proposed rule.** Build one table of documented events within validation ground truth whose warning windows intersect eligible monitored time. Use it for coverage, matching, episode status and recall. Report excluded or partial windows with reasons, distinguish zero monitoring coverage from missed detection, and predefine overlap handling (for example, assign each activation to the earliest qualifying future event). Keep activation-based matching and earliest activation for lead time. No policy was changed.

## 8. Remaining risks and blockers

No export blocker remains. Exact refitting depends on the numerical environment. Prefer the saved parameters for replay. The guard protects sequential execution at 221, but running historical writer 222 independently can still replace reports. One validation event cannot establish generalization. Validation also supplies the calibration population. Ground-truth completeness and policy for partial windows need review. The existing missing ID may require a separate notebook maintenance change under future nbformat versions.

## 9. Git diff summary

Against HEAD, Notebook 05 has 116 inserted and 115 deleted lines across 17 source cells. The baseline JSON has 29 inserted and one deleted line. New untracked deliverables are the seven-line parameter CSV and this report. The pre-existing untracked CODEX_AUDIT.md was left alone. Git diff --check passed with a Windows LF-to-CRLF advisory for the notebook. No changes were staged.

## 10. Recommended next actions

Review the exported parameters and environment first. Confirm ground-truth coverage and approve a single censoring and event eligibility policy before changing evaluation. If approved, write any revised metrics to a separate versioned location and retain the historical baseline for comparison. Resolve these choices before Step 11.
