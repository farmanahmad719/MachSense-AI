# MachSense AI — Step 12 · Isolation Forest

## 1. Executive summary

**Only the temporal forest generated a persistent warning for F3.** Its first matched episode began 12 h 52 min 18 s before onset, compared with 9 min 11 s for the global detector. It also produced **108 unmatched episodes** against 49 globally. On shared monitoring and the same normal point budget, the difference persisted at **86 versus 41**. The early match is a useful investigation target, not proof of a 13-hour physical precursor.

A and B reduced the episode burden but missed F3. Every forest had ROC area below 0.5 and average precision below the positive prevalence. The outcomes depend on documented-event coverage, with one eligible validation failure. No final detector was selected.

- [Primary comparison — available rows](../../../reports/isolation_forest/baseline_comparison.csv)
- [Matched budget — shared rows](../../../reports/isolation_forest/matched_alarm_budget_comparison.csv)
- [Complete results](../../../reports/isolation_forest/) · [Figures](../../../reports/isolation_forest/plots/)

## 2. Execution map

All 17 substeps completed sequentially. Each code cell follows a new explanatory Markdown cell. Indices are zero-based JSON positions.

| Step | Cell | Executed work |
|---|---:|---|
| 12.1 | 258 | Established scoring convention, paths and saved policy |
| 12.2 | 260 | Checked registry, schemas and causality evidence |
| 12.3 | 262 | Screened temporal columns, froze orders and audited projections |
| 12.4 | 264 | Verified normal populations and training medians |
| 12.5 | 266 | Estimated traversal cost, memory and headroom |
| 12.6 | 268 | Fitted three independent forests and diagrammed one tree |
| 12.7 | 270 | Scored both splits, preserved invalid timestamps |
| 12.8 | 272 | Ran synthetic suites and real prefixes |
| 12.9 | 274 | Computed six validation quantiles per forest |
| 12.10 | 276 | Replayed frozen statistical references and determined attainable budgets |
| 12.11 | 278 | Calculated point metrics, ranking and sensitivity |
| 12.12 | 280 | Reconstructed full and common persistent episodes |
| 12.13 | 282 | Evaluated events and checked historical benchmark parity |
| 12.14 | 284 | Ran bounded perturbations and investigated F3 and mode mix |
| 12.15 | 286 | Built separate primary and diagnostic comparisons |
| 12.16 | 288 | Serialized estimators, settings and provenance |
| 12.17 | 290 | Reloaded each forest, replayed all validation positions and reran tests |

## 3. Files and reproduction

[Notebook 05](../../../notebooks/05_anomaly_detection.ipynb) gained cells 257–290. [Detector module](../../../src/isolation_forest.py) implements schema checks, fit, inference, integer-budget search and trusted artifact loading. [Synthetic tests](../../../tests/test_isolation_forest.py) are separate from the notebook. Existing evaluation and state-aware code were reused unchanged.

From a clean kernel execute original cells **1, 3, 135, 165, 178**, then the Step 12 section. Cell 258 imports only the two prior point-metric definitions from cell 248 using the Python AST. It never executes the historical experiment body. The implementation used an isolated Python harness with noninteractive plotting and suppressed inline display. It executed the prerequisite and Step 12 code cells, not the entire notebook. Result interpretations were added to Markdown after measurement. No simulated cell outputs were inserted.

The three experiment directories are [A](../../../reports/isolation_forest/analog/), [B](../../../reports/isolation_forest/analog_digital/) and [C](../../../reports/isolation_forest/temporal/). [Comparison](../../../reports/isolation_forest/comparison/) contains the four combinations of rule and population plus point-only tables. [Diagnostics](../../../reports/isolation_forest/diagnostics/) contains separate episode and evaluation files, F3 windows, budgets and state counts. No large per-row predictions were saved.

## 4. Mathematical foundation

A random tree recursively selects a feature and a split between observed extremes. A sparse combination can be separated with fewer splits than a dense cluster, even if no individual reading has a large standardized residual. Forest training does not require failure labels. The overall historical reference selection is label-informed.

For a vector $x$ and tree subsample size $\psi$, let $h(x)$ equal the isolation depth plus an adjustment for observations sharing a terminal leaf. Average over trees. The original score is

$$s(x,\psi)=2^{-E[h(x)]/c(\psi)}.$$

