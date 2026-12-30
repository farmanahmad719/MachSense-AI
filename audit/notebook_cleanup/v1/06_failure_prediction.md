# Historical notes from 06_failure_prediction

# MachSense AI · Failure prediction

**Notebook 06 · Active development**
Steps 1–6 cover feasibility, targets, weighting, chronological validation, causal features and analytical baselines. The [evaluation protocol](../../../reports/failure_prediction/steps_04_06/v1/proposed_supervised_evaluation_protocol.md) awaits approval. The held-out partition stays locked.

**Reading the evidence**
All outputs through Step 6 come from [archived snapshots](../../../reports/failure_prediction/consolidation/v2/migration_manifest.json). Execution numbers restart at source boundaries. Consolidation ran no cells. Step 6 contains synthetic checks and analytical references only.

**Working in this notebook**
Use the repository root or its `notebooks` directory. Steps 1, 2 and 3 have separate setup cells. Steps 4–6 share the setup in 4.1 and run in order. Restart the relevant setup when revisiting a section because `read` and `OUT` change meaning. Step 2 reads development partitions if run. No execution is needed to inspect results.

Append approved Steps 7–16 to this file. Keep separate versioned snapshots and manifests for completed experiments. [Cell provenance](../../../reports/failure_prediction/consolidation/v2/cell_mapping.csv) · [Consolidation report](../../../CODEX_NOTEBOOK_06_CONSOLIDATION_REPORT.md)

## Step 1 · Prediction feasibility

Assess whether four horizons have enough documented failure support. Only F1 and F2 contribute training positives. F3 is the sole validation event.

### 1.1 — Scope and integrity

The original audit matched 289 historical checksums. The processed splits contain four targets. Model-ready files contain only the 24-hour target.

### 1.2 — Forecast definition

Predict a documented onset in (t, t + H]. Active intervals include both endpoints. A label requires t + H strictly before the partition end and no later than the assumed log endpoint. Otherwise it is unavailable, even if an onset is known. The final sensor timestamp is only a proxy for maintenance coverage.

### 1.3 — Documented history

F1 and F2 fall in training, F3 in validation. F4 appears only in saved event metadata. Coverage sums eligible intervals in the same segment, at most 20 seconds apart, within each warning window. Isolated samples add no time.

### 1.4 — Warning support

| split      | Event   | Failure_start       |   Expected_hours |   Monitored_hours |   Observed_hours |   Unobserved_minutes |   Coverage_pct | Coverage   |   positive | first               | last                |
|:-----------|:--------|:--------------------|-----------------:|------------------:|-----------------:|---------------------:|---------------:|:-----------|-----------:|:--------------------|:--------------------|
| train      | F1      | 2020-04-18 00:00:00 |                1 |         0.9969444 |        0.9969444 |           0.1833333  |       99.69444 | Partial    |        298 | 2020-04-17 23:00:06 | 2020-04-17 23:59:49 |
| train      | F2      | 2020-05-29 23:30:00 |                1 |         0.9994444 |        0.9994444 |           0.03333333 |       99.94444 | Partial    |        363 | 2020-05-29 22:30:09 | 2020-05-29 23:29:58 |
| train      | F1      | 2020-04-18 00:00:00 |                6 |         5.996944  |        5.996944  |           0.1833333  |       99.94907 | Partial    |       1790 | 2020-04-17 18:00:10 | 2020-04-17 23:59:49 |
| train      | F2      | 2020-05-29 23:30:00 |                6 |         5.999444  |        5.999444  |           0.03333333 |       99.99074 | Partial    |       2179 | 2020-05-29 17:30:08 | 2020-05-29 23:29:58 |
| train      | F1      | 2020-04-18 00:00:00 |               12 |        11.99694   |       11.99694   |           0.1833333  |       99.97454 | Partial    |       3581 | 2020-04-17 12:00:03 | 2020-04-17 23:59:49 |
| train      | F2      | 2020-05-29 23:30:00 |               12 |        11.99944   |       11.99944   |           0.03333333 |       99.99537 | Partial    |       4358 | 2020-05-29 11:30:08 | 2020-05-29 23:29:58 |
| train      | F1      | 2020-04-18 00:00:00 |               24 |        19.94306   |       19.94306   |         243.4167     |       83.09606 | Partial    |       6301 | 2020-04-17 00:00:05 | 2020-04-17 23:59:49 |
| train      | F2      | 2020-05-29 23:30:00 |               24 |        20.54806   |       20.54806   |         207.1167     |       85.6169  | Partial    |       7466 | 2020-05-28 23:30:06 | 2020-05-29 23:29:58 |
| validation | F3      | 2020-06-05 10:00:00 |                1 |         0.9983333 |        0.9983333 |           0.1        |       99.83333 | Partial    |        363 | 2020-06-05 09:00:06 | 2020-06-05 09:59:54 |
| validation | F3      | 2020-06-05 10:00:00 |                6 |         5.998333  |        5.998333  |           0.1        |       99.97222 | Partial    |       2179 | 2020-06-05 04:00:06 | 2020-06-05 09:59:54 |
| validation | F3      | 2020-06-05 10:00:00 |               12 |        11.99833   |       11.99833   |           0.1        |       99.98611 | Partial    |       4358 | 2020-06-04 22:00:06 | 2020-06-05 09:59:54 |
| validation | F3      | 2020-06-05 10:00:00 |               24 |        23.99833   |       23.99833   |           0.1        |       99.99306 | Partial    |       8716 | 2020-06-04 10:00:07 | 2020-06-05 09:59:54 |

