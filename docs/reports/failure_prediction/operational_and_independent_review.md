# MachSense AI · Notebook 06 · Mentor review of Steps 13–15

> **Model ID guide.** The third field identifies the chronological fold. In model IDs, `F1` means Fold 1 (evaluates failure event F2) and `F2` means Fold 2 (trains on events F1 and F2, evaluates failure event F3). The event column identifies the documented failure. See the [fold specification](../../../reports/failure_prediction/steps_04_06/v1/fold_specification.json) and [decision matrix](../../../reports/failure_prediction/formal_comparison/v1/decision_matrix.csv).
>
> Clarified reading copy of the [sealed original](../../../CODEX_NOTEBOOK_06_STEPS_13_15_COMPLETE_REPORT.md). All identifiers and measurements are unchanged.

## 1. Executive summary

**No supervised configuration demonstrated reliable warning across both development events.** Every configuration missed F2. Of 48 F3 configurations, 31 activated within the warning window. Seven of those detections had no measurable active span beyond isolated observations. Unmatched workload among detections ranged from 3.37 to 40.10 episodes per monitored day. There is no agreed industrial workload or intervention-time limit.

[Canonical notebook](../../../notebooks/06_failure_prediction.ipynb) · [Operational evaluation](../../../CODEX_NOTEBOOK_06_STEP_13_REPORT.md) · [Formal comparison](../../../CODEX_NOTEBOOK_06_STEP_14_REPORT.md) · [Independent validation](../../../CODEX_NOTEBOOK_06_STEP_15_REPORT.md) · [38 interview questions](../../../CODEX_NOTEBOOK_06_STEPS_13_15_INTERVIEW_PREP.md)

## 2. Authority and provenance

The [separate approval](../../../reports/failure_prediction/operational_evaluation/v1/approval.json) authorizes frozen-model scoring of eligible training histories, training-only threshold calculation and exploratory operational evaluation on the two development folds. It binds Step 12 policy SHA-256 `33fadb3639cd13b4d5c5a946c8277fda89855579f6399507845029854443b0d7`. The original pending policy and historical approvals remain unchanged.

The [access record](../../../reports/failure_prediction/operational_evaluation/v1/data_access_audit.json) lists only data/processed/train.parquet and data/processed/validation.parquet, with their digests, plus the 96 original development evaluation array paths. The shared iterator opens both development files. Only the authorized training sides contribute to the reference. Array hashes were checked before scoring. Evaluation values were used operationally only after the threshold lock. No supervised held-out observations, labels or scores were accessed. Earlier anomaly evidence supplied aggregate historical context only.

## 3. Completed scope

| Notebook sections | Delivered evidence |
|---|---|
| 13.1–13.6 | Approval, archive and model checks, grid reconstruction, causal development histories, training inference, threshold registry, saved-score reconciliation |
| 13.7–13.13 | Point metrics, elapsed persistence, episodes, exposure, matching, event metrics, shared-support reconstruction |
| 13.14–13.17 | F2/F3 cases, figures, tests and sealed outputs |
| 14.1–14.5 | Source freeze, matrices, references, matched pairs and transfer review |
| 14.6–14.12 | Frontier membership, acceptance gaps, failure modes, visuals, selection restriction, tests and artifacts |
| 15.1–15.5 | Independence and event-support audits, feasibility decision, prospective design and event-aware development plan |
| 15.6–15.12 | Uncertainty, owner form, readiness, protocol digest, figures, tests and artifacts |

## 4. Populations

Three families × four horizons × two folds × two feature sets × two weighting choices give 96 frozen configurations. Each has native and shared-support views, yielding 192 assessment rows. Each table row below represents 12 configurations. A/B cells give raw and temporal counts respectively. The same rows are reused across learning families and weights. Shared evaluation is exactly B after timestamp and label verification.

| Evaluation | Hours | Training A / B | Evaluation A / B | Native monitored days A / B |
|---|---:|---|---|---|
| F2 | 1 | 635346 / 634506 | 210138 / 209820 | 24.41552 / 24.37892 |
| F2 | 6 | 635346 / 634506 | 208323 / 208005 | 24.20728 / 24.17068 |
| F2 | 12 | 634897 / 634069 | 206143 / 205825 | 23.95719 / 23.92059 |
| F2 | 24 | 631485 / 630669 | 203146 / 202840 | 23.61359 / 23.57836 |
| F3 | 1 | 845513 / 844349 | 269708 / 269348 | 31.50885 / 31.46721 |
| F3 | 6 | 843698 / 842534 | 268966 / 268606 | 31.42374 / 31.38209 |
| F3 | 12 | 841518 / 840354 | 266787 / 266427 | 31.17373 / 31.13208 |
| F3 | 24 | 838521 / 837369 | 262665 / 262311 | 30.70091 / 30.65997 |

