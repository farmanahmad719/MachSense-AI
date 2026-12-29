# MachSense AI — Step 15 · Frozen held-out evaluation

29 December 2026 · MetroPT-3 · Formal research evaluation

## 1. Executive summary

**All three frozen detectors matched F4, the only documented and eligible test failure.** Only 70.60–70.96% of the warning window was monitored. IF-C activated earliest, 12 h 57 min 13 s ahead, but that activation lasted 29 seconds. Global activated 1 h 7 min 23 s ahead and generated the longest matched activity. PCA-C first activated 6 h 8 min 16 s ahead for one active reading.

| Primary available | First lead | Longest active span | Matched | Unmatched/day | Scoring coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Global | 4,043 s | 297 s | 9 | 0.7863 | 100% |
| IF-C | 46,633 s | 30 s | 56 | 2.6409 | 99.2391% |
| PCA-C | 22,096 s | 218 s | 12 | 1.5846 | 99.2391% |

No matched warning lasted five minutes. The first and longest episodes can differ. The outcomes support further investigation of the trade-off between response time and workload. **No winner was selected and no detector is production-ready.**

## 2. Explicit authorization

Training estimates parameters. Validation sets operating cutoffs and informed the three-model shortlist. Held-out evaluation measures transfer after those decisions freeze. Choosing a cutoff after seeing F4 would introduce selection bias because the same outcome would guide and judge the choice. Using future measurements as inputs would create temporal leakage. Notebooks 01 and 02 explored the full dataset, so historical exposure could have influenced hypotheses. The partition was held out from recorded fitting, threshold calibration and formal selection, yet complete historical independence cannot be claimed. The owner explicitly approved the frozen digest for Global, IF-C and PCA-C only. The [authorization record](reports/heldout_evaluation/authorization_record.json) was written before access. The UTC timestamp records runtime verification. The original protocol remains PENDING_HUMAN_APPROVAL by design.

## 3. Approved protocol digest

Raw and reserialized SHA-256 both equal `3d393f73ebd0c0bda7cbe3b601ab5c255514aba2f597036f9fe20698c5528c95`. The [JSON](reports/model_comparison/heldout_test_protocol.json) uses Python sorted keys, two-space indentation, ASCII escaping, finite values, one trailing LF and UTF-8. The parsed [Markdown](reports/model_comparison/heldout_test_protocol.md) matched the complete typed JSON record. [protocol_verification.json](reports/heldout_evaluation/protocol_verification.json)

## 4. All 20 substeps

The following map identifies the principal evidence for each completed substep. Cell numbers are zero-based. Each code cell follows its explanatory Markdown cell.

| Step | Work | Cells | Evidence |
| --- | --- | --- | --- |
| 15.1 | Authorization and evaluation design | 367–368 | [authorization_record.json](reports/heldout_evaluation/authorization_record.json) |
| 15.2 | Frozen inputs and numerical environment | 369–370 | [feature_schema_verification.csv](reports/heldout_evaluation/feature_schema_verification.csv) |
| 15.3 | Controlled projections | 371–372 | [dataset_access_log.csv](reports/heldout_evaluation/dataset_access_log.csv) |
| 15.4 | Quality and temporal integrity | 373–374 | [test_partition_metadata.json](reports/heldout_evaluation/test_partition_metadata.json) |
| 15.5 | Global score and explanations | 375–376 | [Global/frozen_reference.json](reports/heldout_evaluation/Global/frozen_reference.json) |
| 15.6 | Temporal Isolation Forest | 377–378 | [IF-C/frozen_reference.json](reports/heldout_evaluation/IF-C/frozen_reference.json) |
| 15.7 | PCA reconstruction | 379–380 | [PCA-C/frozen_reference.json](reports/heldout_evaluation/PCA-C/frozen_reference.json) |
| 15.8 | Available and common observations | 381–382 | [scoring_coverage.csv](reports/heldout_evaluation/scoring_coverage.csv) |
| 15.9 | Strict frozen decisions | 383–384 | [threshold_verification.csv](reports/heldout_evaluation/threshold_verification.csv) |
| 15.10 | Point metrics | 385–386 | [point_level_comparison.csv](reports/heldout_evaluation/point_level_comparison.csv) |
| 15.11 | Persistence and episodes | 387–388 | [persistence_comparison.csv](reports/heldout_evaluation/persistence_comparison.csv) |
| 15.12 | Documented event evaluation | 389–390 | [event_detection.csv](reports/heldout_evaluation/event_detection.csv) |
| 15.13 | Observable warning reliability | 391–392 | [warning_reliability_comparison.csv](reports/heldout_evaluation/warning_reliability_comparison.csv) |
| 15.14 | Workload and monitoring | 393–394 | [operational_comparison.csv](reports/heldout_evaluation/operational_comparison.csv) |
| 15.15 | Generalization | 395–396 | [generalization_summary.csv](reports/heldout_evaluation/generalization_summary.csv) |
| 15.16 | Diagnostic transfer | 397–398 | [diagnostic_threshold_comparison.csv](reports/heldout_evaluation/diagnostic_threshold_comparison.csv) |
| 15.17 | Candidate assessment | 399–400 | [candidate_assessment.csv](reports/heldout_evaluation/candidate_assessment.csv) |
| 15.18 | Synthetic tests and audit | 401–402 | [automated_test_summary.csv](reports/heldout_evaluation/automated_test_summary.csv) |
| 15.19 | Evidence preservation | 403–404 | [historical_integrity_verification.json](reports/heldout_evaluation/historical_integrity_verification.json) |
| 15.20 | Research conclusion | 405–406 | [research_conclusion.json](reports/heldout_evaluation/research_conclusion.json) |