### 1.5 — Target verification

Active flags, positive event IDs and nullable labels agree with the recorded intervals. Jointly available targets have no nesting inversions.

### 1.6 — Imbalance

Training positives rise from 661 at one hour to 13,767 at 24 hours. The longer horizon still represents two events. Day-ahead coverage falls to 83.10% for F1 and 85.62% for F2.

### 1.7 — Temporal dependence

Adjacent TP2 readings have correlation above 0.94 in both splits. Shared rolling history and consecutive positives make random splits and row-independent confidence intervals misleading.

### 1.8 — Proposed forward checks

Expand training to May 1 and June 1. Purge any training label ending at or after the cut. Each evaluation contains one event. Step 4 verifies the complete folds.

### 1.9 — Feature eligibility

The availability file covers 814 names. Selection and redundancy reports account for 42 missing lag names, reconciling the 856-feature inventory. The 527 historical selections require fold-local review. Step 5 narrows the inputs.

### 1.10 — Evaluation

Separate ranking, point decisions and operational outcomes. Compare average precision with prevalence and report event recall, lead time, coverage and unmatched alerts per monitored day. Calibration remains unsupported.

### 1.11 — Figures

The following figures use development evidence. The boundary example is synthetic.

F2 and F3 occur close to the June split. Calendar bars include outages.

Validation prevalence exceeds training prevalence at every horizon.

Longer windows add correlated rows around the same failures.

F2 contributes more positive rows than F1. F3 accounts for all validation positives.

At one hour, roughly 1,278 training negatives per positive make accuracy misleading.

Training loses several hours of day-ahead coverage before feature filtering.

The two folds evaluate different events but share training history.

In this synthetic example, the purge includes the instant exactly H hours before the cut.

Inventory counts include policy examples. Candidate status alone does not establish eligibility.

All four horizons support exploratory checks only.

### 1.12 — Guarded regression

The historical run recorded 202 passes, zero failures and 98 skips. Skipped fixtures required detector fitting.

### 1.13 — Decision

One validation event limits event recall to zero or one. Independent events are needed before reliability or deployment claims.

### 1.14 — Draft protocol

Earlier EDA and the frozen anomaly evaluation exposed aspects of the later partition. Supervised access remains locked. Step 6 links the current proposal.

### 1.15 — Evidence and methods

[Step 1 evidence](../../../reports/failure_prediction/feasibility/v1/) · [Technical report](../../../CODEX_NOTEBOOK_06_STEP_01_REPORT.md) · [Historical integrity record](../../../reports/failure_prediction/feasibility/v1/artifact_integrity_manifest.json)

## Step 2 · Target verification

### 2.1 — Timestamp alignment
Check that each model-ready row matches the expected processed timestamp and metadata.

