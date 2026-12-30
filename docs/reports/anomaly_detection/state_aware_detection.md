# MachSense AI — Step 11 complete report

## 1. Executive summary

**Mixed performance, with deterioration in the early-warning objective.** The state-aware detector reduced unmatched validation episodes from 49 to 2 and retained the full monitored exposure. It missed F3, the sole eligible documented failure. The corrected global benchmark detected F3 551 seconds early. State-aware lead time is undefined. A quiet detector that misses the available warning is not a defensible replacement on this evidence.

All operational estimates are conditional on documented-event coverage. Validation informed calibration and the same validation period supplied these development metrics. No test observations were accessed. Neither detector was selected as the final model.

## 2. Completion and execution map

All 15 substeps completed in order. The following indices in [Notebook 05](../../../notebooks/05_anomaly_detection.ipynb) are zero-based. Each code cell follows its own explanatory Markdown cell.

| Step | Code | Executed result |
|---|---:|---|
| 11.1 | 228 | Loaded the v2 policy and checked fixed settings |
| 11.2 | 230 | Read and audited 16 columns per partition |
| 11.3 | 232 | Checked each binary domain before casting |
| 11.4 | 234 | Encoded modes and verified sampled string equivalence |
| 11.5 | 236 | Reconciled normal counts with Notebook 04 |
| 11.6 | 238 | Fitted training moments and exported 384 state-channel rows |
| 11.7 | 240 | Checked frozen fallback lookup |
| 11.8 | 242 | Scored both splits independently |
| 11.9 | 244 | Passed synthetic suites and prefix checks |
| 11.10 | 246 | Calibrated the fixed percentile and diagnostics |
| 11.11 | 248 | Evaluated point-level predictions |
| 11.12 | 250 | Generated persistent alert episodes |
| 11.13 | 252 | Applied the unchanged v2 evaluator |
| 11.14 | 254 | Compared with frozen global scores and saved operations |
| 11.15 | 256 | Reloaded and replayed the saved detector |

## 3. Files and reproduction

Only the notebook was modified among tracked files. Added [src/state_aware.py](../../../src/state_aware.py), [tests/test_state_aware.py](../../../tests/test_state_aware.py), this report and [the artifact directory](../../../reports/state_aware_baseline/). The module separates label-free encoding, finite checks, training-only selection, grouped fitting, fallback validation, read-only lookup compilation, scoring and artifact loading. Experiment execution and interpretation remain in the notebook. Existing src/evaluate.py and tests/test_evaluation.py were reused unchanged.

To reproduce the experiment in a clean kernel, execute only original cells **1, 3, 135, 165, 178**, then 227–256. These five prerequisites import packages, establish paths and define existing scoring, persistence and episode functions. Avoid historical training and export cells. An isolated Python harness executed the prerequisites and Step 11 code, using Agg for plots and suppressing inline display. Earlier phases were rerun as prerequisites. No full notebook execution is claimed. Recorded findings were appended to Markdown after execution. No synthetic notebook output was inserted.

For inference without fitting, from the repository root with a timestamped frame containing segment_id and all 12 named sensor columns:

```python
from pathlib import Path
from src.state_aware import restore, score

model, config = restore(Path("reports/state_aware_baseline"))
diagnostics, signed_z = score(frame, model)
raw = diagnostics.anomaly_score.gt(config["threshold"])
```

Raw decisions still require continuity and persistence handling. Preserve missing-score rows when constructing blocks. Read state keys as strings to retain leading zeros.

## 4. Mathematical methodology

At time $t$, let $b_k$ be the current binary reading in the ordered sequence COMP, DV_eletric, Towers, MPG, LPS, Pressure_switch. Use $s=\sum_{k=0}^5 b_k2^{5-k}$, represented with six bits. Reject any invalid bit before integer conversion. Thus 101001 is a categorical key, not a numeric risk level.

For each mode let $R_s$ contain training observations with that valid key, six finite analog values and both failure_label and failure_within_24h equal to zero. Let $N_s=|R_s|$. For channel $j$ compute

$$
\mu_{sj}=\frac{1}{N_s}\sum_{i\in R_s}x_{ij},\qquad
v_{sj}=\frac{1}{N_s}\sum_{i\in R_s}(x_{ij}-\mu_{sj})^2,\qquad
\sigma_{sj}=\sqrt{v_{sj}}.
$$