## 5. Files created and modified

The [orchestration module](src/heldout_evaluation.py) implements the access gate, inference, evaluation, plots, audit and replay. The [synthetic tests](tests/test_heldout_evaluation.py) exercise the contract. The [notebook](notebooks/05_anomaly_detection.ipynb) adds 40 cells. The [evidence directory](reports/heldout_evaluation/) includes detector-specific exports, 29 plots, checkpoints and manifests. This report and the [interview supplement](CODEX_STEP_15_INTERVIEW_PREP.md) complete the documentation.

## 6. Notebook execution map

The isolated Anaconda harness executed Run.phase1, resumed that recorded gate before the first data read, and ran Run.phase2, phase3, phase4, comparable, figures, phase5 and phase6. It extracted only named function definitions from setup and approved helper cells. The historical fitting, calibration and export cells did not run. All 20 appended review cells ran in a separate namespace with display interception, producing 49 display calls. Outputs are intentionally external. Reopening the notebook does not launch inference. The original 367 cells matched Git. Validation on a copy flagged the historical missing ID at index 6.

## 7. Frozen artifact verification

Hash each file and the ordered JSON list of inputs before loading. Concatenate each helper cell’s source fragments exactly. The registered artifacts, five helpers and all 533 manifest entries matched. A reordered 30-column matrix could pass a shape check while sending pressure measurements into a different learned coordinate. The exact runtime also matters near a strict cutoff. A digest detects changes relative to a trusted reference. Pickle-based artifacts can execute code, so the harness uses only the registered local files with verified provenance. See [frozen_artifact_verification.csv](reports/heldout_evaluation/frozen_artifact_verification.csv) and [feature_schema_verification.csv](reports/heldout_evaluation/feature_schema_verification.csv). The Step 13 baseline deb9065 and Step 14 commit 0ba2798 resolved locally. Candidate configuration files and binary hashes passed again after scoring.

## 8. Controlled access audit

Run.load permits only the designated paths and column lists after the gate. Read timestamp, segment, frozen inputs and six switches for context. Read processed timestamps separately. Hash all three score streams before loading labels and event onsets. The four logged projections avoid the full feature matrix. The earlier schema inspection read metadata only. The first logged observation read began at 04:06:53 UTC after the first checkpoint at 04:05:37 UTC. Event metadata came from the historical event register, filtered to the test interval. The label projection repeated timestamp and segment keys for exact alignment. The log describes instrumented reads only. It cannot certify unrelated processes.

| timestamp | path | purpose | rows |
| --- | --- | --- | --- |
| 2026-12-29T04:06:53.403783+00:00 | data/model_ready/test.parquet | inference and state diagnostics | 364956 |
| 2026-12-29T04:06:53.745071+00:00 | data/processed/test.parquet | original processed endpoint | 372979 |
| 2026-12-29T04:06:57.459955+00:00 | data/model_ready/test.parquet | evaluation after score hashes | 364956 |
| 2026-12-29T04:06:57.501787+00:00 | reports/failure_events.csv | documented event metadata | 4 |

[Full precision evidence](reports/heldout_evaluation/dataset_access_log.csv)

## 9. Test partition metadata

The configured start is 11 July 2020 at midnight, the exclusive validation boundary. The first model-ready timestamp was 00:00:06. The last was 31 August 03:59:44. The original processed partition had 372,979 rows and ended 1 September 03:59:50. The 364,956 model-ready rows reconcile exactly to the historical target. Scoring coverage uses this smaller input population.

## 10. Test data quality

There were 358,771 negative and 6,185 positive 24-hour labels, with no active-failure rows in model-ready inputs. All six analog channels were complete. The six context switches were valid binary inputs. No required feature contained infinite values. Six-step changes had 540 missing values per channel. Five-minute rolling and median features lost 2,777 rows. Missingness was preserved. [test_data_quality.csv](reports/heldout_evaluation/test_data_quality.csv)

![Missingness and target counts](reports/heldout_evaluation/plots/quality.png)

## 11. Temporal integrity

Compare ordered unique model-ready timestamps with original processed timestamps. Set G to the assumed processed endpoint and B to its successor nanosecond. With H equal to 24 h, require t + H < B and t + H ≤ G. All 364,956 rows qualify. The median interval was 10 seconds with 91 gaps over 20 seconds. Missing temporal inputs stay missing. Upstream feature causality depends on Notebook 04 and the saved preparation records. Timestamps were unique, increasing and present in the processed source. Segment identifiers were nondecreasing across 92 segments. The longest gap was 88,833 seconds. The configured validation start was 1 June and test start was 11 July. This is a metadata check of chronological separation. We did not regenerate temporal features or reread training observations. See the [historical causality checks](reports/final_temporal_causality_summary.csv).

## 12. Global Z-score mathematics

For sensor j, zⱼ = (xⱼ − μⱼ)/σⱼ uses the training mean μ and positive standard deviation σ. The largest absolute z is the score. Its sign and sensor remain available for diagnosis. Float64 calculations scored all 364,956 rows. DV_pressure dominated the peak of the first F4 match. Missing required values would invalidate that row. In a synthetic reading the most extreme channel lies four training standard deviations from its mean. This distance has no direct interpretation as failure probability.