Both files match the 24-hour population in order, segment, split, active status and label.

### 2.2 — Target checks
Compare all stored targets with independent future-onset lookup and Step 1 counts.

All four horizons agree. The validation row exactly at the 24-hour cutoff was censored. Maintenance-log completeness remains unverified. The historical endpoint comes from sensor metadata.

### 2.3 — Shorter horizons
Measure what a join to the 24-hour table loses and compare segment-local lags on shared timestamps.

All 33 lag columns agree on shared keys. Start with each horizon’s eligible processed keys. Compute features on prior segment history before filtering. Keep missing feature history separate from missing labels.

![Rows lost to the 24-hour join](../../../reports/failure_prediction/target_verification/v1/excluded_rows.png)

The missing rows are all historical negatives. Shorter-horizon prevalence would rise if they were dropped. Lag availability alone cannot establish full feature readiness.

### 2.4 — Evidence check
Compare the current run with the versioned results.

The saved checks reproduce. See the [target specification](../../../reports/failure_prediction/target_verification/v1/target_specification.json) and [mentor report](../../../CODEX_NOTEBOOK_06_STEP_02_REPORT.md).

## Step 3 · Class imbalance

### 3.1 — Compare training folds
Check the two training windows and four horizons against Steps 1 and 2.

F1 denotes the May cut and F1/F2 the June cut. The one-hour positive multiplier changes substantially between folds. Recompute after feature filtering.

### 3.2 — Check event influence
Compare ordinary class weights with equal positive weight per documented event.

![F1 and F2 positive mass](../../../reports/failure_prediction/class_imbalance/v1/event_shares.png)

Class balancing preserves F2’s larger share. Equal event weights change that share to 50% in the June fold. The May fold has only F1.

Keep unit weights as the reference. Treat weighted outputs as scores. [Fold specification](../../../reports/failure_prediction/class_imbalance/v1/weighting_specification.json) · [Mentor report](../../../CODEX_NOTEBOOK_06_STEP_03_REPORT.md)

## Step 4 · Temporal validation

[Step 4 technical report](../../../CODEX_NOTEBOOK_06_STEP_04_REPORT.md)

### 4.1 — Fold construction

Confirm side order and positive event separation.

Both evaluation windows follow their training history.
Each contains one distinct event.

### 4.2 — Maturity

Check every last observation against its exclusive cutoff.

The May cut needs additional purging.
The June boundary was already masked.

### 4.3 — Recovery

Inspect recording continuity after documented failures.

F1 and F2 resume within seconds.
Recovery duration remains unknown, so no extra fixed exclusion was imposed.

### 4.4 — Fold support

Verify both classes and positive coverage.

All label populations pass.
Feature availability is checked separately below.

## Step 5 · Causal feature eligibility

[Step 5 technical report](../../../CODEX_NOTEBOOK_06_STEP_05_REPORT.md)

### 5.1 — Inventory

Review the reconciled registry and local additions.

Only the two controlled configurations are allowed.
Historical selection flags carry no approval.

### 5.2 — Input order

Verify the sensor baseline and temporal extension.

Six sensors form A.
B adds pressure and motor history without fitted references.

### 5.3 — Leakage controls

Check the allowlist against the audit.

Targets, future observations and metadata are excluded.
New columns require an explicit review.

### 5.4 — Prefix invariance

Perturb the future on a synthetic stream.

Future edits leave prior features unchanged.
Real-time use still depends on sensor arrival.

### 5.5 — Fitting policy

Check the weighting boundary.

All learned transformations stay inside each eligible training side.
No fitting occurred.

### 5.6 — Readiness

Measure coverage after warm-up for each horizon.

Warm-up accounts for every Set B loss.
Both classes and all planned events survive.

### 5.7 — Regression evidence

Confirm the recorded feature checks.

All feature tests passed.
Unknown inputs and invalid keys are rejected.

## Step 6 · Analytical baselines

[Step 6 technical report](../../../CODEX_NOTEBOOK_06_STEP_06_REPORT.md)

### 6.1 — No-fit definitions

Exercise both helpers on synthetic counts.