Population variance uses ddof 0. Empty groups are undefined. Apply local moments only if $N_s\ge1000$, the parameters are finite and $\sigma_{sj}>10^{-6}$. Otherwise choose the saved global pair for that channel. For the resulting parameters $m,d$, compute $z_{tj}=(x_{tj}-m_{sj})/d_{sj}$, $A_t=\max_j|z_{tj}|$ and the first maximizing sensor in declared order. Retain its sign and all six signed scores in memory. A Z-score is a standardized distance, not a probability.

Normal validation scores determine the empirical cutoff. At quantile $q$, interpolate linearly between adjacent sorted scores at zero-based position $(n-1)q$. Use strict $A_t>Q_q$ and 30 seconds of uninterrupted exceedance. For a failure at $f$, eligible activation times are in $[f-H,f)$, where $H=24$ hours. Eligibility, exposure and attribution are detailed in §13.

## 5. Data audit and observed mode distributions

The two projections contained 12 float32 signals, one datetime64[ns] timestamp, int32 segment_id and two int8 labels. Counts matched the historical manifest. Timestamps were increasing and unique, segments nondecreasing and training ended before validation. No missing or infinite measurements, unexpected digital dtypes, nonbinary bits or invalid states were found. A same-segment training discontinuity ends May 30 at 06:00:04 after F2. Validation had no within-segment gap over 20 seconds. Segment changes still matter.

| State | Train rows | Train % | Validation rows | Validation % | Normal train | Segments |
|---|---:|---:|---:|---:|---:|---:|
| 000000 | 4715 | 0.5623 | 4608 | 1.7543 | 3825 | 5 |
| 010000 | 440 | 0.0525 | 111 | 0.0423 | 440 | 79 |
| 010001 | 52506 | 6.2617 | 16034 | 6.1044 | 51920 | 162 |
| 010010 | 3 | 0.0004 | 1 | 0.0004 | 3 | 3 |
| 010011 | 844 | 0.1007 | 545 | 0.2075 | 836 | 52 |
| 011000 | 355 | 0.0423 | 67 | 0.0255 | 350 | 75 |
| 011001 | 52411 | 6.2504 | 30831 | 11.7378 | 51831 | 163 |
| 011010 | 4 | 0.0005 | 1 | 0.0004 | 4 | 4 |
| 011011 | 808 | 0.0964 | 535 | 0.2037 | 800 | 55 |
| 101001 | 2 | 0.0002 | 0 | 0 | 2 | 2 |
| 101100 | 738 | 0.0880 | 245 | 0.0933 | 731 | 105 |
| 101101 | 720679 | 85.9464 | 209675 | 79.8260 | 708997 | 180 |
| 111000 | 0 | 0 | 3 | 0.0011 | 0 | 0 |
| 111001 | 5003 | 0.5966 | 4 | 0.0015 | 5003 | 6 |
| 111101 | 13 | 0.0016 | 5 | 0.0019 | 12 | 12 |

Each split contains 14 unique states. Their union contains 15 of 64. The other 49 have zero observations. State 111000 was unseen in training. State 101101 lost 6.1204 percentage points and 011001 gained 5.4874. These are diagnostics only.

## 6. State support

All 824,754 eligible global training observations also have valid digital inputs. Every reference count agreed with Notebook 04's saved artifact. Five states meet support. Their normal-reference shares are 000000 (0.464%), 010001 (6.295%), 011001 (6.284%), 101101 (85.965%) and 111001 (0.607%). Nine observed training states are rare. Distinct segments indicate breadth of evidence, not statistical independence. In particular, 000000 and 111001 clear the count threshold with just five and six segments.

## 7. Fitted parameters