## 13. Global frozen results

Global used the original six ordered means and positive scales. The parameter table compared equal before and after scoring. The maximum score reached 21.780. All 193 true-positive rows and 2,541 false-positive rows refer to point labels. Operator workload is measured separately. [Signed deviations at episode peaks](reports/heldout_evaluation/global_signed_z.csv)

![Global sensor explanation](reports/heldout_evaluation/plots/z.png)

## 14. Isolation Forest mathematics

Short tree paths isolate unusual observations quickly. For sample size n, c(n) = 2Hₙ₋₁ − 2(n−1)/n uses the harmonic sum H. The theoretical score is 2 raised to −E[h(x)]/c(n), where E[h] averages path length across trees. We use negative score_samples from the frozen scikit-learn estimator, including its path corrections and approximations. Ordered float32 inputs gave 362,179 valid scores. The first matched span was 29 seconds. Hₙ₋₁ sums 1/i for i from 1 to n−1. The theoretical expression explains direction. The implementation uses the original fitted trees with no manual replacement of library calculations.

## 15. IF-C frozen results

The mean score was 0.41014 and the maximum 0.74149. IF-C produced 589 positive-label exceedances and 3,049 negative-label exceedances. Its 56 matched episodes show fragmented activation. The episode records preserve peak scores relative to cutoff, analog readings and switch transitions. No perturbation baseline was recomputed. Feature rankings for IF-C are unavailable from this run.

![Forest scores, cutoffs and activations](reports/heldout_evaluation/plots/IF-C_scores.png)

## 16. PCA reconstruction mathematics

Use the fixed scaler to standardize each input z. For orthonormal columns V and center m, project t = Vᵀ(z−m), reconstruct ẑ = m + Vt and take residual r = z−ẑ. SPE = Σrⱼ² and the score is SPE/30. Eleven components were retained. T² = Σtₗ²/λₗ measures retained-coordinate distance using eigenvalues λ. It stays diagnostic. Peak residual shares sum to 100% for positive SPE. Motor current rolling variation led the earliest matched peak. Each feature share is 100rⱼ²/SPE for positive SPE. The harness compared peak contribution sums with stored SPE using relative tolerance 1e−10 and absolute tolerance 1e−12. All scored rows satisfied SPE = 30 × MSE to relative tolerance 1e−12.

## 17. PCA-C frozen results

The reconstruction MSE averaged 0.05723 and reached 3.67385. Three of twelve matched episodes lasted a single active reading. The earliest peak highlighted Motor_current_rolling_std_5min. That feature describes variability. A causal diagnosis would require independent evidence. [pca_contributions.csv](reports/heldout_evaluation/pca_contributions.csv)

![First matched PCA peak and family shares](reports/heldout_evaluation/plots/residual.png)

## 18. Scoring coverage

For model m define Vₘ as positions with finite scores. Coverage is the size of Vₘ divided by 364,956. The common mask intersects the three sets and retains 362,179 positions, including 6,154 positive rows. The other 2,777 positions remain continuity breaks. Exposure uses connected seconds, so row coverage and warning-window coverage can differ sharply.

| model | total | valid | excluded | positive | negative | coverage | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Global | 364956 | 364956 | 0 | 6185 | 358771 | 1 | 3626155 |
| IF-C | 364956 | 362179 | 2777 | 6154 | 356025 | 0.992391 | 3598726 |
| PCA-C | 364956 | 362179 | 2777 | 6154 | 356025 | 0.992391 | 3598726 |

[Full precision evidence](reports/heldout_evaluation/scoring_coverage.csv)

## 19. Common-population construction

Both temporal validity masks coincide. The intersection removes 31 positive and 2,746 negative positions from Global. Global loses 19 unmatched episodes while keeping nine matches. This comparison conditions on temporal availability, which can hide periods when a simpler detector can operate. Historical shared observations required all eight models. Their finite counts and shared totals agree with the temporal validation population, but the current contract explicitly uses three.

| model | Matched_episodes | Unmatched_episodes | Evaluable_monitored_days | Unmatched_episodes_per_monitored_day |
| --- | --- | --- | --- | --- |
| Global | 9 | 14 | 41.6519 | 0.336119 |
| IF-C | 56 | 110 | 41.6519 | 2.64093 |
| PCA-C | 12 | 66 | 41.6519 | 1.58456 |

[Full precision evidence](reports/heldout_evaluation/operational_comparison.csv)

## 20. Frozen thresholds

For a finite score A, flag only A > τ using the full saved threshold τ. Represent an unavailable decision separately. Global had 30 exact primary ties, which contribute zero alerts. Its normal exceedance rate was 0.7083%. A percentile estimated on validation does not enforce the same rate under changed score distributions.

| model | primary | diagnostic |
| --- | --- | --- |
| Global | 3.1443386793426074 | 3.1443386793426074 |
| IF-C | 0.5849131839654956 | 0.5897753818143452 |
| PCA-C | 0.4072845704205488 | 0.4114262901790516 |

## 21. Ties and realized alarm rates

A tied score never qualifies. IF-C and PCA-C had zero exact primary ties on the test set. PCA-C previously had 14,951 ties on normal validation rows. A change in score mass can change the observed rate even with frozen calibration.