Silence is a decision rule.
The training prevalence score has no individual discrimination.

### 6.2 — Analytical metrics

Calculate references from Step 5 counts only.

High accuracy is compatible with zero recall.
Constant ranking produces chance ROC-AUC.

### 6.3 — Operational implications

Check the theoretical consequences of silence.

Every covered event would be missed.
Precision and lead time are undefined.

### 6.4 — Reproduction

Compare all analytical fields with saved evidence.

The aggregate references reproduce.
Real-data scoring remains pending.

### 6.5 — Comparison

Summarize availability and control for evaluation support.

F2 has less day-ahead coverage than F3.
Compare future methods on shared exposure as well as native availability.

### 6.6 — Approval status

Confirm the protocol lock.

No classifier or horizon was selected.
Stop for [mentor review](../../../reports/failure_prediction/steps_04_06/v1/proposed_supervised_evaluation_protocol.md).

## Steps 7–9 · Development ranking
Verify archived evidence and freeze all settings. Rebuild the two chronological folds with horizon-specific masks. The held-out partition stays locked.

## Step 7 · Logistic Regression
Compare unweighted (U) and balanced (B) rankings on raw (A) and temporal (B) features. Verify each reload before advancing.

AP exceeded prevalence in 0/16 F2 runs and 8/16 F3 runs.
All fits converged in 11.0–38.0 iterations. Oil_temperature changed sign in 10 of 16 matched comparisons.

## Step 8 · Random Forest
Compare unweighted (U) and balanced (B) rankings on raw (A) and temporal (B) features. Verify each reload before advancing.

AP exceeded prevalence in 0/16 F2 runs and 6/16 F3 runs.
Among the six raw columns, Oil_temperature had the largest mean importance in fold 1 and Oil_temperature in fold 2. These associations do not establish mechanical causes.

## Step 9 · XGBoost
Compare unweighted (U) and balanced (B) rankings on raw (A) and temporal (B) features. Verify each reload before advancing.

AP exceeded prevalence in 5/16 F2 runs and 5/16 F3 runs.
Among the six raw columns, Oil_temperature had the largest mean importance in fold 1 and Oil_temperature in fold 2. These associations do not establish mechanical causes.

### Preliminary comparison · Steps 7–9
Check matched rankings, support, fold differences and resource use. The first letter denotes the feature set and the second denotes weighting.

AP exceeded native prevalence in 24 of 96 rankings. Shared timestamps align evaluation only.
Each fold contains one documented event. Dependent rows and uncertain maintenance coverage limit inference.
[Review the comparison](../../../reports/failure_prediction/ranking_comparison/v1/review.md). Stop at Step 9 without selecting a model, horizon or alert rule.

## Step 10 · Ranking robustness and search feasibility

On F2 every positive tied at zero for the 1, 6 and 12-hour forests. On F3 the final 60 positives contributed 93.6–97.6% of unweighted one-hour forest AP.
All 24-hour runs fell below prevalence. Defer search until independent events support nested chronological validation. [Diagnostics](../../../CODEX_NOTEBOOK_06_STEP_10_REPORT.md)

## Step 11 · Calibration feasibility and score semantics

Each evaluation fold contains one documented failure. Adjacent positives cannot support independent calibration verification.
Retain uncalibrated scores and explicit missingness. [Calibration review](../../../CODEX_NOTEBOOK_06_STEP_11_REPORT.md)

## Step 12 · Proposed threshold and episode policy

A nominal 1% training point budget cannot guarantee an episode workload. Missing scores reset continuity.
Stop for [mentor review](../../../CODEX_NOTEBOOK_06_STEP_12_REPORT.md). Training-score generation, real thresholds and Step 13 each require separate approval.

## 13.1 · Operational evaluation · approval
Check the recorded authority and frozen policy.

Approval covers two development folds. Held-out access remains locked.

### 13.2 · Experiment registry
Check the full grid.

Each family contributes eight runs per horizon. Each identifier specifies the training fold.

### 13.3 · Populations
Inspect the restored eligible training populations.

Temporal features require continuous history. Exclusions break the stream.

### 13.4 · Frozen scoring
Check training-score availability and precision.