Each entry shows mean / population standard deviation. Full-precision statistics, sample counts, variances and validity flags are in [state_parameters.csv](../../../reports/state_aware_baseline/state_parameters.csv). Units follow the [UCI MetroPT-3 sensor definitions](https://archive.ics.uci.edu/dataset/791/metropt+3+dataset).

| Mode | TP2 bar | H1 bar | DV_pressure bar | Reservoirs bar | Oil °C | Motor A |
|---|---|---|---|---|---|---|
| 000000 | .055/.719 | 8.616/1.087 | −.01966/.00368 | 8.688/.754 | 64.678/1.127 | 1.381/1.867 |
| 010001 | 8.717/1.806 | .008/.345 | .451/.768 | 8.977/.767 | 64.461/8.915 | 5.778/.513 |
| 011001 | 8.784/1.780 | .008/.342 | .463/.784 | 8.982/.757 | 64.388/8.891 | 5.794/.504 |
| 101101 | −.011/.135 | 8.982/.580 | −.02069/.02431 | 8.997/.566 | 59.154/5.482 | 1.144/1.710 |
| 111001 | .171/1.198 | 9.490/1.471 | −.02391/.000603 | 9.671/.365 | 65.163/.965 | 3.957/.246 |

All 30 supported pairs passed. The smallest supported scale is about 0.000603 bar. Even a numerically valid small scale can amplify measurement changes. Motor current and pressures differ across switching regimes. Notebook 04 used medians and sample scales. This comparison uses means and population scales, with float64 accumulation for state fitting. The archived global fit used float32. Loading exact global values avoids environment-dependent refitting.

## 8. Fallback and monitoring

The 65-row lookup includes an invalid-digital row. Rare, unseen-reference and invalid keys select six global channels. An invalid or small supported scale uses the global pair only for that sensor. Invalid global scales or ordering raise errors. Invalid analog rows are unscorable and break continuity. No epsilon is added. See [fallback_summary.csv](../../../reports/state_aware_baseline/fallback_summary.csv).

| Split | Fully local | Rare | Unseen | Invalid bits | Partial fallback | Unscorable |
|---|---:|---:|---:|---:|---:|---:|
| Train | 835314 | 3207 | 0 | 0 | 0 | 0 |
| Validation | 261152 | 1510 | 3 | 0 | 0 | 0 |

Fallback retained all 1,513 affected validation observations (0.5760%). Only 12 were inside F3's warning window. Fallback is a coverage safeguard, not evidence that every rare regime behaves like the global population.

## 9. Score behavior

| Split | Count | Mean | Median | P95 | P99 | Max |
|---|---:|---:|---:|---:|---:|---:|
| Train | 838521 | 1.2964 | 1.2277 | 2.1017 | 3.1018 | 193.6013 |
| Validation | 262665 | 1.5790 | 1.3082 | 2.5897 | 11.5849 | 151.6454 |

All scores were finite. Validation dominant counts in sensor order were 6,593, 318, 10,722, 88,611, 112,182 and 44,239. The local detector identified DV_pressure on 9,025 rows where global scoring identified TP2. Median scores varied from 0.63 in 011001 to 11.58 in 000000. Only four validation rows occupied 111001, so its 115.90 peak cannot establish a stable tail.

## 10. Calibration

The calibration population comprised 253,949 normal validation rows. The following values were computed before event diagnostics.

| q | Score cutoff | Ties | Normal exceedance % | TP | FP | TN | FN |
|---|---:|---:|---:|---:|---:|---:|---:|
| .90 | 2.256793 | 228 | 9.9630 | 347 | 25301 | 228648 | 8369 |
| .95 | 2.603407 | 140 | 4.9856 | 84 | 12661 | 241288 | 8632 |
| .975 | 4.830859 | 0 | 2.5001 | 30 | 6349 | 247600 | 8686 |
| **.99** | **11.584867767764791** | **3711** | **0.1882** | **21** | **478** | **253471** | **8695** |
| .995 | 11.584868 | 3711 | 0.1882 | 21 | 478 | 253471 | 8695 |
| .999 | 17.300866 | 0 | 0.1000 | 15 | 254 | 253695 | 8701 |

All 3,711 primary ties were positive TP2 deviations in 000000, corresponding to TP2 approximately 8.39 bar. Of these, 3,226 coincided with a state change. A discrete mass of identical scores occupies both percentiles. Strict exceedance excludes the entire mass. Consequently fixing the percentile did not equalize point alarm rates. The other percentiles were diagnostic only.

## 11. Point-level evaluation

The shared population is 262,665 finite rows with 8,716 positives (3.3183%). The frozen global cutoff remained 3.1443386793426074. The [point table](../../../reports/state_aware_baseline/point_level_metrics.csv) includes both full and common populations. They coincide here.

| Metric | Global | State-aware |
|---|---:|---:|
| TP / FP | 71 / 2524 | 21 / 478 |
| TN / FN | 251425 / 8645 | 253471 / 8695 |
| Precision | 2.7360% | 4.2084% |
| Recall | 0.8146% | 0.2409% |
| Specificity | 99.0061% | 99.8118% |
| F1 | .012554 | .004558 |
| Balanced accuracy | .499103 | .500264 |
| ROC-AUC | .405153 | .453752 |
| Average precision | .027102 | .028147 |
| Normal exceedance | .9939% | .1882% |
| Scorable | 100% | 100% |

Precision is TP/(TP+FP), recall is TP/(TP+FN), specificity is TN/(TN+FP), F1 is 2TP/(2TP+FP+FN) and balanced accuracy averages recall and specificity. ROC area measures positive versus negative ranking with half credit for ties. Average precision sums precision weighted by recall increments. Both areas under ROC are below .5 and both average precisions below prevalence. Small ranking gains did not rescue recall. Consecutive positive rows describe one event, not thousands of independent trials.

## 12. Persistence

A raw anomaly activates only after 30 elapsed seconds in the same exceedance run. Continuity resets at a gap greater than 20 seconds, segment change or unscorable row. A mode change alone is allowed. Of 499 raw rows, 43 were active and 456 suppressed (91.3828%). Both episodes were dominated by Reservoirs and used global fallback throughout.

| Activation | Active rows | Duration | Peak | State composition |
|---|---:|---:|---:|---|
| June 8 13:40:46 | 6 | 49 s | 12.3498 | 010011 × 4, 011011 × 2 |
| July 8 17:57:19 | 37 | 357 s | 12.4455 | 010011 × 18, 011011 × 19 |

Mean and median active duration were 203 seconds. Duration measures last active time minus activation. Both activations were unmatched. Unmatched does not establish a physical false alarm.

## 13. Corrected event evaluation

The v2 policy supplies exclusive boundary B = 2020-07-11 00:00:00 and assumed G = 2020-07-10 23:59:56. The [dataset documentation](https://archive.ics.uci.edu/dataset/791/metropt+3+dataset) lists company-reported events without guaranteeing maintenance-log completeness. G is conditional. The last eligible model-ready timestamp is July 9 at 23:59:50. No second horizon was subtracted from it.

Require $t+H<B$ and $t+H\le G$. For each valid adjacent interval $(a,b]$, add $\max(0,\min(b,B-H,G-H)-a)$ in seconds. Pass the continuity blocks as evaluation segments so unavailable rows cannot be bridged. Assign each eligible activation to the earliest qualifying future event. Zero-coverage events stay visible outside the recall denominator. Positive partial windows remain eligible. The earliest matched activation determines lead time. Episode precision excludes unevaluable episodes.

F3 started June 5 at 10:00:00. Warning coverage was 86,394/86,400 seconds (99.9931%). One documented event was eligible and partial, zero had no coverage. The state detector detected zero and missed one. Its event match table is intentionally header-only. Undefined lead time is saved as NA.

## 14. Global comparison and masking investigation

[Operational benchmark](../../../reports/statistical_baseline_v2/operational_metrics.csv) and [calculated differences](../../../reports/state_aware_baseline/baseline_comparison.csv). Signed differences use state minus global. Relative percent is 100 times this difference divided by the global value where defined.

| Metric | Global v2 | State-aware |
|---|---:|---:|
| Detected / missed | 1 / 0 | 0 / 1 |
| Event recall | 100% | 0% |
| First activation before F3 | 09:50:49 | None |
| Lead time | 551 s | Undefined |
| Episodes | 50 | 2 |
| Matched / unmatched / unevaluable | 1 / 49 / 0 | 0 / 2 / 0 |
| Episode precision | 2% | 0% |
| Exposure seconds | 2652559 | 2652559 |
| Monitored days | 30.700914 | 30.700914 |
| Unmatched per day | 1.596044 | .065145 |
| Exposure relative to v2 | 100% | 100% |
| Fallback | Inapplicable | .5760% |

Unmatched burden fell 95.92% and total episodes fell 96%. Point recall fell 70.42% relative and F1 fell 63.69%. The global mean and scale offer one explanation per channel. The local score adds the key, support, signed departure and fallback reason but requires knowing which distribution was selected.

There were 300 within-block switches in the 8,716 warning rows. The final 30 minutes contained 18 switches in 182 rows, including 11 in the last 60 rows. In the final ten minutes 59 of 60 rows exceeded the global threshold versus zero local exceedances. At 09:50:49 a transition into 010001 occurred. Both detectors selected DV_pressure. Its global score was 5.4721 and local score 1.8471. Local mean and scale were .4512 and .7681 bar versus .0426 and .3340 globally. The same pressure was less exceptional within the new regime. The high pooled local cutoff compounded the effect. During the full warning window all 21 local exceedances had zero elapsed run time. None persisted.

This is evidence consistent with masking in this case. It cannot isolate a causal effect of a switch sensor, threshold ties or changing mode mix. No policy or sensor was tuned using this observation.

## 15. Plot guide

Each link opens the saved PNG. The interpretations apply to this run.

| Plot | Reading |
|---|---|
| [Distribution](../../../reports/state_aware_baseline/plots/distribution.png) | Log counts expose rare modes. Share changes show the shift from 101101 toward 011001. |
| [Support](../../../reports/state_aware_baseline/plots/support.png) | Five bars clear 1,000 normal examples. The largest rare group has 836. |
| [Means and scales](../../../reports/state_aware_baseline/plots/parameters.png) | Colors scale within each column. Compare annotated pressure and current in source units. The supported regimes are materially different. |
| [Scores](../../../reports/state_aware_baseline/plots/scores.png) | Histograms show the validation tail. Boxplots hide outlier markers and show elevated 000000 scores. |
| [Calibration](../../../reports/state_aware_baseline/plots/calibration.png) | The percentile curve flattens at the TP2 tie. The vertical line marks the primary cutoff. |
| [Point metrics](../../../reports/state_aware_baseline/plots/points.png) | ROC and PR show weak ranking. The matrix exposes 8,695 misses at row level. Sensitivity drops sharply as the percentile rises. |
| [Outcomes](../../../reports/state_aware_baseline/plots/outcomes.png) | Log-density histograms overlap below the primary threshold. Most pre-failure points are below it. |
| [Episodes](../../../reports/state_aware_baseline/plots/episodes.png) | The count drop shows persistence suppression. The two peak scores are similar despite very different active durations. |
| [F3 warning](../../../reports/state_aware_baseline/plots/warning.png) | Earlier spikes never persist. The final close-up links DV_pressure dominance with switching and no activation. |
| [Comparison](../../../reports/state_aware_baseline/plots/comparison.png) | Coverage stays fixed and burden falls. The missing lead-time bar denotes no detection, not zero seconds. |

## 16. Automated and manual checks

[Validation summary](../../../reports/state_aware_baseline/validation_test_summary.csv) records 26 detector tests and 12 evaluation regression tests, all passing with no skips. Both suites ran before calibration and on subsequent checkpoint replays. To run independently from the root:

```powershell
& "$HOME\anaconda3\python.exe" -B -m unittest discover -s tests -p test_state_aware.py -v
& "$HOME\anaconda3\python.exe" -B -m unittest discover -s tests -p test_evaluation.py -v
```

Detector cases cover both sensor orders, all 64 codes, leading zeros, invalid bits, deterministic encoding, hand-computed mean, population scale, signed scores, absolute maximum, dominant sensor, rare/unseen/invalid/near-zero fallback, bad analog and global inputs, time alignment, frozen arrays, prefix invariance, no label dependence, global equivalence, no mutation, exclusion and round-trip serialization. Evaluation cases cover horizon inequalities, gaps, segments, partition bounds, overlap, partial and zero coverage, classification, exposure clipping and double censoring. An additional executed synthetic continuity check placed an unscorable row inside a high run. Only the fourth subsequent ten-second sample activated despite alternating modes. A segment break prevented activation.

## 17. Temporal integrity

The reference is label-informed historical selection. Only training data enter local moment calculation. Validation state distributions were descriptive. The lookup arrays were frozen before scoring. A 4,096-row real validation prefix matched the corresponding full-run output, and synthetic checks removed labels and changed future availability. The model has no future-dependent rolling inputs. Validation calibration is retrospective, so performance is a development estimate. Matching switch values against coincident analog readings assumes synchronized equipment timestamps.

## 18. Serialization and artifact audit

[Configuration](../../../reports/state_aware_baseline/state_aware_configuration.json), state_parameters.csv and global_fallback.csv form the portable bundle. The CSVs use 17 significant digits and round-trip parsing. Full replay of 262,665 rows produced maximum absolute score error **0.0**, maximum signed-channel error **0.0**, and zero changes in dominant sensor, support, reference count, key, status, fallback flags, reasons, channel counts or threshold decisions. Numerical tolerances were absolute and relative 1e-12. See [serialization_validation.json](../../../reports/state_aware_baseline/serialization_validation.json).

The directory holds 27 CSVs, two JSONs and ten PNGs. Extra tables cover schema and bytes (projection_quality), overall and grouped distributions (score_distribution, scores_by_state, calibration_distribution), attribution (dominant_sensors, dominant_comparison), persistence and duration (persistence, duration_seconds), and mechanism checks (mode_diagnostics, threshold_ties). State counts, quality, fallback and coverage tables retain aggregate evidence. All CSV headers and operational shapes were checked, required columns verified separately, and ten PNGs passed image integrity checks. No observation-level predictions were written.

## 19. Resource use and checkpoint evidence

The train and validation projections occupied 51,988,434 and 16,285,362 bytes including indices. Only the 16 required columns were loaded from each split. Additional memory came from standardized scores, lookup gathers, tables, plots and imports. Measurements below are distinct cumulative harness runs from a fresh process. Times include prerequisite cells and repeated checks, not incremental phase costs.

| Phase | Steps | Seconds | Peak working set MiB | Observed gate |
|---|---|---:|---:|---|
| 1 | 1–4 | 3.88 | 360.66 | Counts, chronology, sample encoding, valid bits |
| 2 | 5–7 | 5.67 | 399.35 | Exact reference reconciliation and finite scales |
| 3 | 8–9 | 8.50 | 671.31 | 38 tests, real prefix and finite score checks |
| 4 | 10–13 | 9.57 | 664.78 | Point totals, calibration agreement, continuity, event accounting |
| 5 | 14–15 | 12.25 | 664.75 | Common observations and complete artifact replay |

The final timed validation calls took 0.1953 s for state inference including diagnostics and 0.0723 s for the global function, about 2.70 times as long. A prior training score call took 0.7195 s. These are single-run timings with different diagnostic overheads, not production latency estimates.

Anaconda Python 3.13.5, pandas 2.2.3, NumPy 2.1.3, Bottleneck 1.4.2, scikit-learn 1.6.1, PyArrow 19.0.0, Matplotlib 3.10.0 and psutil 7.2.2. No installation or dependency change. The combined historical file-content SHA-256 was unchanged at each checkpoint and final check: `9efbac41e2c5c02ae27705e2d76f924031352563bcbd7a3b825b642cd9e1b433`.

## 20. Interview questions

**Why can a 99th percentile yield fewer than 1% alarms?** A mass of identical scores can straddle the percentile. Strict comparison discards equality.

**Why can conditional normalization hide a fault?** A switch may react to degradation. Conditioning on that response can move the expected level toward the abnormal reading or increase the assumed spread.

**Why count elapsed time instead of samples?** Sampling is irregular. Four readings can represent different physical durations, and recording gaps must break a run.

**Why not report zero lead time for F3?** No activation exists from which to calculate a lead. Zero would imply an observed warning at onset.

**Why use a training-only reference but validation calibration?** Training defines expected behavior. Validation selects a fixed operating percentile without changing that reference. Reusing validation for assessment limits generalization claims.

**Why test a prefix?** Future rows must not alter earlier scores under fixed parameters. Passing the test is useful evidence but does not certify the source data.

## 21. Limitations

One documented event, uncertain log completeness, repeated measurements, different numeric fit precision, sparse segment representation, switch-related confounding and a discrete calibration mass all limit interpretation. Exposure coverage is relative to v2 eligible monitoring, not continuous calendar coverage. Some modes have too little validation evidence for stable estimates. Unseen-state fallback is conservative about availability, not guaranteed sensitivity. The existing notebook has a pre-existing missing cell ID at index 6. Validation on a copy emitted a warning, and historical cells were preserved.

## 22. Git scope

Branch `feature/state-aware-anomaly-detection`, starting HEAD `a199cf6`. Git diff for the tracked notebook shows 746 insertions and no deletions. Original cells 0–226 equal HEAD. New cells 227–256 comprise 15 Markdown/code pairs. The two new Python files total 262 lines. The new report and artifacts are untracked. Three earlier untracked audit reports were untouched. Git diff --check passed with a Windows line-ending advisory. No staging, commit or push.

## 23. Final assessment

The experiment is technically reproducible. Its operational trade-off is unacceptable as a reason to replace the global benchmark now. Keep both as comparison candidates. The loss of the only available warning carries more weight for maintenance planning than the reduction in unmatched notifications.

## 24. Recommended next steps

Review pressure normalization at the F3 transition, the concentration of ties in 000000 and the sparse segment support before designing any follow-up. Seek independent failure-log coverage and additional documented events. Keep test observations locked and compare later candidates under the same exposure and matching policy. Defer final selection until the planned Isolation Forest and PCA studies. Neither study nor Step 12 was implemented.
