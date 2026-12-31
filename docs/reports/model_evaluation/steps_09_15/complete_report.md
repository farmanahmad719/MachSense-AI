# MachSense AI · Notebook 07 model evaluation

## Executive summary

Three primary anomaly detectors warned of F3. Across 48 paired forecasts, zero detected F2 and 31 detected F3. No pair transferred detection to both events. The clearest operational limitation is visible in RF-U-F2-24h-A. It led F3 by nearly 22 hours, yet its longest continuous warning lasted 49 seconds and it generated about 40 unmatched episodes per monitored day. The evidence supports reproducible offline comparison. Maintenance reporting, independent validation, actionability and deployment remain unresolved.

## Design and first eight steps

1. [Scope](../steps_01_08/01_scope.md). The 237 registered records separate deviation detection, forecast development, historical aggregate context and feasibility. Model files enter byte checks only.
2. [Populations](../steps_01_08/02_populations.md). A positive onset lies in (t,t+H]. A known negative requires t+H before the partition end and within reporting coverage. The sensor endpoint is a proxy. On F2 at 1 h, 209,820 of 210,138 eligible rows remain on common support. At 24 h, F2 warning coverage reaches only 85.412%. The [population plots](../../../../reports/model_evaluation/steps_01_08/v1/plots/02_population.png) show why row availability cannot substitute for warning coverage.
3. [References](../steps_01_08/03_baselines.md). A constant ranking ties every pair, yielding AUC 0.5 with two classes and AP equal to local prevalence. Always-negative decisions can look accurate while missing every event.
4. [Anomaly methods](../steps_01_08/04_anomaly.md). Global and state-conditioned Z scores, three Isolation Forests and three PCA residual detectors retain historical calibration. Common validation support is 260,842 of 262,665 rows. Global, IF-C and PCA-C matched F3.
5. [Forecasts](../steps_01_08/05_supervised.md). Three families × four horizons × two feature sets × two weights × two folds yield 96 configurations on each support. A is raw and B temporal. U and B denote unweighted and balanced in the weight field. Scores are uncalibrated. Only 24 of 96 rankings exceeded prevalence on each support.
6. [Point metrics](../steps_01_08/06_points.md). Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN), balanced accuracy = (recall + specificity)/2. AP sums precision times increments in recall at tied score groups. ROC-AUC credits half of positive-negative ties. Preserve missing denominators. The [confusion panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/06_confusion.png) precede persistence.
7. [Event evaluation](../steps_01_08/07_events.md). Credit each covered event at most once. An activation can count as one matched episode even if an earlier episode already warned of that event.
8. [Timing](../steps_01_08/08_warnings.md). Activate after 30 continuous seconds of strict exceedance. A gap over 20 seconds, segment break, unavailable input or non-exceedance interrupts continuity. Lead equals onset minus first matched activation. The [timing panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/08_timing.png) distinguish early qualification from sustained warning.

## Results and methods for Steps 9–15

## [9 · Alert workload and observed warning](09_workload.md)

The 224 development rows keep four anomaly scenarios and both forecast supports separate. Published F4 summaries remain historical context in the original bundle. The count identity is total = matched + unmatched + unevaluable. Only the first two enter precision. Each covered onset contributes at most one detection. An unmatched alert lacks a documented match. Incomplete logs prevent adjudicating it as a physical false alarm.

For eligible seconds S, exposure D = S/86,400. With M matched and U unmatched episodes, precision = M/(M+U) and workload W = U/D. Event recall divides detected by covered onsets. Undefined ratios stay blank. Exposure excludes gaps and unusable intervals. Warning duration sums observed spans after qualification, clipped to the warning window. Longest duration takes the maximum uninterrupted span. A singleton can detect an event with zero measured span.

| Native F3 case | Matched | Unmatched/day | Lead min | Longest s |
|---|---:|---:|---:|---:|
| Global | 1 | 1.596 | 9.18 | 545 |
| State | 0 | 0.065 | — | 0 |
| IF-C | 6 | 3.542 | 772.30 | 258 |
| PCA-C | 3 | 1.509 | 532.22 | 89 |
| RF-U-F2-24h-A | 25 | 40.097 | 1,306.75 | 49 |