Zero scores remain valid. No parameters were refitted.

### 13.5 · Thresholds
Check the locked registry and realized exceedances.

Strict equality excludes tied scores. The realized reference budget varies by configuration.

### 13.6 · Replay
Check timestamp-aligned saved scores.

All arrays aligned to reconstructed timestamps and labels. Segment IDs come from the processed histories.

### 13.7 · Point decisions
Inspect native confusion counts for the F3 one-hour forests.

Raw positive rows can be isolated. Point precision measures a different denominator from episode precision.

### 13.8 · Persistence
Separate raw and persistent rows.

Counts reuse observations across configurations. Activation begins at the first observation after at least 30 continuous seconds.

### 13.9 · Episodes
Examine reset causes and observed lengths.

An isolated activation contributes zero observed seconds. Gaps and unavailable rows end continuity.

### 13.10 · Exposure
Compare warning coverage and monitored days.

Every event window had positive but partial exposure. Sensor availability is only a proxy for log maturity.

### 13.11 · Matching
Count episode statuses per evaluation event.

Multiple activations may match one event. An unmatched episode is not a verified physical false alarm.

### 13.12 · Operational outcomes
Compare lead and sustained activity.

F2 received no matched activation. Seven F3 detections had no observed active interval beyond activation.

### 13.13 · Shared support
Rebuild persistence after aligning timestamps and inspect changes.

Common support changed workload for 38 configurations. Detection and defined lead times were unchanged.

### 13.14 · One-hour cases
Inspect the late forest rankings against actual activations.

Both unweighted forests warned on F3. Their longest uninterrupted spans were 129 and 89 seconds.

### 13.15 · Ranking and workload
Examine the cost of different rankings.

Higher AP provides no workload guarantee. Each panel describes only one event.

### 13.16 · Regression checks
Read the persisted test result.

Boundary and regression checks passed. These checks validate implementation behavior only.

### 13.17 · Step 13 evidence
Locate the saved evaluation files.

The [operational report](../../../CODEX_NOTEBOOK_06_STEP_13_REPORT.md) documents denominators and limitations. The next comparison uses frozen results.

## 14.1 · Formal comparison · source lock
Verify the input manifest.

All comparisons use the same sealed evidence. No threshold changed.

### 14.2 · Decision matrix
Check population counts.

Each family contributes four variants per event and horizon. Rows reuse one event within each fold.

### 14.3 · References
Compare AP gains and detections.

Twelve gains produced no matched warning. Nineteen detections occurred below prevalence.

### 14.4 · Paired contrasts
Hold all other coordinates fixed.

Shared timestamps remove evaluation availability differences. Training populations and class costs still differ.

### 14.5 · Transfer
Inspect changes between the two events.

No native run detected F2. A new evaluation event and additional training history coincide on fold 2.

### 14.6 · Pareto membership
Separate general and conditional comparisons.

Frontiers are local to comparable populations. Missing lead stays undefined and excludes only conditional comparison.

### 14.7 · Industrial requirements
Identify unresolved acceptance questions.

Even the lowest workload among hits requires a maintenance capacity assessment. No acceptance limit was supplied.

### 14.8 · Observed limitations
Count ranking and continuity failures.

Ties and failed persistence are observed. Regime shifts and recovery effects need independent evidence.

### 14.9 · Horizon and cost
Review sensitivity and stored resource measurements.

Longer horizons change the label and exposure. Resource measurements describe original offline batches.

### 14.10 · Research decision
Check selection status.

No production candidate was selected. Frontier membership is descriptive.

### 14.11 · Verification
Check the comparison suite.

Tests cover pairing, missing objectives and dominance. Historical evidence passed verification.

### 14.12 · Comparison evidence
List the comparison tables.

The [formal comparison](../../../CODEX_NOTEBOOK_06_STEP_14_REPORT.md) preserves all configurations. Independent reliability remains unresolved.

## 15.1 · Independent evaluation · exposure
Review historical exposure without opening the final partition.

A chronological holdout can have prior exposure. Anomaly authorization does not transfer.

### 15.2 · Event support
Count distinct development events.

F2 changes roles across folds. Adjacent readings share failure trajectories.