| model | finite | above | equal | below | normal_above | positive_above | normal_rate | overall_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Global | 364956 | 2734 | 30 | 362192 | 2541 | 193 | 0.00708251 | 0.00749131 |
| IF-C | 362179 | 3638 | 0 | 358541 | 3049 | 589 | 0.00856401 | 0.0100448 |
| PCA-C | 362179 | 3234 | 0 | 358945 | 2887 | 347 | 0.00810898 | 0.00892929 |

[Full precision evidence](reports/heldout_evaluation/threshold_verification.csv)

## 22. Point-level evaluation

A positive target denotes a documented failure within 24 hours. TP and FP are flagged positive and negative rows. FN and TN are their unflagged counterparts. Precision = TP/(TP+FP), recall = TP/(TP+FN), specificity = TN/(TN+FP), F1 = 2TP/(2TP+FP+FN). Balanced accuracy averages recall and specificity. Undefined denominators remain missing. PCA-C achieved AP 0.1131 at prevalence 0.0170. ROC area credits ties by half. AP sums precision weighted by recall increments. Prevalence equals (TP + FN) divided by scored rows. Compare AP to that fraction. Every primary AP exceeded prevalence on F4. All point metrics precede persistence.

| model | tp | fp | tn | fn | precision | recall | specificity | f1 | balanced_accuracy | roc_auc | average_precision | prevalence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Global | 193 | 2541 | 356230 | 5992 | 0.0705925 | 0.0312045 | 0.992917 | 0.0432784 | 0.512061 | 0.843019 | 0.0573692 | 0.0169472 |
| IF-C | 589 | 3049 | 352976 | 5565 | 0.161902 | 0.0957101 | 0.991436 | 0.120302 | 0.543573 | 0.865107 | 0.0982305 | 0.0169916 |
| PCA-C | 347 | 2887 | 353138 | 5807 | 0.107297 | 0.0563861 | 0.991891 | 0.0739242 | 0.524139 | 0.896346 | 0.113069 | 0.0169916 |

[Full precision evidence](reports/heldout_evaluation/point_level_comparison.csv)

![Ranking curves](reports/heldout_evaluation/plots/curves.png)

## 23. Alert persistence

Each uninterrupted exceedance qualifies when current time minus raw start reaches 30 seconds. A gap above 20 seconds, segment change, unavailable score or return to the cutoff resets the clock. A switch change alone does not. The frozen helpers count activation through last active sample. IF-C yielded 3,638 raw flags, 882 active readings and 166 episodes on available rows.

| model | raw | persistent | suppressed | suppression_pct | episodes |
| --- | --- | --- | --- | --- | --- |
| Global | 2734 | 1587 | 1147 | 41.9532 | 42 |
| IF-C | 3638 | 882 | 2756 | 75.7559 | 166 |
| PCA-C | 3234 | 1143 | 2091 | 64.6568 | 78 |

[Full precision evidence](reports/heldout_evaluation/persistence_comparison.csv)

## 24. Episode generation

For every episode the harness traced the active rows back to the uninterrupted raw start, verified the preceding sample had not yet qualified and checked that the full run stayed above cutoff within one continuity block. The last active reading bounds observed duration. The next sample is never assumed active. [episode_details.csv](reports/heldout_evaluation/episode_details.csv) includes raw and active durations, qualification times, peak and mean scores, transitions, six-row missingness context and peak sensor values.

## 25. Documented event eligibility

For adjacent connected times a and b, eligible seconds equal max(0, min(b,B−H,G−H)−a). Intersect those intervals with each event window [f−H,f), where f is onset. The unchanged evaluator assigns each evaluable activation to its earliest future eligible event at most once. F4 had partial coverage for all three models. Nine Global episodes matched one event. Missing lead stays undefined. The register supplied F4 on 15 July at 14:30:00. Exactly one event was eligible, zero had zero coverage and one had partial coverage. No alert was unevaluable. G is the assumed endpoint 2020-09-01 03:59:50. B is 2020-09-01 03:59:50.000000001. The strict boundary and inclusive coverage tests both passed for every input.

## 26. Warning-window coverage

Global covered 17 h 1 min 46 s of the expected 24 hours. The temporal population covered 16 h 56 min 39 s. Missing intervals cannot establish either normal operation or alarm absence. Counts of scorable rows alone obscure this limitation.

| model | Event | Expected_hours | Observed_hours | Unobserved_minutes | Coverage_pct | Coverage |
| --- | --- | --- | --- | --- | --- | --- |
| Global | F4 | 24 | 17.0294 | 418.233 | 70.956 | Partial |
| IF-C | F4 | 24 | 16.9442 | 423.35 | 70.6007 | Partial |
| PCA-C | F4 | 24 | 16.9442 | 423.35 | 70.6007 | Partial |

[Full precision evidence](reports/heldout_evaluation/warning_coverage.csv)

![Full F4 horizon](reports/heldout_evaluation/plots/F4_1440.png)

## 27. Event matching

Each activation receives at most one event ID. Several activations can map to F4. Event recall is detected eligible events divided by eligible events. All three values equal 1/1. Episode precision counts individual evaluable activations and ranges from 15.38% to 33.73% on available rows.

| model | Total_alert_episodes | Matched_episodes | Unmatched_episodes | Unevaluable_episodes | Episode_precision_pct |
| --- | --- | --- | --- | --- | --- |
| Global | 42 | 9 | 33 | 0 | 21.4286 |
| IF-C | 166 | 56 | 110 | 0 | 33.7349 |
| PCA-C | 78 | 12 | 66 | 0 | 15.3846 |