The forecast row serves a different objective. Its 1,231 unmatched episodes in 30.701 days imply 40.10, 200.48 or 400.97 review minutes/day at 1, 5 or 10 minutes each. These scenarios omit matched reviews and response travel. None represents observed cost or a capacity limit. RF-B-F1-1h-A had zero unmatched workload and missed F2.

[Workload panels](../../../../reports/model_evaluation/steps_09_15/v1/plots/09_workload.png) show how repeated episodes accumulate against one onset. [Counts and exposure](../../../../reports/model_evaluation/steps_09_15/v1/operational_workload.csv) reconcile against [review scenarios](../../../../reports/model_evaluation/steps_09_15/v1/maintenance_burden_scenarios.csv).

## [10 · Transfer across chronological folds](10_transfer.md)

Fold 1 uses F1 history through April 30, 2020 and evaluates F2 from May 1 to June 1. Fold 2 includes F1 and F2 through May 31 and evaluates F3 from June 1 to July 11. Right endpoints are exclusive. The F2 token in RF-U-F2-1h-B denotes training fold 2. Its evaluation event is F3.

Within each support, pair on algorithm, horizon, feature set, weighting and corresponding population definition. Actual dates and observations change. Each difference equals fold 2 minus fold 1. Local prevalence π = scored positives / scored rows. Lift = AP − π and ratio = AP/π when π > 0. Missing either detection makes a lead difference undefined. All lead differences are missing.

| Common horizon (h) | Mean F2 lift | Mean F3 lift | F3 hits / 12 |
|---:|---:|---:|---:|
| 1 | −0.000121 | 0.020254 | 7 |
| 6 | −0.000605 | 0.000013 | 8 |
| 12 | −0.001335 | −0.004616 | 6 |
| 24 | −0.013569 | −0.005008 | 10 |

F2 had zero hits. On common support mean workload rose by 18.093 episodes/day across matched pairs. Native prevalence ranged from 0.173% to 3.675% for F2 and 0.135% to 3.323% for F3. RF-U-F2-1h-B had 1.00% training-normal exceedance versus 9.59% evaluation-normal exceedance. The [earlier timing analysis](../steps_01_08/08_warnings.md) attributes 93.56% of RF-U-F2-1h-A AP to the final 60 positive rows.

Extra training history, warm-up losses, changed prevalence and a different event co-occur. Concentration near onset is compatible with a localized signature. Operating regime, recovery contamination and causal drift remain unverified. The [48 pairs](../../../../reports/model_evaluation/steps_09_15/v1/transfer_stability.csv) reuse just two evaluation events. [Detailed differences](../../../../reports/model_evaluation/steps_09_15/v1/generalization_comparison.csv) include ranking, point, event, exposure and timing fields. The [transfer panels](../../../../reports/model_evaluation/steps_09_15/v1/plots/10_transfer.png) show the short-horizon gain and closely overlapping workload changes.

## [11 · Sensitivity of frozen decisions](11_robustness.md)

[Availability comparisons](../../../../reports/model_evaluation/steps_09_15/v1/robustness_analysis.csv) subtract native values from common values within each ID and policy. Coverage = scored eligible / eligible and loss = 1 − coverage. Temporal B requires seven consecutive observations. A segment change, gap over 20 seconds or unavailable history interrupts readiness. Removing rows can shorten exposure, split a qualifying run or remove a positive and change its rank. Forecast episode changes ranged from −8 to 0 and lift changes from −0.000021 to +0.000224. Similar AP can conceal a different burden.

[Score diagnostics](../../../../reports/model_evaluation/steps_09_15/v1/score_tie_analysis.csv) separate native forecast scores from anomaly validation normals. For forecasts, rate and ref_equal describe the training-normal reference, ties counts evaluation equality, normal_rate describes evaluation negatives and evaluation_rate covers all scored rows. Anomaly primary calibration uses validation normals, so normal_rate also describes that population. Separate unavailable training fields remain empty. The [frozen anomaly matrix](../../../../reports/model_evaluation/steps_09_15/v1/anomaly_decision_matrix.csv) retains every other scenario.

Strict score > threshold excludes equality. RF-B-F1-1h-B had 23 distinct scores. Its mode held 363 positives and 209,399 negatives, 99.9724% of scores. There were 628,927 reference equalities. Exceedance fell from 0.833% on reference normals to 0.0277% on evaluation negatives. PCA-C had 14,951 normal equalities. A modal group and an equality group need not coincide.