## 5. Mathematical methods

Step 5 histories were built on full chronological sides before applying inactive, known-outcome and maturity masks. Require t+H < B and t+H ≤ G. G is the historical sensor proxy 2020-09-01 03:59:50. Confirmed maintenance-log coverage remains unavailable. Unavailable observations break continuity. The processed timestamp mapping restores segment IDs absent from the original arrays. The independent checks are exact timestamp and label alignment, historical counts, event identities, exposure and warning coverage. There is no separate archived per-row segment vector in the NPZs.

For each model’s sorted finite eligible training negatives set r = 0.99(n−1) and T = s_floor(r) + (r−floor(r))(s_ceil(r)−s_floor(r)). Exceedance requires score > T. LR uses frozen scaling and margin, RF uses the positive-class forest score and XGBoost uses raw margin. These are uncalibrated. Finite zero is available.

## 6. Thresholds and ties

[Registry](../../../reports/failure_prediction/operational_evaluation/v1/threshold_registry.json) SHA-256 `6b302c5822644529a8d52d366462342df0cd937c7e458a52c1546c3d71a0179b`. All 96 references were available. The 70,368,660 reference entries reuse training rows across configurations. Normal counts were 624,380–844,852 per model. No nonfinite training scores occurred. Strict equality excluded up to 99.7819% of a training population. Observed training rates were 0.2181–1.0001%. Nominal 1% cannot determine transferred workload.

## 7. Point results

[Point table](../../../reports/failure_prediction/operational_evaluation/v1/point_metrics.csv) contains TP, FP, TN, FN, precision, recall, specificity, F1, balanced accuracy, accuracy, ties, coverage and availability. Evaluation-normal exceedance FP/(FP+TN) ranged from 0.0167% to 9.5883%. On Fold 2, `RF-U-F2-1h-A` recorded 85 true-positive observations for failure event F3. The separate 24-hour model `RF-U-F2-24h-A` first activated 1,306.75 minutes before that same event. Point precision and recall for the one-hour model were 1.0661% and 23.4160%. Its 96.97% accuracy alone would obscure the low positive yield. See Step 13 for equations. Undefined ratios remain blank.

## 8. Operational evaluation

Activate at the first observed timestamp with ≥30 seconds of continuous exceedance. No backdating. A gap >20 seconds, changed segment, unavailable or non-exceeding row, or new fold resets state. Full-history exclusions are offline information. A deployable real-time policy needs separate live availability and delay rules.

Count monitored seconds over valid adjacent (a,b] using max(0,min(b,B−H,G−H)−a). Divide seconds by 86,400 for days. For onset f, eligible window [f−H,f) contributes intersected monitored seconds / H. Match each mature activation at most once to the earliest qualifying covered event. Event recall counts distinct detected covered events / covered events. Episode precision counts matches / evaluable episodes. Workload divides unmatched episodes by monitored days. Earliest qualifying activation determines lead. Consecutive active endpoints clipped to the window determine sustained duration.

Across native runs 203 of 30,288 episodes matched and 30,085 were unmatched. None were unevaluable. These sums across reused streams do not estimate a fleet rate. Episode precision among detecting runs was 0.0962–2.5795%. An unmatched episode is not established as a physical false alarm. All windows had partial coverage. No zero-coverage window was converted into a miss.

## 9. Event cases

F2 had eight raw positive-window exceedances across configurations and no matched activations. All 1,344 native episodes were unmatched. On F3, 203 episodes matched and 28,741 remained unmatched. Detection counts by increasing horizon were 7, 8, 6 and 10 of 12. Longest continuous spans reached 129, 99, 40 and 159 seconds respectively. Overall defined leads ranged from 1.58 to 1,326.73 minutes.

For F3, the unweighted one-hour A and B forests had concentrated late AP yet first activated 9.18 and 16.62 minutes before onset. Both matched five episodes and accumulated 318 observed active seconds. Their longest spans were 129 and 89 seconds. Balanced A never satisfied persistence inside that window, and balanced B supplied one isolated activation. No equivalent one-hour forest detected F2.

