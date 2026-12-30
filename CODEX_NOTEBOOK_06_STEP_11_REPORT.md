# Step 11 · Probability calibration feasibility

**Defer calibration and independent verification.** Publish only the [uncalibrated failure-ranking contract](reports/failure_prediction/steps_10_12/v1/output_contract.json). No empirical calibration statistics, fitted mappings or probability claims were produced.

## Score semantics

A ranking score orders eligible observations for one model, horizon and version. LR emits a signed linear decision margin after training-only scaling. XGBoost emits the raw sum of boosted contributions including the base margin. The sigmoid p = 1 / (1 + exp(−z)) maps a margin to (0,1) and preserves order in exact arithmetic. RF averages positive-class shares from tree leaves, possibly weighted. A bounded number alone gives no frequency guarantee.

For a calibrated output p, observations assigned a similar p should experience the specified documented outcome within the horizon at approximately that frequency in the target population. This requires consistent observation timing, eligibility and label ascertainment. Actual failures may differ from documented outcomes.

## Mathematical criteria for future use

- Brier = Σ(pᵢ − yᵢ)² / N. Mean squared probability error reflects both separation and reliability.
- Binary log loss L = −Σ[yᵢ log(pᵢ) + (1−yᵢ) log(1−pᵢ)] / N. Confident errors receive large penalties. An impossible assigned outcome has infinite theoretical loss.
- A reliability diagram groups forecasts and plots observed outcome frequency against mean forecast. Show support and independent event counts per bin. Empty bins provide no estimate.
- Expected calibration error ECE = Σ_b (n_b/N) |mean(y_b) − mean(p_b)| over nonempty bins. Bin choices affect the result and large low-risk bins can obscure sparse high-risk regions.
- Platt scaling estimates a sigmoid σ(a s + b) on separate scores and labels. Isotonic regression estimates a monotone step function with fewer shape assumptions and greater sensitivity to sparse data. Neither method creates independent events.

With positive and negative weights w₁ and w₀, minimizing conditional weighted log loss ideally targets w₁π / [w₁π + w₀(1−π)] for underlying incidence π. This illustrates why balanced costs can alter the apparent base rate. Finite capacity, regularization and tree partition changes can also alter rankings. A theoretical odds correction cannot guarantee calibration after regime or prevalence shifts.

## Evidence needed

Only F1 and F2 enter training. F2 and F3 each supply one evaluation event, with F2 later reused. A calendar split could reserve a single event for mapping but would give little independent score-range support and no convincing subsequent verification. Thousands of adjacent positives still describe one failure trajectory. Both evaluation events have already been inspected. Reliability bins would describe these particular trajectories with misleading apparent sample size.

Collect additional independent, consistently logged failures across operating regimes. Separate chronological model fitting, calibration and later verification. Keep event windows intact and horizon-specific, preserve missingness, report event-level uncertainty and reassess transfer under drift. No defensible minimum event count can be inferred here.

## Output and tests

The identifier binds family, weighting, fold, horizon and feature set. Each record carries model version, horizon in hours, score type, availability and calibration status. A finite zero remains available. Unavailable observations require null, never a substituted low value. Margins can be negative. Compare scores only within a fixed model version.

[Four synthetic contract tests](reports/failure_prediction/steps_10_12/v1/tests_11.txt) passed, 0 failed, 0 skipped. They cover missingness, ranges, signed margins and inconsistent metadata.