The [recorded budget comparison](../../../../reports/model_evaluation/steps_09_15/v1/alarm_budget.csv) reduced IF-C native workload from 3.542 to 2.821 and PCA-C by 0.033 per day. Equalizing reference point rates cannot fix run clustering, exposure, tie mass or future event overlap. [Budget plot](../../../../reports/model_evaluation/steps_09_15/v1/plots/11_budget.png).

[Paired contrasts](../../../../reports/model_evaluation/steps_09_15/v1/sensitivity.csv) use right minus left. On common support, mean lift / workload changes were +0.000431 / +0.899 for temporal minus raw, +0.004789 / −0.414 for unweighted minus balanced, +0.005676 / +11.562 for RF minus LR, +0.000575 / +12.348 for XGB minus LR and −0.005101 / +0.786 for XGB minus RF. Each contrast holds the other coordinates fixed. Means pool heterogeneous horizons for description only. Native feature contrasts also change support. [Sensitivity panels](../../../../reports/model_evaluation/steps_09_15/v1/plots/11_sensitivity.png) show tie concentration and small support shifts. Synthetic missingness, gap, segment and duration checks establish arithmetic and reset behavior only. No sensor stress experiment was run.

## [12 · Historical computation and engineering constraints](12_efficiency.md)

[Measurements](../../../../reports/model_evaluation/steps_09_15/v1/computational_efficiency.csv) preserve four contexts. The anomaly comparison uses 32,768 common rows with projection separately timed. The [final anomaly interface](../../../../reports/model_evaluation/steps_09_15/v1/anomaly_interface.csv) covers three models, individual calls and 32/256/2,048-row batches on Windows, Intel family 6 model 191, 24 logical processors. Forecast ranking uses each native scored batch. The frozen Python 3.13.5 Windows interface uses a 36-row fixture. Its rows_per_s counts inputs, available_per_s counts ready outputs. Do not infer identical hardware for runs lacking CPU metadata. [Environment records](../../../../reports/model_evaluation/steps_09_15/v1/benchmark_comparability.json).

For N scored rows in t seconds, throughput = N/t and batch_mean_ms = 1,000t/N. Forecast batch_mean_ms refers to ranking, warm_batch_ms to the fixture. Relative runtime and size divide by Global in the same anomaly comparison. Global processed 3.414 million rows/s and IF-C 0.164 million. Global has no historical fit measurement. Global, IF-C and PCA-C single-call medians were 2.179, 9.639 and 3.025 ms. Peak process and working-set bytes include runtime overhead.

| Forecast family | Median fit s | Median artifact bytes | Median warm ms | Median input rows/s |
|---|---:|---:|---:|---:|
| LR | 0.502 | 2,702 | 4.120 | 5,217 |
| RF | 18.922 | 2,572,313 | 39.451 | 849 |
| XGB | 2.028 | 201,475.5 | 4.254 | 4,698 |

These are family summaries over 32 configurations each. [Efficiency panels](../../../../reports/model_evaluation/steps_09_15/v1/plots/12_efficiency.png) restrict the workload overlay to fold 2, 24 h, common support. Bytes use a logarithmic scale. [Common anomaly throughput](../../../../reports/model_evaluation/steps_09_15/v1/plots/11_budget.png) uses a different interface.

### Prediction cost per ready vector

For d channels, Global scans standardized deviations in O(d). State adds a switch-key lookup and fallback before O(d) scoring. LR costs O(d) for its dot product. Isolation Forest averages paths in O(TL) for T trees of mean traversed depth L. RF averages votes or scores and XGBoost sums leaf margins at the same traversal order. PCA projects and reconstructs in O(dk) for k components. These bounds exclude feature work, loading and scheduling.

Global uses stored statistics. Joblib estimators and scalers need compatible libraries, and boosted models use UBJ. Load once under a verified registry. A and B forecast vectors have 6 and 12 fields. B retains six prior rows. C anomaly features need lag, time-window and exponential state. Bound state per asset, reset at discontinuities, abstain on unavailable inputs and measure receipt-to-decision latency including feature work. Offline deterministic replay cannot establish live ordering, queue delays, restart recovery or safety.