The expected path length of an unsuccessful binary search is $c(1)=0$, $c(2)=1$ and $c(n)=2H_{n-1}-2(n-1)/n$ for $n>2$, where $H_k=\sum_{i=1}^k 1/i$. Inspection of the installed implementation confirmed that larger leaves use $\log(n-1)+\gamma$ in place of the exact harmonic sum. Here $\gamma$ is Euler's constant. A path equal to the normalizer gives 0.5. Shorter paths produce larger original scores. Rarity does not imply future failure.

Scikit-learn score_samples is lower for unusual observations. MachSense uses its negative. The library decision_function subtracts offset_ from score_samples and predict assigns +1 or −1. Neither determines operational decisions here. Statistical and forest scores do not have comparable units.

## 5. Controlled design

A is the primary controlled experiment against the same six raw channels. B adds switch position without changing the analog reference by explicit state. C adds historical dynamics. All three share the forest settings, primary quantile and timing. C changes both representation and reference eligibility. Comparisons on common rows address evaluation missingness but do not undo that fitting difference.

## 6. Exact ordered features

**A (6)** and the first six inputs to B and C are TP2, H1, DV_pressure, Reservoirs, Oil_temperature, Motor_current.

**B (12)** appends COMP, DV_eletric, Towers, MPG, LPS, Pressure_switch in this order. The six-bit key is used for diagnostics only.

**C (30)** appends these 24 columns in order.

```text
TP2_change_6
DV_pressure_change_6
Reservoirs_change_6
Oil_temperature_change_6
Motor_current_change_6
TP2_rolling_mean_1min
DV_pressure_rolling_mean_1min
H1_rolling_std_5min
DV_pressure_rolling_std_5min
Reservoirs_rolling_std_5min
Motor_current_rolling_std_5min
TP2_lag_6
DV_pressure_lag_6
Reservoirs_lag_6
Motor_current_lag_6
TP2_ema_deviation_30
DV_pressure_ema_deviation_30
Reservoirs_ema_deviation_30
Oil_temperature_ema_deviation_30
Motor_current_ema_deviation_30
TP2_median_deviation_5min
H1_median_deviation_5min
DV_pressure_median_deviation_5min
Motor_current_median_deviation_5min
```

## 7. Feature selection evidence

[Selection audit](../../../reports/isolation_forest/feature_selection_audit.csv). The shortlist intersected the baseline registry and train/validation schema metadata before value analysis. Short changes and lags reflect switching, trailing means give pressure context, five-minute spreads capture instability, EMA deviations represent drift and trailing median deviations measure displacement relative to a robust center. Six readings are not guaranteed to span exactly one minute. The six-period rate-of-change option was unavailable for these sensors in the final registry. No missing features were invented.

Thirty-one candidates passed the availability screen. The minimum normal-training finite fraction was 99.3022% versus a 95% floor. No candidate was constant. Greedy absolute Pearson correlation at 0.95 on 20,000 seed-42 six-channel normal training rows removed seven. H1 change, mean, lag and EMA residual duplicated corresponding TP2 information by this rule. Oil temperature lag correlated with its level. Reservoirs and oil median residuals correlated with their EMA residuals. Linear correlation does not eliminate all dependence. Feature CSVs were saved before validation value loading. No F3 metric informed the screen.

## 8. Data quality

838,521 train and 262,665 validation rows matched the manifest. The union projection included four metadata fields, 12 current readings and 24 retained histories. Only training read the seven additional candidates. Metadata were datetime64[ns] timestamp, int32 segment and two int8 labels. Model features were float32. Chronology was strictly ordered, timestamps unique and segments nondecreasing. One within-segment gap above 20 seconds appeared in training and none in validation. The constant active-failure label reflects upstream filtering. No model feature was constant. No infinite inputs or invalid switch readings were found.

The C projection had 87,984 missing feature cells in training and 27,023 in validation. These corresponded to 5,917 and 1,823 affected rows. Missing history is not zero activity. Each affected row remained in the timestamp stream as unscorable. A and B had complete inputs.

## 9. Normal training references

Both labels must equal zero. Require every model input finite and representable, plus exact zero or one for B switches. No timestamps, segments, identifiers or labels enter the estimator.

| Model | Total | Eligible | Excluded | Invalid inputs, all training | Reference % | Segments |
|---|---:|---:|---:|---:|---:|---:|
| A | 838521 | 824754 | 13767 | 0 | 98.3582 | 189 |
| B | 838521 | 824754 | 13767 | 0 | 98.3582 | 189 |
| C | 838521 | 818991 | 19530 | 5917 | 97.6709 | 164 |

