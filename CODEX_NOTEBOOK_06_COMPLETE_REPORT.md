# MachSense AI · Notebook 06 · Failure prediction research review

**FAILURE_PREDICTION_RESEARCH_PHASE_COMPLETE**

The engineering work produced reproducible offline inference for 96 frozen candidates. No candidate detected both development failures. All 48 configurations evaluated on F2 missed it. Of 48 evaluated on F3, 31 activated in the qualifying window. Independent validation is unavailable and no model has been selected for deployment.

[Canonical notebook](notebooks/06_failure_prediction.ipynb) · [Audit with verification paths](reports/failure_prediction/frozen_inference/v1/final_audit.json) · [Step 16 report](CODEX_NOTEBOOK_06_STEP_16_REPORT.md) · [Interview preparation](CODEX_NOTEBOOK_06_FINAL_INTERVIEW_PREP.md)

## Steps 1–6 · Experimental design

| Step | Evidence and measured implications |
|---|---|
| [1 · Feasibility](CODEX_NOTEBOOK_06_STEP_01_REPORT.md) | Three documented development trajectories supply limited transfer evidence. Many sensor readings share the same event. |
| [2 · Targets](CODEX_NOTEBOOK_06_STEP_02_REPORT.md) | Verify ordered timestamps, inactive observations and known outcomes separately at 1, 6, 12 and 24 hours. Censored labels remain unavailable. |
| [3 · Imbalance](CODEX_NOTEBOOK_06_STEP_03_REPORT.md) | Compare unweighted and one balanced correction on each exact population, without synthetic oversampling. |
| [4 · Validation](CODEX_NOTEBOOK_06_STEP_04_REPORT.md) | Training begins February 1, 2020. Fold 1 trains through April and evaluates May’s F2. Fold 2 trains through May and evaluates F3 from June 1 to July 11 exclusive. |
| [5 · Features](CODEX_NOTEBOOK_06_STEP_05_REPORT.md) | Set A has six current values. B adds six temporal features. Evaluation availability was 100% for A and approximately 99.846–99.867% for B. |
| [6 · Baselines](CODEX_NOTEBOOK_06_STEP_06_REPORT.md) | Sixteen analytical reference cohorts. Always-negative accuracy ranged from 96.32% to 99.87% while missing every covered event. |

For next documented onset f, y_H(t) = 1 when t < f ≤ t+H and zero otherwise on eligible rows. Exclude active failures. Require t+H < exclusive boundary B and t+H ≤ G. The historical G of September 1, 2020 at 03:59:50 proxies coverage using sensor availability. Maintenance completeness remains unknown. At 23:00 the day before a midnight split, a one-hour label is censored because its endpoint equals B. A shorter target cannot inherit the 24-hour mask.

Features precede masks. For TP2 and Motor_current, retain x[t−6], the average of seven observations ending now and x[t]−x[t−6]. For readings 1 through 7 the triple is (1,4,6). Reset at segment changes and gaps above 20 seconds. Missing values invalidate dependent features. Sampling is irregular, so six observation offsets do not imply precisely one minute.

## Steps 7–9 · Frozen estimators

Three algorithms × four horizons × two folds × two feature sets × two weighting choices = 96. Each fold 1 model learns from F1. Fold 2 also learns from F2. The F2 token in a model ID means fold 2, whose evaluated event is F3. Compute class costs only after final masking. With N observations and N_c for class c, w_c = N/(2N_c). For 990 negatives and ten positives the costs are approximately 0.505 and 50. XGBoost instead uses 990/10 = 99 for positives, with no second correction.

| Family | Historical implementation | Native AP above prevalence |
|---|---|---:|
| [7 · LR](CODEX_NOTEBOOK_06_STEP_07_REPORT.md) | 32 training-only scalers and regularized linear models, all converged in 11–38 iterations | 8/32 |
| [8 · RF](CODEX_NOTEBOOK_06_STEP_08_REPORT.md) | 100 bootstrap trees, maximum depth 12, minimum leaf 50, square-root feature sampling | 6/32 |
| [9 · XGBoost](CODEX_NOTEBOOK_06_STEP_09_REPORT.md) | 150 CPU histogram rounds, depth 4 and learning rate 0.05 | 10/32 |