## [13 · Formal comparison without selection](13_comparison.md)

[Anomaly matrix](../../../../reports/model_evaluation/steps_09_15/v1/anomaly_decision_matrix.csv) retains 32 development scenarios and [forecast matrix](../../../../reports/model_evaluation/steps_09_15/v1/supervised_decision_matrix.csv) retains 192 rows. Deviation from normality uses validation-normal primary cutoffs or historical budget diagnostics. Horizon prediction uses training-normal cutoffs and matured targets. A shared onset does not align their objectives or exposure. [Separate heatmaps](../../../../reports/model_evaluation/steps_09_15/v1/plots/13_metrics.png) show how point recall can stay low even when an event is detected.

Within scope, scenario, event, fold, horizon, support and population, require identical scored counts and exposure. Maximize event recall, warning coverage, AP lift and longest uninterrupted observed span. Minimize unmatched workload. Coverage is constant within these strata. Longest span represents sustained activity while total time can accumulate across interruptions. Reject incomplete objective vectors from membership and keep tied peers. A dominates B if all signed objectives are at least as good and one is strictly better. Full anomaly populations carry detector-specific identifiers, so all 16 full rows conservatively receive no peer.

[Frontiers](../../../../reports/model_evaluation/steps_09_15/v1/pareto_analysis.csv) reproduce 40 native and 35 common supervised memberships with zero discrepancies. Historical conditional membership concerns detections with defined lead and remains separate. [Earlier anomaly objectives](../../../../reports/model_evaluation/steps_09_15/v1/historical_frontiers.csv) include an operations frontier maximizing detection and minimizing workload. On primary common support that rule retained Global and State. Adding ranking and duration also retains IF-C, PCA-A and PCA-B. The budget common frontier has five members too. [Two projections](../../../../reports/model_evaluation/steps_09_15/v1/plots/13_frontier.png) omit some decision coordinates. A missed onset can remain nondominated.

[Acceptance evidence](../../../../reports/model_evaluation/steps_09_15/v1/acceptance_assessment.csv) leaves workload, action time and operator procedures to owners. A fast interface does not establish response feasibility. Global stays reference, IF-C and PCA-C challengers, five other anomaly models comparators and all 96 forecasts frozen research candidates.

## [14 · Independence and prospective review](14_readiness.md)

The [prior independence audit](../../../../reports/failure_prediction/independent_evaluation/v1/independence_audit.md) connects earlier exploration, the separately authorized anomaly review and the supervised lock. [Event roles](../../../../reports/model_evaluation/steps_09_15/v1/plots/14_roles.png) show where F2 changes roles. F3 supplied anomaly development calibration and evaluation. Earlier broad EDA could influence feature or protocol choices before a chronological split. Published anomaly F4 aggregates do not confer supervised access or prospective independence.

[Evidence gaps](../../../../reports/model_evaluation/steps_09_15/v1/independent_evidence_gaps.csv) cover event scarcity, shared folds, missing release times, reporting completeness, latency, response and safety. [Evidence matrix](../../../../reports/model_evaluation/steps_09_15/v1/plots/14_gaps.png) distinguishes missing cohorts from pending decisions. [Readiness](../../../../reports/model_evaluation/steps_09_15/v1/deployment_readiness.json) limits verification to scoped reproducibility. Offline performance and integration are partial.

### Proposed unsigned protocol

The [consolidation](../../../../reports/model_evaluation/steps_09_15/v1/prospective_protocol.json) embeds the [unchanged proposal](../../../../reports/failure_prediction/independent_evaluation/v1/prospective_evaluation_protocol.json). A custodian must isolate future assets or periods, verify clock alignment, maintenance onsets, recovery releases and reporting gaps. Freeze model and threshold digests, feature order, event matching, minimum independent support, action time, response ownership, workload limits and stopping rules before unblinding. Owners must supply missing criteria. Evaluate sequentially. Mature negatives require t + H before the boundary and within verified uninterrupted log coverage. Record abstentions and never backdate activation.

Following independent review, require human authorization before any shadow trial. Keep predictions advisory and isolated from actuation. Monitor delivery lag, missingness, parity, workload, incidents and mature event outcomes. On breach suspend output, restore the approved fallback, preserve logs and require independent review before restart. Custodian, asset owner, maintenance, evaluator and safety sign-offs remain outstanding. [Workflow](../../../../reports/model_evaluation/steps_09_15/v1/plots/14_readiness.png).