[Full precision evidence](reports/heldout_evaluation/operational_comparison.csv)

## 28. Early-warning lead

Global first activated at 13:22:37, IF-C at 01:32:47 and PCA-C at 08:21:44. Subtract each time from the 14:30 onset. The corresponding first active spans were 89, 29 and zero seconds. A single sample can qualify after an uninterrupted raw run and then immediately drop below cutoff. [matched_episode_details.csv](reports/heldout_evaluation/matched_episode_details.csv)

## 29. Sustained warning reliability

For each matched episode, lead is onset minus activation. Active span ends at the final active reading. For duration D, find the first actual active timestamp at or after activation plus D. Global’s earliest 60-second confirmation came 3,974 seconds before onset. IF-C had none. Nested duration bands describe observed activity retrospectively and leave the operating rule intact. For PCA-C, the first observable 60-second confirmation left 2,913 seconds. No model maintained 300 seconds. Single and short classes describe completed episodes and have no forward confirmation timestamp.

| model | band | count | earliest_lead_s | first_confirmation | confirmed_lead_s |
| --- | --- | --- | --- | --- | --- |
| Global | single | 1 | 1288 | — | — |
| Global | multi_under_30 | 0 | — | — | — |
| Global | 30 | 8 | 4043 | 2020-07-15 13:23:07 | 4013 |
| Global | 60 | 8 | 4043 | 2020-07-15 13:23:46 | 3974 |
| Global | 120 | 4 | 3052 | 2020-07-15 13:41:17 | 2923 |
| Global | 300 | 0 | — | — | — |
| IF-C | single | 10 | 23840 | — | — |
| IF-C | multi_under_30 | 35 | 46633 | — | — |
| IF-C | 30 | 11 | 44095 | 2020-07-15 02:15:35 | 44065 |
| IF-C | 60 | 0 | — | — | — |
| IF-C | 120 | 0 | — | — | — |
| IF-C | 300 | 0 | — | — | — |
| PCA-C | single | 3 | 22096 | — | — |
| PCA-C | multi_under_30 | 1 | 5996 | — | — |
| PCA-C | 30 | 8 | 5530 | 2020-07-15 12:58:20 | 5500 |
| PCA-C | 60 | 4 | 2973 | 2020-07-15 13:41:27 | 2913 |
| PCA-C | 120 | 2 | 1892 | 2020-07-15 14:00:36 | 1764 |
| PCA-C | 300 | 0 | — | — | — |

[Full precision evidence](reports/heldout_evaluation/warning_reliability_comparison.csv)

![Warning duration and lead](reports/heldout_evaluation/plots/reliability.png)

## 30. Operational workload

Divide eligible seconds by 86,400 to get monitored days. Divide unmatched episodes by that exposure. Episode precision is matches divided by matches plus unmatched episodes. Unevaluable episodes stay separate. IF-C generated 110 unmatched episodes in 41.6519 monitored days, about 2.641 per day. Sensor issues, operating changes or undocumented work could contribute. No workload threshold or cost model was supplied. The daily table counts activations on dates with observations. Dates lacking telemetry cannot be treated as fully observed alarm-free days.

| model | Evaluable_monitored_days | total_per_day | Unmatched_episodes_per_monitored_day | Monitoring_coverage_pct |
| --- | --- | --- | --- | --- |
| Global | 41.9694 | 1.00073 | 0.786287 | 100 |
| IF-C | 41.6519 | 3.98541 | 2.64093 | 99.2436 |
| PCA-C | 41.6519 | 1.87266 | 1.58456 | 99.2436 |

[Full precision evidence](reports/heldout_evaluation/operational_comparison.csv)

![Daily burden](reports/heldout_evaluation/plots/daily.png)

## 31. Validation versus test generalization

Within matching model and scenario keys subtract validation from test. For nonzero baseline v and new value u, relative change equals 100(u−v)/v. Fractions change by 100(u−v) percentage points. IF-C’s unmatched daily rate fell from 3.542 to 2.641 despite two additional unmatched episodes. Use aligned_validation_test_comparison.csv for common rows. Historical coverage denominators required harmonization. Global’s first lead rose from 551 to 4,043 s. IF-C changed from 46,338 to 46,633 s, yet its earliest match shrank from 40 to 29 s. PCA-C fell from 31,933 to 22,096 s. Validation covered almost the entire F3 window. The F4 window lost roughly seven hours. IF-C mean score changed from 0.41290 to 0.41014 and PCA-C from 0.08184 to 0.05723. The historical Global distribution summary was unavailable in the same format. Its observed normal exceedance fell from 0.9939% to 0.7083%.