Invalid inputs and positive labels can overlap. C lost 5,763 otherwise eligible training rows. Replacement medians were computed separately on the exact retained training matrix of each experiment.

## 10. Fitting methodology

Each estimator received its complete normal reference in fixed column order. Each tree sampled 1,024 from that population. The small correlation sample never replaced the fit population. No standardization or imputation was applied. Ideal positive affine transformations preserve uniform split geometry, while nonlinear transformations, near-equal float32 inputs and feature duplication can change partitions. Models were fitted sequentially and left frozen throughout scoring and diagnostics.

## 11. Hyperparameters

| Setting | Role and trade-off |
|---|---|
| n_estimators=200 | More independent paths stabilize scores at increased inference and storage cost |
| max_samples=1024 | Per-tree context with depth limit ceil(log2 1024)=10. Rare modes may be absent in individual trees |
| max_features=1.0 | Every feature available to each tree. Nodes still try random split features. Redundant columns receive more opportunities |
| contamination=auto | Library offset convention only. No physical failure frequency inferred |
| bootstrap=False | Sampling without replacement inside each tree |
| random_state=42 | Fixed randomization for repeatability, no seed search |
| n_jobs=2 | Limited fitting parallelism. No assumption of a twofold scoring speedup |

All three fitted exactly 200 trees and reported max_samples_ of 1,024. No grid search or tuning occurred.

## 12. Frozen score distributions

| Experiment / split | Scored | Unscored | Min | Mean | SD | Median | P90 | P95 | P99 | P99.9 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A train | 838521 | 0 | .3681 | .4328 | .0575 | .4134 | .5179 | .5610 | .6295 | .7281 | .7765 |
| A validation | 262665 | 0 | .3712 | .4469 | .0557 | .4253 | .5253 | .5427 | .6180 | .7304 | .7654 |
| B train | 838521 | 0 | .3624 | .4265 | .0628 | .4039 | .5169 | .5684 | .6554 | .7474 | .7857 |
| B validation | 262665 | 0 | .3641 | .4388 | .0638 | .4143 | .5131 | .5449 | .6701 | .7506 | .7843 |
| C train | 832604 | 5917 | .3279 | .3949 | .0712 | .3647 | .5231 | .5467 | .6021 | .6800 | .7503 |
| C validation | 260842 | 1823 | .3302 | .4129 | .0690 | .3859 | .5229 | .5447 | .5856 | .6913 | .7469 |

All computed scores were finite. The only nonfinite score slots were explicitly unscorable C rows. The median increased in validation for all three. All-row P99 need not equal the normal-only threshold.

## 13. Primary calibration

Only valid normal validation observations contributed. For $n$ sorted scores and quantile $q$, interpolate linearly at zero-based index $(n-1)q$. The primary rule is strictly greater than P99. Diagnostic quantiles do not select the primary cutoff.

| Percentile | A | B | C |
|---|---:|---:|---:|
| 90 | .525311 | .513128 | .522921 |
| 95 | .543228 | .546104 | .544677 |
| 97.5 | .572914 | .647039 | .560277 |
| **99** | **.6183851651498341** | **.6701177036599987** | **.5849131839654956** |
| 99.5 | .650855 | .702867 | .610042 |
| 99.9 | .731629 | .750831 | .692111 |

## 14. Ties and actual alarm rates

A and B each used 253,949 normal observations. C used 252,126. At P99 the tie counts were 0, 3,711 and 0. The normal rates were 1.000201%, 0.900575% and 1.000294%. All 3,711 B ties were in 000000. Another 897 rows of that state exceeded B's threshold. A had 18,515 ties at P90. B had 14,804 at P90, 897 at P99.5 and 3 at P99.9. C had none at the six candidate values. Finite-sample rounding explains small differences even without ties. Each threshold_candidates.csv includes actual minus nominal.

## 15. Matched-budget diagnostic

Use the intersection of finite validation rows across all five models. Of 260,842 common rows, 252,126 were normal. The original global threshold yielded 2,184 normal exceedances here, **0.866234%**, compared with 0.993900% before restricting coverage. The common cap is therefore 2,184. At each unique score $u$, compute $n-\#(A\le u)$. Choose the smallest observed cutoff whose count does not exceed the cap. This gives the largest attainable count under strict exceedance. Equal scores remain together. The original global cutoff is retained.