### Future uncertainty

With k detections in n independent exchangeable covered events, invert binomial tails. At level 1−α the lower bound is Beta quantile α/2 with shapes k, n−k+1, or zero for k=0. The upper is quantile 1−α/2 with shapes k+1, n−k, or one for k=n. No interval exists for n=0. Unequal asset risks can violate the common-probability assumption.

An event bootstrap resamples complete event windows, carrying all paired decisions together. For exposure rates, resample contiguous time blocks longer than dependence and alert memory, retain boundary context and recompute count/exposure ratios without joining unrelated runs. Vary block length to check sensitivity. For fleet inference resample independent assets with all their histories and predeclare event versus asset weighting. Few clusters make percentile limits unstable. No current timestamp, configuration or fold count supplies these independent units.

## [15 · Final evaluation audit](15_audit.md)

All 15 steps are represented in the [working notebook](../../../../notebooks/07_model_evaluation.ipynb). The first ten Python cells and Goal compare exactly as JSON objects with the byte-preserving [snapshot](../../../../reports/model_evaluation/steps_09_15/v1/07_before.snapshot). All 17 code cells ran in a fresh Anaconda 3.13.5 kernel. The saved original outputs were retained. There are two Markdown cells, 19 unique IDs and 11 embedded images. Ten new high-resolution panels supplement the original 14. Schema, compilation and PNG checks passed.

### Scope and reconciliation

The [old inventory](../../../../reports/model_evaluation/steps_01_08/v1/artifact_verification.json) verifies 1,153 paths including 134 model or scaler files and lists 204 exclusions. The 237 evidence records cover 32 anomaly development rows, 192 forecast development rows, 12 published historical rows and one feasibility assessment. The scoped audit checked prior source digests, all original seals, detector identities, primary and diagnostic cutoff values and the forecast threshold registry. The [new inputs](../../../../reports/model_evaluation/steps_09_15/v1/aggregate_sources.json) add named, historically hashed development summaries and protocols. Model bytes were hashed without loading estimators.

The [derived totals](../../../../reports/model_evaluation/steps_09_15/v1/final_evaluation_summary.json) reproduce 3/8 primary anomaly hits, 0/48 F2 and 31/48 F3 native forecast hits, no two-event detection and 24/24 below-baseline 24 h rankings on each support. F2 and both are zero across both supports. Episodes partition exactly and the full workload, exposure, duration, paired transfer, budget and frontier outputs reproduce. The [audit record](../../../audits/model_evaluation/07_steps_09_15_v1.md) gives commands, exclusions and limitations.

### Interpretation

No new real scoring, fitting, threshold generation, tuning, calibration, restricted data access or benchmark modification occurred. The historical context remains confined to approved summaries. Earlier exploration and shared training history preclude a prospective reliability claim. All original roles and the supervised lock stand. No release, winner, commit, push or Notebook 08 work was authorized or performed.

## Artifact inventory and reproduction

The [first report](../steps_01_08/complete_report.md) describes the historical stage. Its pre-extension verification command applies to the snapshot. For the extended notebook use the following PowerShell commands at the project root.

```powershell
& "$HOME\anaconda3\python.exe" -B -m scripts.verify_evaluation_final --tests
& "$HOME\anaconda3\python.exe" -B -m scripts.verify_evaluation_final
```

The second command validates the current notebook and substitutes only the original notebook digest from the snapshot when comparing the earlier seal. It builds 21 deterministic files in temporary storage and compares SHA-256. For an independent export, pass an existing empty scratch directory to the module scripts.evaluation_final. The [complete inventory](../../../../reports/model_evaluation/steps_09_15/v1/artifact_integrity_manifest.json) covers tables, JSON, panels, scripts, tests, technical reports, original seal, snapshot and working notebook. It excludes itself and personal study notes. See [test log](../../../../reports/model_evaluation/steps_09_15/v1/automated_tests.txt), [environment](../../../../reports/model_evaluation/steps_09_15/v1/environment_information.json) and [checkpoints](../../../../reports/model_evaluation/steps_09_15/v1/phase_checkpoints.json). The current review ends at Step 15 pending mentor review.