### 15.3 · Feasibility
Check access and independence status.

No independently isolated study was supplied. The supervised holdout stays locked.

### 15.4 · Future validation
Inspect the proposed sequence.

These are future requirements. No collection or access is implied.

### 15.5 · Development design
Inspect the required freeze.

Future development needs event-aware expanding windows. Separate calibration and future testing require additional independent data.

### 15.6 · Uncertainty
Check independent support before interval estimation.

Point dependence prevents row-based confidence intervals. Asset and event replication remain necessary.

### 15.7 · Owner acceptance
List unresolved criteria.

Maintenance and safety teams must supply these requirements. The percentile reference does not set an industrial limit.

### 15.8 · Readiness
Inspect the supported classification.

Offline reproduction is supported. Independent and field validation remain unavailable.

### 15.9 · Protocol integrity
Check the exact prospective protocol bytes.

The digest identifies the proposed design. It grants no access.

### 15.10 · Evidence gaps
Map missing evidence to owners.

Log guarantees and intervention requirements remain unresolved. Conceptual stages do not represent completed trials.

### 15.11 · Verification
Read the independence test results.

The protocol rejects accidental authorization changes. Previous evidence remains sealed.

### 15.12 · Mentor review
Confirm the stopping point.

Stop after Step 15. See the [independence report](../../../CODEX_NOTEBOOK_06_STEP_15_REPORT.md) and [combined review](../../../CODEX_NOTEBOOK_06_STEPS_13_15_COMPLETE_REPORT.md).

## 16.1 · Frozen inference · integrity
Check the historical snapshot and frozen authority digests.

The original 261 cells are archived. Model IDs encode folds, so F2 in an ID evaluates failure event F3.

### 16.2 · Model registry
Check family and event counts.

The registry contains every original configuration. No candidate was selected.

### 16.3 · Serialization
Verify the original local artifact references.

The reference package avoids copying model binaries. Integrity hashes rely on a trusted source.

### 16.4 · Input contract
Inspect the processed sensor order.

Only six current measurements follow stream metadata. Raw ingestion and unit conversion remain unverified.

### 16.5 · Causal histories
Check the observation-based warm-up.

Set B requires seven consecutive observations. Invalid TP2 or motor current affects dependent histories.

### 16.6 · Scoring interface
Exercise the local loader on a synthetic sequence.

Only synthetic values enter the model. The signed margin is an uncalibrated ranking score.

### 16.7 · Strict decisions
Check equality and missing values.

Equality excludes the observation from exceedance. Missing input produces no decision.

### 16.8 · Stateful alerts
Inspect persistence on a constructed timeline.

Activation starts at the first observed qualifying point. Missing input breaks continuity.

### 16.9 · Output contract
Inspect an abstention and an available score.

Availability and alert state are separate fields. The output carries no maintenance instruction.

### 16.10 · Batch and stream equivalence
Inspect maximum absolute differences.

All 96 fixtures agreed on discrete states. Floating-point scores were numerically equivalent within the declared tolerance.

### 16.11 · Replay evidence
Separate synthetic repeatability and saved native windows.

All 203 matched episode spans were reproduced from native windows. Complete out-of-window continuity and shared streams are unavailable.

### 16.12 · Robustness
Read the actual test outcomes.

Tests exercise contracts, integrity, resets and historical behavior. They provide no independent reliability estimate.

### 16.13 · Synthetic cost
Compare local median timings in milliseconds.

Batch throughput includes warm-up rows. These observations provide no industrial latency guarantee.

### 16.14 · Package size
Inspect the artifact and state footprints.

Size includes the original fitted scaler where applicable. Serialized state bytes only approximate state memory.

### 16.15 · Engineering audit
Review the final evidence limits.

All configurations missed event F2 and 31 of 48 detected F3. Neither warning reliability nor production readiness follows.

### 16.16 · Final evidence
Locate the completed research record.

Stop at Notebook 06 Step 16. See the [engineering report](../../../CODEX_NOTEBOOK_06_STEP_16_REPORT.md) and [complete review](../../../CODEX_NOTEBOOK_06_COMPLETE_REPORT.md).