| Model | Diagnostic cutoff | Normal exceedances | Achieved % | Shortfall, rows | Episodes / matched | Unmatched/day |
|---|---:|---:|---:|---:|---:|---:|
| Global | 3.144339 | 2184 | .866234 | 0 | 42 / 1 | 1.34467 |
| State | 11.584868 | 467 | .185225 | 1717 | 1 / 0 | .03280 |
| A | .618741 | 2184 | .866234 | 0 | 16 / 0 | .52475 |
| B | .670118 | 1966 | .779769 | 218 | 12 / 0 | .39356 |
| C | .589775 | 2184 | .866234 | 0 | 92 / 6 | 2.82054 |

B and state each had 3,706 ties on shared normal rows. No tie was broken. C retained its 772.3-minute first lead and six matches, with 128 positive points and 86 unmatched episodes. The shared budget constrains points, not their timing. [Full coverage diagnostic](../../../reports/isolation_forest/comparison/budget_full.csv) yielded 50, 2, 26, 22 and 92 episodes respectively. These figures must not replace the primary reports.

## 16. Primary point performance

Target is failure_within_24h. All 8,716 positive rows survived into the common comparison. Prevalence was 3.3183% overall and 3.3415% on shared rows. Precision is TP/(TP+FP), recall TP/(TP+FN), specificity TN/(TN+FP), F1 2TP/(2TP+FP+FN) and balanced accuracy the average of recall and specificity. Undefined divisions stay missing. ROC area gives positive-negative ranking probability with half weight for ties. Average precision weights precision by increments in recall.

| Model | TP / FP | TN / FN | Precision % | Recall % | Specificity % | F1 | Balanced acc. | ROC-AUC | AP |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Global | 71 / 2524 | 251425 / 8645 | 2.7360 | .8146 | 99.0061 | .01255 | .49910 | .40515 | .02710 |
| State | 21 / 478 | 253471 / 8695 | 4.2084 | .2409 | 99.8118 | .00456 | .50026 | .45375 | .02815 |
| A | 57 / 2540 | 251409 / 8659 | 2.1948 | .6540 | 98.9998 | .01008 | .49827 | .34017 | .02337 |
| B | 10 / 2287 | 251662 / 8706 | .4354 | .1147 | 99.0994 | .00182 | .49607 | .34622 | .02328 |
| C | 142 / 2522 | 249604 / 8574 | 5.3303 | 1.6292 | 98.9997 | .02496 | .50314 | .38319 | .02790 |

The high specificity reflects the cutoff and class imbalance. C had the highest point precision and recall at the primary settings despite poor ranking over the entire score range. The diagnostic tables show recall at P90 of 4.55%, 5.22% and 9.46% respectively. These were not used for selection.

## 17. Alert persistence

A raw exceedance activates after at least 30 elapsed seconds without interruption. Equality, a lower score, an invalid row, a segment break or a gap above 20 seconds stops the run. A switch change alone does not. The implementation checked the entire active mask against independently tracked run-start timestamps.

| Forest | Raw | Persistent | Suppressed | Suppression % |
|---|---:|---:|---:|---:|
| A | 2597 | 1084 | 1513 | 58.26 |
| B | 2297 | 950 | 1347 | 58.64 |
| C | 2664 | 941 | 1723 | 64.68 |

## 18. Episode generation

Group consecutive active observations by episode ID. No group crossed a continuity block. IDs were unique in the summaries and activations ordered. Active duration equals last active time minus first activation, so one isolated active observation has duration zero.

| Forest | Episodes | Median active s | Maximum s | First activation | Last activation |
|---|---:|---:|---:|---|---|
| A | 26 | 159 | 2111 | Jun 1 14:59:49 | Jul 9 23:20:01 |
| B | 22 | 144 | 2677 | Jun 2 19:06:00 | Jul 9 23:20:01 |
| C | 114 | 30 | 1269 | Jun 1 14:51:04 | Jul 9 23:24:59 |

Per-episode tables include peak, mean, active count and switch composition. C produced fewer active rows than A but substantially shorter, more numerous episodes.

## 19. Failure matching

The unchanged [v2 evaluator](../../../src/evaluate.py) received the saved exclusive B = 2020-07-11 00:00:00, assumed G = 2020-07-10 23:59:56 and horizon H = 24 hours. Require $t+H<B$ and $t+H\le G$. Interval $(a,b]$ contributes $\max(0,\min(b,B-H,G-H)-a)$ seconds. The last prediction timestamp is not censored again. Assign blocks before removing unscorable rows so neither adjacent interval bridges them.