| model | metric | validation | test | change | change_unit | relative_pct |
| --- | --- | --- | --- | --- | --- | --- |
| Global | Unmatched_episodes_per_monitored_day | 1.59604 | 0.786287 | -0.809756 | native | -50.7352 |
| Global | average_precision | 0.0271018 | 0.0573692 | 0.0302675 | native | 111.681 |
| Global | lead_seconds | 551 | 4043 | 3492 | native | 633.757 |
| Global | normal_exceedance | 0.009939 | 0.00708251 | -0.285649 | percentage points | -28.7402 |
| Global | roc_auc | 0.405153 | 0.843019 | 0.437866 | native | 108.074 |
| IF-C | Unmatched_episodes_per_monitored_day | 3.54207 | 2.64093 | -0.901135 | native | -25.4409 |
| IF-C | average_precision | 0.0278975 | 0.0982305 | 0.070333 | native | 252.112 |
| IF-C | lead_seconds | 46338 | 46633 | 295 | native | 0.636627 |
| IF-C | normal_exceedance | 0.0100029 | 0.00856401 | -0.143893 | percentage points | -14.3851 |
| IF-C | roc_auc | 0.383188 | 0.865107 | 0.481919 | native | 125.766 |
| PCA-C | Unmatched_episodes_per_monitored_day | 1.50866 | 1.58456 | 0.0759015 | native | 5.03105 |
| PCA-C | average_precision | 0.025507 | 0.113069 | 0.0875616 | native | 343.285 |
| PCA-C | lead_seconds | 31933 | 22096 | -9837 | native | -30.8051 |
| PCA-C | normal_exceedance | 0.00884478 | 0.00810898 | -0.0735803 | percentage points | -8.31906 |
| PCA-C | roc_auc | 0.397586 | 0.896346 | 0.49876 | native | 125.447 |

**Reporting correction.** Six common coverage rows in the initial export compare validation coverage conditional on the intersection against coverage over all test inputs. Use the [aligned comparison](reports/heldout_evaluation/aligned_validation_test_comparison.csv) instead. The validation fraction is 260,842/262,665 and test is 362,179/364,956. The [audit record](reports/heldout_evaluation/reporting_audit.json) preserves the issue and original read time. No scoring, event logic or thresholds changed.

## 32. Frozen diagnostic transfer

Reuse the validation-derived diagnostic cutoffs on both available and shared masks. Original validation caps constrained normal alarm counts. The held-out counts are observed consequences of fixed cutoffs. PCA-C lead declined from 22,096 to 5,996 seconds. IF-C’s available unmatched count fell from 110 to 86. Both outcomes remain in evidence. On the shared diagnostic population, Global exceeded its cutoff on 1,875 normal rows, IF-C on 2,621 and PCA-C on 2,808. Validation had 2,184 each. The original cap does not transfer as equal rates. Ranking metrics remain unchanged within a fixed population because scores are unchanged.

| model | scenario | normal_exceedance | raw | persistent | Matched_episodes | Unmatched_episodes | lead_seconds | longest_s | Unmatched_episodes_per_monitored_day |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Global | primary_full | 0.00708251 | 2734 | 1587 | 9 | 33 | 4043 | 297 | 0.786287 |
| IF-C | primary_full | 0.00856401 | 3638 | 882 | 56 | 110 | 46633 | 30 | 2.64093 |
| PCA-C | primary_full | 0.00810898 | 3234 | 1143 | 12 | 66 | 22096 | 218 | 1.58456 |
| Global | primary_common | 0.00526648 | 2065 | 1006 | 9 | 14 | 4043 | 297 | 0.336119 |
| IF-C | primary_common | 0.00856401 | 3638 | 882 | 56 | 110 | 46633 | 30 | 2.64093 |
| PCA-C | primary_common | 0.00810898 | 3234 | 1143 | 12 | 66 | 22096 | 218 | 1.58456 |
| Global | budget_common | 0.00526648 | 2065 | 1006 | 9 | 14 | 4043 | 297 | 0.336119 |
| IF-C | budget_common | 0.00736184 | 3087 | 753 | 42 | 86 | 46633 | 30 | 2.06473 |
| PCA-C | budget_common | 0.00788709 | 3128 | 1117 | 10 | 64 | 5996 | 218 | 1.53654 |
| Global | budget_full | 0.00708251 | 2734 | 1587 | 9 | 33 | 4043 | 297 | 0.786287 |
| IF-C | budget_full | 0.00736184 | 3087 | 753 | 42 | 86 | 46633 | 30 | 2.06473 |
| PCA-C | budget_full | 0.00788709 | 3128 | 1117 | 10 | 64 | 5996 | 218 | 1.53654 |

[Full precision evidence](reports/heldout_evaluation/diagnostic_threshold_comparison.csv)

![Primary and diagnostic comparison](reports/heldout_evaluation/plots/transfer.png)

## 33. Candidate-by-candidate assessment

Compare coverage, timing, duration, interpretability and review burden without fitting a new decision rule. Global generated the longest matched activity at 297 seconds. IF-C warned earliest. PCA-C gave the highest available ROC area at 0.8963. Those findings concern one partially observed event. The reference and challenger roles stay fixed.

- **Global, reference.** Complete scoring coverage and lowest normalized unmatched burden. Signed deviations make individual readings easy to inspect. Its earliest warning came considerably later than either challenger. Its point recall was 3.12%.
- **IF-C, challenger.** Earliest activation and 9.57% point recall. It generated the greatest review workload and no 60-second matches. The forest requires temporal preparation and had the slowest measured batch throughput.
- **PCA-C, challenger.** Highest AP, 5.64% point recall and four matches lasting at least a minute. Its isolated earliest activation and loss of diagnostic lead make conclusions sensitive to which timing measure matters. Residual shares support inspection without proving cause.

## 34. Graph inventory and interpretations

The 29 figures use bounded timeline displays and complete aggregate counts. The primary available population is the default unless panels identify other scenarios. Blank intervals indicate missing evidence. The axis units for DV_pressure follow the recorded source scale.