**Logistic regression.** Standardize zⱼ = (xⱼ−μⱼ)/σⱼ using frozen training means and scales, with unit scale for constants. Margin s = b + Σβⱼzⱼ. A sigmoid σ(s) = 1/(1+exp(−s)) gives the objective input p. Minimize Σwᵢ[−yᵢ log pᵢ−(1−yᵢ)log(1−pᵢ)] + ‖β‖²/(2C), with C = 1. The L2 penalty shrinks slopes. Store the signed decision margin. Across matched folds 52 of 144 coefficient signs changed. Correlated lags can redistribute coefficients.

**Random forest.** Weighted class proportions p_c determine Gini impurity G = 1−Σp_c². A split reduces impurity by G_parent−(W_L G_L+W_R G_R)/W_parent using weighted child masses. Random feature subsets and bootstrap draws reduce correlation across trees. Average positive leaf shares using the original library. Shared training failures constrain diversity. For F2 through 12 hours, every positive tied at zero in 12 forests.

**Boosting.** Binary logistic loss yields gradient gᵢ = pᵢ−yᵢ and Hessian hᵢ = pᵢ(1−pᵢ), scaled together by any training weight. With zero L1 and λ = 1, a leaf’s quadratic update is −Σgᵢ/(Σhᵢ+λ). Add a shrunken tree Fₘ = Fₘ₋₁ + ηfₘ. Use raw margin Fₘ for ranking. Gain measures improvement in the regularized training objective. Gain, RF impurity and signed LR coefficients have different units.

## Steps 10–12 · Diagnostics and policy

[10 · Diagnostics](CODEX_NOTEBOOK_06_STEP_10_REPORT.md) · [11 · Calibration](CODEX_NOTEBOOK_06_STEP_11_REPORT.md) · [12 · Policy proposal](CODEX_NOTEBOOK_06_STEP_12_REPORT.md)

Average precision sums precision weighted by recall increments over distinct score groups. A tied group enters together. ROC-AUC is P(S₊>S₋) + ½P(S₊=S₋). A constant score has AUC 0.5 and AP equal to local prevalence π with both classes present. Report AP−π and AP/π only on matching support. Of 96 rankings, 24 exceeded prevalence, 12 tied and 60 fell below it. Every 24-hour configuration fell below prevalence, even after aligning timestamps. The last 60 positive rows accounted for 93.56% and 97.58% of unweighted F3 one-hour forest AP.

Grid, random and Bayesian search would repeatedly exploit two dependent outcomes. Defer search until event-aware nested temporal validation is possible. Class weighting changes the training objective and a bounded score does not establish calibration. Calibration requires separate fitting and verification events. No probability mapping was fitted.

The proposed rule uses each configuration’s eligible finite training negatives. Sort ascending, take r = 0.99(n−1) and linearly interpolate between floor(r) and ceil(r). For 98 zeros and two ones the threshold is one. No score strictly exceeds it. This training reference establishes neither exact 1% exceedance nor an industrial episode limit.

## Steps 13–15 · Operational evidence

[13 · Early warning](CODEX_NOTEBOOK_06_STEP_13_REPORT_CLARIFIED.md) · [14 · Formal comparison](CODEX_NOTEBOOK_06_STEP_14_REPORT_CLARIFIED.md) · [15 · Independence](CODEX_NOTEBOOK_06_STEP_15_REPORT.md)

Earlier explicit approval authorized the historical Step 13 development study. Its thresholds and original arrays were preserved. The Step 16 review did not calculate new cutoffs or score real observations. Observed training-negative exceedance ranged from 0.2181% to 1.0001%. Evaluation-negative exceedance ranged from 0.0167% to 9.5883%.

Activate at the first observation spanning at least 30 continuous seconds above threshold. Reset on missingness, gap over 20 seconds, segment or partition boundary, or non-exceedance. With observations at 0, 10, 30 and 40 seconds, continuous exceedance activates at 30. Observed active duration is ten seconds. For onset at 80, lead is 50 seconds. Never credit time before activation or through a gap.

For consecutive eligible same-block endpoints (a,b], exposure contributes max(0,min(b,B−H,G−H)−a). Convert summed seconds to days. Warning coverage is eligible exposure within [f−H,f) divided by H. Exclude zero-coverage events from recall and report them separately. Every observed native window was partial, spanning 85.4120–99.9954% coverage.