An episode starting in $[f-H,f)$ matches the earliest qualifying future onset $f$. Zero-coverage events are distinct from misses. Each forest had one documented event, one eligible partial window and zero zero-coverage events. F3 started June 5 at 10:00. Eligible coverage was 86,394 of 86,400 seconds (99.9931%). A and B each missed it. C matched it six times with leads of 46,338, 32,072, 30,278, 16,707, 9,432 and 551 seconds. These count as one detected event. The last activation coincided with the global warning.

## 20. Primary operational performance

| Model | Event recall | Lead | Episodes | Matched | Unmatched | Unevaluable | Episode precision | Exposure s | Unmatched/day |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Global | 1/1 | 551 s | 50 | 1 | 49 | 0 | 2.00% | 2652559 | 1.59604 |
| State | 0/1 | Undefined | 2 | 0 | 2 | 0 | 0% | 2652559 | .06514 |
| A | 0/1 | Undefined | 26 | 0 | 26 | 0 | 0% | 2652559 | .84688 |
| B | 0/1 | Undefined | 22 | 0 | 22 | 0 | 0% | 2652559 | .71659 |
| C | 1/1 | 46338 s | 114 | 6 | 108 | 0 | 5.2632% | 2634392 | 3.54207 |

Exposure divides by 86,400 to obtain 30.700914 days for the first four and 30.490648 for C. C scored 99.3060% of rows and retained 99.3151% of v2 exposure. Lost exposure was 18,167 seconds. All other models scored every row. Unmatched means no eligible documented match. No physical false-alarm classification follows.

## 21. Bounded sensitivity investigation

For observation $x$ replace feature $j$ by its own training median and compute $\Delta_j=A(x)-A(x_{j\leftarrow median})$. A positive difference means lower anomaly score after replacement. Negative means higher. Samples union the top 20, up to 35 evenly spaced activations, 30 warning points, five F3 peaks, matched activations and 35 seed-42 normal controls. Deduplication yielded **116 A, 111 B, 129 C**. Original scores were verified before perturbation. Tables include each row's sampling categories and mean absolute sensitivities by category.

- A's highest F3-window score at June 4 11:22:13 decreased by .10838 replacing DV_pressure and .02889 replacing TP2.
- B's peak at June 4 22:54:37 decreased by .06930 replacing DV_pressure and .04975 replacing Pressure_switch.
- C's first matched activation at June 4 21:07:42 lasted 40 active seconds, with five active observations across 101101 and 011001. Peak .64260 and mean .61852. Replacing the entire DV_pressure family reduced the activation score by .04038. Replacing the motor-current family increased it by .04055. The DV_pressure rolling mean alone reduced it by .01367.

These are local perturbations, not dominant sensors, physical causes or additive contributions. Interacting variables share information. Changing a bit can create an implausible state. A historical lag may contradict the current reading after replacement. Even grouped marginal medians need not form a realizable trajectory. No fitting decisions used these findings.

## 22. Comparison with the frozen statistical detectors

The historical model parameters, settings and point tables were read directly. The global and state-aware primary metrics re-computed on full rows matched saved point and operational values. The two historical thresholds remained frozen. The diagnostic comparison alone used a separately constrained budget. Global and state-aware scores have direct signed-channel explanations. The forest requires a separate local investigation. Inference scales approximately with trees times depth plus input preparation versus a six-channel reduction and optional state lookup.

[Primary shared rows](../../../reports/isolation_forest/comparison/primary_common.csv) yielded ROC areas .40637, .45502, .34137, .34748, .38319 and AP .02750, .02843, .02366, .02352, .02790 for global, state, A, B and C. No forest surpassed both statistical detectors on either ranking measure. On shared rows episode counts changed to 42, 1, 16, 12 and 114. Thus the original coverage difference mattered even though the F3 conclusions did not change.

## 23. Comparison across forests

The extra switches in B slightly increased ROC area over A, yet reduced warning exceedances from 57 to 10. Across Step 11's unsupported modes, A produced 1,198 of 2,597 raw alerts, B 1,190 of 2,297 and C 634 of 2,664. These modes comprised only 1,513 validation rows before exclusions. They contributed a majority for B but not for A or C. State 000000, a supported mode, added 897 B exceedances. The pattern is consistent with B allocating capacity to unusual modes rather than the final pressure deviation. It does not prove a particular switch concealed degradation.