| Figure | Interpretation |
| --- | --- |
| [Recording coverage and interval distributions](reports/heldout_evaluation/plots/sampling.png) | Median 10 s. The 91 long gaps exclude time from exposure. |
| [Temporal inputs and evaluation labels](reports/heldout_evaluation/plots/quality.png) | Longer rolling features lose 2,777 rows. Positives occupy 1.69% of all rows. |
| [Scoring availability and missing positions](reports/heldout_evaluation/plots/availability.png) | Temporal availability equals the common mask. Available rows sampled for display. |
| [Global score distribution, timeline and activations](reports/heldout_evaluation/plots/Global_scores.png) | 30 ties remain below the strict decision boundary. |
| [IF-C score distribution, timeline and activations](reports/heldout_evaluation/plots/IF-C_scores.png) | 166 episodes follow 3,638 crossings. |
| [PCA-C score distribution, timeline and activations](reports/heldout_evaluation/plots/PCA-C_scores.png) | 78 episodes follow 3,234 crossings. |
| [Global sensor deviations](reports/heldout_evaluation/plots/z.png) | DV_pressure dominates the first matched peak. Attribution does not identify cause. |
| [PCA-C first matched peak](reports/heldout_evaluation/plots/residual.png) | Motor current rolling variation contributes the largest squared residual. |
| [PCA-C subspace and residual diagnostics](reports/heldout_evaluation/plots/spe.png) | Every 50th row. Only SPE divided by 30 drives alerts. |
| [ROC and precision–recall curves](reports/heldout_evaluation/plots/curves.png) | All AP values exceed prevalence. No operating point selected from curves. |
| [Point classification counts](reports/heldout_evaluation/plots/confusion.png) | Negative rows dominate every scenario. Shading uses log counts. |
| [Point metrics and prevalence](reports/heldout_evaluation/plots/rates.png) | Low point recall coexists with event detection. |
| [Readings and episodes](reports/heldout_evaluation/plots/persistence.png) | IF-C suppresses the greatest share of raw readings. |
| [Episodes per monitored day](reports/heldout_evaluation/plots/workload.png) | Global generated the lowest review workload. |
| [Episode counts](reports/heldout_evaluation/plots/matches.png) | 56 IF-C matches refer to one event. |
| [Coverage (%)](reports/heldout_evaluation/plots/coverage.png) | Row availability exceeds 99%, yet only about 71% of F4 was monitored. |
| [Duration, lead and exposure](reports/heldout_evaluation/plots/reliability.png) | IF-C warns first but no matched episode lasts beyond 30 s. |
| [Daily activations](reports/heldout_evaluation/plots/daily.png) | Matches cluster on F4. Blank dates may lack exposure. |
| [F4  /  Final 1440 minutes](reports/heldout_evaluation/plots/F4_1440.png) | Dots show observed rows only. Dashed cutoffs alone do not establish persistence. |
| [F4  /  Final 60 minutes](reports/heldout_evaluation/plots/F4_60.png) | Dots show observed rows only. Dashed cutoffs alone do not establish persistence. |
| [F4  /  Final 30 minutes](reports/heldout_evaluation/plots/F4_30.png) | Dots show observed rows only. Dashed cutoffs alone do not establish persistence. |
| [F4  /  Final 10 minutes](reports/heldout_evaluation/plots/F4_10.png) | Dots show observed rows only. Dashed cutoffs alone do not establish persistence. |
| [Threshold ties and strict crossings](reports/heldout_evaluation/plots/ties.png) | Global alone has exact ties on available rows. |
| [Diagnostic cutoffs and operational transfer](reports/heldout_evaluation/plots/transfer.png) | All detect F4. PCA-C lead falls to 5,996 s under its diagnostic cutoff. |
| [Validation to test](reports/heldout_evaluation/plots/shift.png) | Normal exceedance fell for all three. PCA-C unmatched rate rose slightly. |
| [Lead and ranking across periods](reports/heldout_evaluation/plots/lead.png) | PCA-C lost lead while ranking improved. Each period has a different event. |
| [Test point metrics and absolute changes](reports/heldout_evaluation/plots/heatmap.png) | ROC areas improved substantially. Correlated points limit inference. |
| [Temporal score distributions](reports/heldout_evaluation/plots/distributions.png) | PCA-C mean fell more than its median. No test cutoff estimated. |
| [Workload, lead and suppression](reports/heldout_evaluation/plots/tradeoff.png) | IF-C combines the earliest activation with the highest daily burden. |

## 35. Automated test results

Use synthetic clocks and labels to isolate threshold equality, continuity, boundary inclusion and event matching. Review calls in the orchestration module and verify all historical hashes again. The original 146 tests and 47 new cases passed. A static review cannot monitor arbitrary activity outside this process. Discovery ran under Anaconda Python with bytecode writes disabled. Two historical placeholders contain no tests. No failures, errors or skips occurred.

| suite | executed | failures | errors | skips |
| --- | --- | --- | --- | --- |
| test_evaluation | 12 | 0 | 0 | 0 |
| test_heldout_evaluation | 47 | 0 | 0 | 0 |
| test_isolation_forest | 27 | 0 | 0 | 0 |
| test_model_comparison | 36 | 0 | 0 | 0 |
| test_pca_detector | 45 | 0 | 0 | 0 |
| test_prediction | 0 | 0 | 0 | 0 |
| test_preprocessing | 0 | 0 | 0 | 0 |
| test_state_aware | 26 | 0 | 0 | 0 |