## 10. Shared support

Rebuilding persistence on comparable timestamps removed up to 360 observations, 3,598 monitored seconds and 177 warning seconds per run. Common support produced 30,228 episodes including 203 matched and 30,025 unmatched. Workload changed for 38 configurations. Detection and defined lead did not change. Training histories remained specific to the feature set.

## 11. Formal comparison

[Native matrix](../../../reports/failure_prediction/formal_comparison/v1/decision_matrix.csv) · [Common matrix](../../../reports/failure_prediction/formal_comparison/v1/common_matrix.csv) · [768 contrasts](../../../reports/failure_prediction/formal_comparison/v1/paired_comparisons.csv)

The constant benchmark has AP equal to cohort prevalence and ROC area 0.5. Always-negative has no episodes, zero event recall on covered events and undefined lead and episode precision. Twelve of 24 AP gains produced no hit. Nineteen detections occurred below prevalence. Native LR, RF and XGB detected 4, 13 and 14 of 16 F3 cases. The two tree families also generated higher median F3 unmatched workloads. No direct superiority comparison with anomaly detectors is supported.

## 12. Pareto findings

[Frontier records](../../../reports/failure_prediction/formal_comparison/v1/pareto_analysis.csv) retain dominated and incomplete candidates. Within identical support, fold, horizon and population, maximize detection, longest continuous active duration and AP lift and minimize workload. An alternative dominates if at least as good on every included coordinate and better on one. Conditional comparisons among detections use lead, duration and workload. Missed cases retain NA lead. There were 40 native and 35 shared primary memberships and 19 native and 17 shared conditional memberships across strata. Membership conveys no release authority.

## 13. Generalization

No matched configuration transferred a detection across both events. F2 reappears in training when the evaluation event changes to F3. The effect of expanded history cannot be separated from event or regime differences. Rolling inputs and closely spaced positives share observations. Extreme ties, late concentration, short activations and workload shifts are observed. Recovery effects and event-specific learning are plausible explanations only.

## 14. Independence

**INDEPENDENT_VALIDATION_NOT_AVAILABLE.** Earlier EDA and separately authorized anomaly work limit novelty claims. A partition can remain chronologically reserved without being historically unseen. No isolated prospective cohort was provided. No supervised F4 evaluation was performed. Independent periods or assets, verified log completeness, preregistration and external review are needed before reliability claims. No timestamp-independent confidence intervals were estimated.

## 15. Industrial gaps

Minimum actionable lead and duration, maximum unmatched workload, required detection, minimum availability, loss and inspection costs, intervention procedures, reporting guarantees and safety responsibilities remain unresolved. The [owner form](../../../reports/failure_prediction/independent_evaluation/v1/operational_acceptance_template.md) is unsigned. Current classification is reproducible offline candidate, without field or safety approval.

## 16. Visual interpretation

[Step 13 figures](../../../reports/failure_prediction/operational_evaluation/v1/review.md) show how ties and recording gaps affect raw exceedance and why early activations need duration context. [Step 14 figures](../../../reports/failure_prediction/formal_comparison/v1/review.md) separate ranking, detection and workload. Conditional lead plots leave F2 blank. Frontier squares project higher-dimensional comparisons. [Step 15 diagrams](../../../CODEX_NOTEBOOK_06_STEP_15_REPORT.md) distinguish historical role reuse from proposed future custody and release stages. There are 32 saved figures and 22 embedded notebook views.

## 17. Automated tests

| Suite | Passed | Failed | Skipped |
|---|---:|---:|---:|
| [Step 13 and regression suites](../../../reports/failure_prediction/operational_evaluation/v1/automated_tests.txt) | 67 | 0 | 0 |
| [Step 14](../../../reports/failure_prediction/formal_comparison/v1/automated_tests.txt) | 9 | 0 | 0 |
| [Step 15](../../../reports/failure_prediction/independent_evaluation/v1/automated_tests.txt) | 7 | 0 | 0 |
| Total | 83 | 0 | 0 |

The Step 13 group includes 13 new and 54 prior tests. No fit-based, held-out or historical detector rerun was needed.

## 18. Reproduction