C recorded 142 raw and 66 persistent warning rows. A and B recorded zero persistent warning rows. C's six matched episodes and many unmatched episodes demonstrate that better local temporal response does not guarantee a manageable alert load. At equal common normal exceedance counts, A generated 16 episodes, global 42 and C 92. Differences in clustering remain.

## 24. Figures and interpretation

Each plot uses its own labeled axes. Raw scores cannot be interpreted as comparable probabilities. Timing plots refer only to validation.

| Plot | What to inspect |
|---|---|
| [Tree](../../../reports/isolation_forest/plots/tree.png) | A's first root compares Motor_current near 3.039 A. Its 1,024 sampled rows split 615/409. Random regression target values are not risk estimates. |
| [Distributions](../../../reports/isolation_forest/plots/distributions.png) | Histograms and empirical CDFs show elevated validation medians. Switch boxplots show high medians in 111000, based on just three observations. Outlier symbols are hidden. |
| [Calibration](../../../reports/isolation_forest/plots/calibration.png) | The histogram marks P99. B's strict tail has a step at the cutoff and 3,711 ties. |
| [Ranking](../../../reports/isolation_forest/plots/ranking.png) | Five ROC and PR curves on shared observations. All AP values fall below the 3.3415% prevalence reference. |
| [Points](../../../reports/isolation_forest/plots/points.png) | Confusion matrices, class overlap and fixed threshold sensitivity show that true negatives dominate while most warning rows are missed. |
| [Persistence](../../../reports/isolation_forest/plots/persistence.png) | Raw-to-active counts, durations and calendar-day activations show C's fragmentation. Daily bars are not exposure-adjusted rates. |
| [F3 day](../../../reports/isolation_forest/plots/warning_1440.png) | Isolated high scores in A and B never activate. C first warns the previous evening. |
| [F3 last 30 min](../../../reports/isolation_forest/plots/warning_30.png) | 182 observations. A/B/C raw counts are 4/0/37 and persistent counts 0/0/27. Pressure and mode traces supply context. |
| [F3 last 10 min](../../../reports/isolation_forest/plots/warning_10.png) | 60 observations. C has 36 exceedances and 27 active rows. The activation 551 seconds before onset is visible within this window. |
| [Sensitivity](../../../reports/isolation_forest/plots/sensitivity.png) | A/B warning peaks and C first activation are distinct cases. Signed changes show which median swaps raise or lower the score locally. |
| [Operations](../../../reports/isolation_forest/plots/operations.png) | Full primary comparisons show C's longer lead, higher burden and slight coverage loss. Missing lead bars mean no detection. |
| [Budget](../../../reports/isolation_forest/plots/budget.png) | Common-population diagnostic. C retains early detection with 86 unmatched episodes. Ties leave B and state below budget. |
| [Discrimination](../../../reports/isolation_forest/plots/discrimination.png) | C gains primary point recall and F1 but ranks below the statistical models by ROC area. |
| [Cost](../../../reports/isolation_forest/plots/cost.png) | Statistical inference was faster on this machine. Historic fit times are unavailable. Forest file size depends on nodes, not just feature count. |

## 25. Executed tests

[Validation summary](../../../reports/isolation_forest/validation_test_summary.csv). Each gate passed **27 forest tests, 26 state-aware tests and 12 evaluation tests** with zero errors or failures. The same 65 tests were repeated after serialization. The synthetic forests use a fixed normal population, 32 trees and 64 samples per tree for test speed only.

Tests cover order, missing/extra/duplicate columns, invalid analog and digital inputs, NaN and infinity, normal-reference filtering, exclusion of targets, events and metadata, sign, separated-population median ranking, deterministic fit and score, frozen estimator hash, prefix and future invariance, label independence, index and timestamp alignment, input immutability, unscorable preservation, strict decisions, schema hash, serialization and tied budgets. Real-data checks are distinct from these tests.

```powershell
& "$HOME\anaconda3\python.exe" -B -m unittest discover -s tests -p test_isolation_forest.py
& "$HOME\anaconda3\python.exe" -B -m unittest discover -s tests -p test_evaluation.py
& "$HOME\anaconda3\python.exe" -B -m unittest discover -s tests -p test_state_aware.py
```

## 26. Causality, leakage and isolation