[Full precision evidence](reports/heldout_evaluation/automated_test_summary.csv)

## 36. Historical integrity

Store one record per detector and scenario, detailed episode evidence, deterministic score and decision digests and plot references. Write IEEE float64 scores in original order and encode missing decisions as −1. Hash the resulting bytes. Separate replay directories protect the original run. The reporting audit explains the preserved first coverage export. Scores are chronological little-endian float64 with NumPy NaN at unavailable positions. Decisions are signed int8 with 0, 1 and −1. SHA-256 covers the contiguous bytes. Every phase checks historical manifests and helper identities. The phase 5 manifest covers 109 files. The final manifest excludes itself and the separately finalized checkpoint log. final_checksums.json records both digests and the document hashes. The audit inspected AST call names and manually reviewed projected reads and outputs. It cannot establish file provenance outside the trusted local project.

## 37. Numerical environment

The recorded versions exactly matched the approved numerical environment. All inference used original library implementations. Reporting rounds some table displays. CSV exports retain 17 significant digits and use NA for undefined values.

| Package | Version |
| --- | --- |
| bottleneck | 1.4.2 |
| joblib | 1.4.2 |
| matplotlib | 3.10.0 |
| numpy | 2.1.3 |
| pandas | 2.2.3 |
| psutil | 7.2.2 |
| pyarrow | 19.0.0 |
| python | 3.13.5 |
| scikit-learn | 1.6.1 |
| scipy | 1.15.3 |

## 38. Runtime and memory

Inference timings exclude model loading and evaluation. Rows per second uses valid rows. Global includes sensor diagnostics, PCA includes T². Process peak working set reached 503,144,448 bytes through phase 5, about 480 MiB. Phase 5 elapsed time includes an interactive interval. Phase 6 measures final verification, excluding writing time. See the [phase log](reports/heldout_evaluation/phase_checkpoints.csv).

| model | projection_load_seconds | score_seconds | valid | rows_per_second | artifact_bytes |
| --- | --- | --- | --- | --- | --- |
| Global | 0.0161562 | 0.153275 | 364956 | 2.38105e+06 | 512 |
| IF-C | 0.100296 | 2.57047 | 362179 | 140900 | 4661437 |
| PCA-C | 0.0713159 | 0.471073 | 362179 | 768838 | 25890 |

[Full precision evidence](reports/heldout_evaluation/computational_metrics.csv)

## 39. Reproducibility

From the project root use the recorded Anaconda environment. Keep the original Git commits, trusted artifacts, processed metadata and model-ready files available. The first command runs synthetic tests. The second checks the immutable inputs without loading observations.

```powershell
& "$HOME/anaconda3/python.exe" -B -m unittest discover -s tests
& "$HOME/anaconda3/python.exe" -B -c "from src.heldout_evaluation import audit; audit()"
```

For an explicitly justified replay of this same contract, call `replay(reason)` from src.heldout_evaluation with the actual reason. It creates a timestamped directory in reports/heldout_replays and preserves the source run. Compare score digests, decisions, event identities, thresholds and exposure. Timings and UTC values vary. Do not rerun training or calibration cells. A new scientific question requires separate evaluation evidence.

## 40. Historical EDA exposure

Notebooks 01 and 02 previously explored the entire raw dataset, including failure behavior. Later-period observations may have influenced hypotheses and feature design. The registered fits use training references and the cutoffs and shortlist use validation. This formal test is distinct from the earlier exploration. Claims that the test period was historically unseen would be incorrect.

## 41. Production readiness

All three detectors matched F4, with roughly 71% of its window monitored. No matched alert remained active for 300 seconds. The evidence supports further investigation of timing and workload. It cannot establish reliable population recall, a unique winner or safe deployment. A future test-informed development cycle needs fresh independent evaluation evidence. Streaming deployment also requires end-to-end response measurements, feature parity across gaps and approved escalation procedures. Batch throughput cannot substitute for online latency.

## 42. Known limitations

One observed hit out of one eligible event cannot estimate stable recall. A future miss would likewise leave substantial uncertainty. Point labels overlap in time and are statistically dependent. The assumed maintenance endpoint cannot verify completeness. Unmatched activations could reflect normal operating changes, sensor issues, unrecorded work or disturbances. No physical causes are assigned.

## 43. Unresolved issues

The meaning of isolated activations, costs of unnecessary reviews and required intervention time remain unknown. The historical notebook ID warning persists. No additional IF feature perturbations or upstream transformations were run. Historical Global score distribution statistics were unavailable in the temporal summary format. The phase log and audit apply only to this evaluation harness.

## 44. Git status and change summary

Branch feature/state-aware-anomaly-detection at 0ba27987d794e47427336f61821c5281b8e09357 was two commits ahead of the recorded origin branch. Step 15 appended the notebook and added the harness, tests, evidence and two documents. The modified Step 14 report and earlier untracked audit and reports predate this work. No staging, commit, push or merge occurred.

## 45. Recommended next steps

Review the recorded F4 matches with maintenance staff, including overlapping operating transitions. Verify log coverage and agree on actionable warning duration and tolerable workload. Preserve this evaluation as completed evidence. Any future development informed by F4 should use independent evidence for confirmation. No Step 16 work was started.