From the repository root in the recorded Anaconda environment, run the read-only checks below. Keep the ignored local estimators, score arrays and case traces available. Only the new cells are intended for saved-evidence review. Avoid running earlier training cells.

```powershell
& ~/anaconda3/python.exe -B -m scripts.verify_mentor_review
& ~/anaconda3/python.exe -B -m unittest discover -s tests -p test_operational_review.py
& ~/anaconda3/python.exe -B -m unittest discover -s tests -p test_formal_review.py
& ~/anaconda3/python.exe -B -m unittest discover -s tests -p test_independent_review.py
git diff --check
```

Historical regression patterns were test_evaluation.py, test_forecast_folds.py, test_forecast_features.py, test_forecast_baselines.py and test_review_1[012].py. Generation order was operational_freeze, operational_review, operational_plots, formal_review and independent_review with validation and evidence sealing between steps. The generator modules are historical construction code. The verifier checks the frozen run without rebuilding it.

## 19. Resources

Python 3.13.5, NumPy 2.1.3, pandas 2.2.3, scikit-learn 1.6.1 and XGBoost 3.4.1 matched the historical environment. Models were scored sequentially with BLAS limited to one thread. No new latency benchmark was performed. Median historical fit seconds were 0.502, 18.922 and 2.028 for LR, RF and XGB respectively. Median historical throughput was approximately 19.74 million, 660 thousand and 1.92 million rows/s. Bundle size medians were 2,702, 2,572,313 and 201,475.5 bytes. The three evidence directories contain 19,148,414, 2,632,851 and 302,559 bytes respectively. Local compressed window traces occupy 2,589,328 bytes. Peak runtime memory was not instrumented.

## 20. Integrity

The verifier checks the Step 12 manifest against the [archived snapshot](../../../archive/notebooks/failure_prediction/steps_01_12/v1/06_failure_prediction.ipynb), then checks exact equality of all 138 prior cells in the current notebook. The old standalone verifier targets the pre-append canonical bytes. Use the new archive-aware entry point for the extended notebook. All 41 appended code cells have saved outputs. The notebook has 261 unique cell IDs. Embedded image bytes match saved figures.

[Step 13 manifest](../../../reports/failure_prediction/operational_evaluation/v1/artifact_integrity_manifest.json) · [Step 14 manifest](../../../reports/failure_prediction/formal_comparison/v1/artifact_integrity_manifest.json) · [Step 15 manifest](../../../reports/failure_prediction/independent_evaluation/v1/artifact_integrity_manifest.json) · [Combined record](../../../mentor_review_v1.json)

The prospective JSON digest is `bfd7156eba89d997ad75c0d76336a7e544e9d119c363eb0101d2049f9a788e01`. Local hashes establish consistency against recorded artifacts, without an external signature. No optimization, calibration, evaluation-driven threshold adjustment, training, selection, final-partition access or deployment occurred.

## 21. Git scope

Branch feature/state-aware-anomaly-detection at base 832b1e3a1a61107c7544adbed7f9fa0a47cd3d71. The notebook and CODEX_STEP_14_COMPLETE_REPORT.md were already modified and prior review files were untracked before this task. Only the notebook was extended among tracked files. This work adds the Step 12 archive copy, three versioned evidence directories, five root reports and guides, implementation and verification scripts, three test files and the combined manifest. Earlier untracked files were left in place. The [initial status](../../../reports/failure_prediction/operational_evaluation/v1/evaluation_configuration.json) was captured during the reference pass. Final status and scope are in the combined record. Git diff --check passed. No commit or push occurred.

## 22. Remaining risks

Delayed or reordered sensors, unconfirmed maintenance coverage, uncertain recovery boundaries, correlated assets, operator intervention, drift, missing reporting and event scarcity constrain transfer. An offline missing-row reset does not specify a complete live communication or safety fallback policy. New research requires separately authorized data and a fresh analysis freeze.

## 23. Mentor questions

1. How should the maintenance team distinguish actionable lead from a brief isolated activation?
2. What staffing capacity and adjudication process would make unmatched workload interpretable?
3. Which additional assets and operating regimes would supply credible event replication?
4. How will release times, reporting delays and preventive interventions be confirmed?
5. Who will hold the prospective data, sign the analysis freeze and own safety acceptance?

**PENDING_INDEPENDENT_DATA_AND_HUMAN_APPROVAL.** Stop at Notebook 06 Step 15.