Static inspection of Notebook 04's rolling, change, EWM and robust auxiliary definitions and [prior temporal audit](../../../reports/final_temporal_causality_summary.csv) supported the selected families. Those historical feature-generation tests were not rerun. The new real-data test compared each forest's first 4,096 validation scores exactly to its full-score prefix. This checks scoring with frozen features, not the entire upstream pipeline.

Only training determined screening, medians and fitting. The validation schema was used to verify deployable columns. Normal validation labels informed calibration, so metrics are development results. Neither F3 nor diagnostics selected settings. No test observations, feature regeneration, full matrix loads, dataset changes or historical refits occurred.

## 27. Serialization and technical audit

Each [ignored local model](../../../models/isolation_forest/) has a JSON contract in its experiment folder, including feature order and hash, binary checksum, reference counts, version, actual estimator parameters, seed, thresholds, policy, training medians and dependencies. Load only locally trusted joblib files. A malicious pickle can execute code, and a checksum alone does not authenticate its source. Example from the repository root:

```python
from pathlib import Path
import json
from src import isolation_forest as iso

cfg = json.loads(Path("reports/isolation_forest/analog/model_configuration.json").read_text())
model = iso.load_trusted(Path(cfg["artifact"]), cfg)
out = iso.score(model, frame[iso.META + cfg["features"]], cfg["identifier"])
raw = iso.decisions(out.anomaly_score, cfg["threshold"])
```

C needs exactly the historical segment-aware feature logic and sufficient sensor history before this call. None of these files implements live streaming. Each reload used a fresh estimator in the same runtime. At absolute and relative tolerances of 1e-12, maximum absolute and relative errors were **0.0** for all three across all finite scores. All 262,665 aligned positions per model matched, including C's 1,823 missing statuses. No threshold decisions changed for P99, any diagnostic percentile or matched budget. Schema, timestamp, segment and model identifiers matched.

The initial metadata write stopped because the matched-budget tie count was a NumPy int64. It was converted to a native integer. An initial description called it a reference count. The count involved was the tie count. The full six-phase experiment was rerun without changing any settings or tolerances. No estimator parity check failed. The final [integrity manifest](../../../reports/isolation_forest/artifact_integrity_manifest.json) covers 197 files, including the three binaries. It excludes itself and the external harness log finalized after cell 290.

## 28. Actual timings and storage

| Detector | Fit s | Train score s | Validation score s | Reload + validation s | Parameter or joblib bytes |
|---|---:|---:|---:|---:|---:|
| Global | Unavailable | Unavailable | .072 | — | 512 |
| State | Unavailable | Unavailable | .198 | — | 25135 |
| A | 1.266 | 5.317 | 1.689 | 1.814 | 5780733 |
| B | 1.382 | 5.488 | 1.639 | 1.772 | 5092045 |
| C | 1.251 | 5.916 | 1.788 | 1.861 | 4661437 |

Timings are single-machine measurements, not latency guarantees. Statistical sizes count parameter CSVs, excluding code and metadata. Forest sizes are joblib bytes. C's cost excludes upstream temporal calculations. Training score time covers all valid training rows, not just the reference.

## 29. Memory and checkpoint evidence

[Final run](../../../reports/isolation_forest/phase_checkpoints.csv). Available memory at preflight was 2,667,216,896 bytes. Dense population payloads were 19,794,096, 39,588,192 and 98,278,920 bytes respectively. The depth-based upper estimate was 1,677,042,000 training path visits per model if every row traversed ten levels per tree. It is not a measured operation count.

| Phase | Seconds | Process peak MiB so far | Gate |
|---|---:|---:|---|
| Foundation | 3.159 | 608.96 | Registry, causality, chronology, normal counts |
| Development | 28.842 | 791.21 | Trees, score sign, finite outputs and coverage |
| Calibration | 2.465 | 791.21 | 65 tests, prefixes, independent cutoffs and budget |
| Evaluation | 10.143 | 791.21 | Persistence, exposure, matching and benchmark parity |
| Comparison | 2.670 | 802.84 | Bounded explanations, shared masks and separate rules |
| Serialization | 7.469 | 802.84 | Integrity, reload, 65 regression tests |

Peak working set is cumulative for the Python process, not system-wide RAM. Measurements exclude development pauses. The three historical directories shared an unchanged combined path-and-content SHA-256 at every phase: `3179894465cd0bb1b5bf721c509b5bdb4468748d7a0a4eb5e9f11d9dccabdefa`.

## 30. Runtime