A mature activation matches the earliest qualifying onset in (activation,activation+H]. Multiple episodes can match one event. Event recall counts distinct covered hits divided by covered events. Episode precision divides matches by evaluable episodes. Unmatched workload divides unmatched episodes by monitored days. A missing match is not proof of a physical false alarm. Lead equals onset minus earliest matched activation. Sustained duration uses consecutive active endpoints clipped to the window. A miss has undefined lead.

![Native family comparison](reports/failure_prediction/formal_comparison/v1/plots/heatmap.png)

Across configurations, native results comprised 203 matched and 30,085 unmatched episodes, reusing the same histories. F3 detections numbered 7, 8, 6 and 10 of 12 by increasing horizon. Seven detections had zero measured active duration beyond activation. For RF-U-F2-1h-A the 85 true-positive observations refer to F3. RF-U-F2-24h-A first activated 1,306.75 minutes before F3 but sustained at most 49 seconds and generated 40.10 unmatched episodes/day. No candidate demonstrated reliable transfer.

Common-support evaluation reconstructs continuity on the timestamp intersection within fold and horizon. Workload changed in 38 cases. No detection or defined lead changed. The 768 paired contrasts hold remaining grid coordinates fixed. A Pareto member has no alternative at least as good in every comparable objective and strictly better in one. Maximize detection, longest active duration and AP lift while minimizing workload. Restrict lead comparisons to detections. Membership counts were 40 native and 35 shared across local primary frontiers. Missing acceptance costs and dependent events preclude a production winner.

F2 enters the next training history. Thousands of correlated adjacent readings cannot be treated as independent failure trials. Earlier EDA and historical anomaly exposure limit novelty claims. No supervised access to the final partition occurred. The [prospective protocol](reports/failure_prediction/independent_evaluation/v1/prospective_evaluation_protocol.md) requires independent custody, later periods or new assets, verified log completeness, preregistered operating conditions, event-level support, agreed response budgets and external acceptance. Independent validation remains unavailable.

## Step 16 · Frozen package and final engineering evidence

The [reference package](reports/failure_prediction/frozen_inference/v1/review.md) uses verified original joblib bytes and XGBoost native UBJ files. The loader checks the trusted manifest, runtime, paths, bytes, feature schema and class order before inference. A digest establishes consistency only with a trusted reference. Never deserialize a foreign pickle. Preserve per-model, per-stream history across chunks and reset explicitly at new boundaries.

![Warm-up behavior](reports/failure_prediction/frozen_inference/v1/plots/warmup.png)

All 96 models passed a 36-row synthetic comparison across whole batch, single observations and eight chronological chunks. Step 5 eligible features matched exactly on the fixture. Maximum numerical differences were 5.68×10⁻¹⁴ for single versus batch and 4.26×10⁻¹⁴ for chunks versus batch. Strict decisions and episodes agreed. Of 288 warm repeats, 254 were numerically identical. RF showed last-bit variation up to 1.11×10⁻¹⁶. No rounding or threshold relaxation was applied.

![Local engineering times](reports/failure_prediction/frozen_inference/v1/plots/latency.png)

Median warm single observations took 4.12 ms for LR, 39.45 ms for RF and 4.25 ms for XGBoost on this machine. These are synthetic measurements including interface overhead. No latency guarantee follows.

All 96 archived native warning windows reproduced their stored raw flags, activations, matched spans and lead summaries. The 359,784 trace entries include 108 unavailable positions. Complete full-fold historical replay is unavailable because excluded positions and segment IDs outside the windows were not retained in the score arrays. Historical summaries remain sealed rather than reconstructed from assumed continuity.

The current focused run passed 109 tests with zero failures and zero skips. [Verification instructions and limits](CODEX_NOTEBOOK_06_STEP_16_REPORT.md) cover the archived notebook, measured outputs and reference digests. The 16-step engineering audit is complete within this offline evidence scope. It does not confer independent or operational acceptance.

- **REPRODUCIBLE_OFFLINE_RESEARCH_CANDIDATE**
- **NOT_INDEPENDENTLY_VALIDATED**
- **NOT_APPROVED_FOR_PRODUCTION**

Notebook 06 stops here. No new deployment, adaptation, explanation pipeline or subsequent notebook was started.