Anaconda Python 3.13.5, scikit-learn 1.6.1, NumPy 2.1.3, pandas 2.2.3, joblib 1.4.2, PyArrow 19.0.0, Matplotlib 3.10.0, psutil 7.2.2 and Bottleneck 1.4.2. No package changes. See [environment](../../../reports/isolation_forest/environment_information.json).

## 31. Technical interview questions

1. **What does a short path indicate?** Few splits isolated the row from the tree's reference sample.
2. **Why use multiple trees?** Different random partitions reduce dependence on one arbitrary split.
3. **Why adjust the leaf depth?** Several samples may remain when tree growth stops.
4. **Why normalize by c(ψ)?** Typical search lengths depend on the sample size.
5. **Why reverse score_samples?** The project consistently treats larger scores as more unusual.
6. **Does contamination equal failure prevalence?** No. It governs the library offset.
7. **Why not call predict for alarms?** Its boundary need not match the declared operational percentile.
8. **Is this pipeline label-free?** Only the forest fit algorithm is unsupervised. Reference selection and calibration use labels.
9. **Why not standardize automatically?** Ideal positive affine scaling preserves uniformly sampled relative split positions.
10. **Why not encode the six bits as a number?** Numeric thresholds would impose an arbitrary ordering of machine modes.
11. **Can correlated inputs matter?** Repeated information gets extra opportunities for random splits.
12. **Why retain unscorable rows?** Dropping them first could bridge an outage and manufacture persistence.
13. **Why use seconds?** Sampling delays make a row count an unreliable duration.
14. **Why can P99 yield fewer than 1% positives?** Tied scores exactly at the cutoff are excluded.
15. **Why use integer budgets?** They preserve attainable tail counts without floating-point rate comparisons.
16. **Why recompute the global budget?** C excludes rows and changes the shared normal distribution.
17. **Why can two equal budgets produce different workloads?** Consecutive anomalies form episodes differently from isolated spikes.
18. **Why inspect AP?** Precision at increasing recall shows the yield under class imbalance.
19. **Why is a missed event's lead undefined?** There is no activation time to subtract from onset.
20. **Why are six matches not six detected failures?** All six refer to the same F3 onset.
21. **Why are perturbations not additive?** Changing a feature may send the observation down a different path that tests other features.
22. **Why verify a real prefix?** A future observation must not alter a frozen earlier score.
23. **Why store the ordered feature hash?** A dimension check alone misses permutations of equally sized schemas.
24. **Can the temporal joblib consume raw telemetry?** No. Its contract requires upstream causal history features.

## 32. Limitations and unresolved questions

One partially monitored failure cannot estimate event reliability. Consecutive warning rows are correlated. The recorded event list does not independently certify complete failure coverage through G. Validation reuse limits generalization. Missing history reduces segment representation. The long lead may be incidental under a high alert rate. A single seed gives no variance estimate. Available model comparisons do not include operator costs or streaming resource measurements. Historical cell 6 lacks an ID and nbformat issued its pre-existing warning during validation on a copy. It was left unchanged.

## 33. Git scope

Branch `feature/state-aware-anomaly-detection`, HEAD `981d66c`. The tracked diff adds 999 notebook lines without deletions. All 257 original cells equal HEAD. New files include the module, tests, this report and 196 report artifacts (173 CSVs, nine JSONs, 14 PNGs). The existing models/ ignore rule covers all three binaries. Four earlier untracked audit reports were preserved. Git diff --check passed with a Windows line-ending advisory. Nothing was staged, committed, pushed or deleted.

## 34. Final assessments

- **A — Deteriorated for early warning.** Fewer unmatched episodes came with lower ranking, lower recall and loss of the global F3 detection.
- **B — Deteriorated for early warning.** The switch representation reduced workload further but concentrated alarms in unusual modes and failed to warn. Slight ROC improvement over A did not translate to event utility.
- **C — Mixed performance.** Earlier warning, higher primary precision and recall, and the same earliest matched lead under the budget constraint. More than twice the global unmatched daily burden, weaker ROC ranking and incomplete exposure prevent a clear improvement.

These classifications describe this validation experiment only. They are not final model selection.

## 35. Recommended next actions

Review the six C episodes against maintenance records, especially the first activation, and investigate the repeated 000000 score mass using training telemetry. Establish an acceptable operator workload and obtain additional independent events before claiming useful warning performance. Keep the held-out partition locked. Preserve these frozen results for subsequent authorized studies. No PCA or Step 13 work was performed.
