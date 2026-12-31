# MachSense AI · Notebook 08 · Frozen-model explanations

## Executive summary

The review explains **2,093 model–observation pairs across all 104 frozen models**. A pair is a model applied to a sampled timestamp. Many pairs reuse the same observation. All 99 additive adapters passed numerical checks. The two maximum-based detectors and three isolation detectors have different fidelity tests. No method supplies a verified mechanical diagnosis.

At the first matched Global activation before F3, DV_pressure drove a score of 5.4721 against a cutoff of 3.1443. Six seconds before onset, the same channel measured 6.7118 global standard deviations but 2.3221 conditional deviations. Changing the reference can change the apparent severity without any change in the physical observation.

All 48 supervised candidates missed F2. Retrospective explanations leave those misses intact. The eight primary anomaly detectors still have three F3 hits and the 48 F3 forecasts still have 31. No matched forecast pair detected both. Historical maintenance coverage remains uncertain. Global remains reference and IF-C and PCA-C remain provisional challengers.

[Working notebook](../../../notebooks/08_explainable_ai.ipynb) · [Architecture](architecture.md) · [Method cards](method_cards.md) · [Output contract](contract.md) · [Integrity audit](../../audits/explainable_ai/08_v1.md)

## 1. Design and sampling

The [registry](../../../reports/explainable_ai/v1/explainability_registry.json) records exact feature order, role, model identity, threshold, input precision and explanation space. The forecast registry points to the training-normal threshold dictionary and relevant scaler. Anomaly cutoffs retain the primary validation-normal calibration and recorded diagnostic budget values. Only primary activations are sampled.

Selection preceded scoring. Seed 807 controls state-enriched normal draws and random replacement controls. Anomaly samples use June 1 to July 11, 2020, excluding the endpoint. Forecast fold 1 trains from February 1 until May 1 and evaluates May on F2. Fold 2 includes May in training and evaluates F3 in the June development interval. F2 in a model ID means fold 2. It refers to evaluation on F3.

Each model has 19 shared observations within its source and event. Eight are shuffled normal rows selected for distinct switch states, then filled from the remaining seeded order. They have no documented active or imminent 24-hour failure and precede onset by over a day. Eleven select the last complete observation in each lead interval (lower, upper] minutes. Edges are 1,440, 720, 360, 180, 60, 30, 15, 10, 5, 2, 1 and 0. Earlier bands can fall outside a short forecast horizon. They supply context only. No interpolation fills gaps.

Add at most one retained matched and one unmatched primary native activation per ID, choosing earliest on complete support. One activation coincided with a band sample and retained both its shared role and episode ID. There are 34 matched and 84 unmatched sampled activations. The nearest case minimizes absolute threshold margin within each bounded sample. No exhaustive proximity search was conducted. State-enriched normals and activation-enriched records are unsuitable for estimating monitored frequencies.

Explicit references use two disjoint 32-row draws per input representation from February–March training. Anomaly draws require documented normality. Forecast draws use complete history without evaluation labels. The [background register](../../../reports/explainable_ai/v1/background_registry.json) records exact timestamps, state coverage, mask, seed and digests. Marginal medians use the training mode for binary channels. Such a composite may be off the telemetry manifold. The primary tree explanations use internal path statistics and no external background.

Stage A covers identities and intrinsic structure. Stage B covers all local cases and within-model summaries. Stage C uses Global, State, IF-C, PCA-C and unweighted 1 h temporal B from each forecast family and fold. Secondary tests use the first eight shared normal cases. This choice limits event-specific robustness claims.

## 2. Global statistical attribution

For channel j, subtract frozen mean μⱼ and divide by positive scale σⱼ. The score is the largest |zⱼ|. Sorting absolute values gives first and second place. Their difference measures dominance. The first schema position resolves equal maxima. Standardization amplifies measurement noise on nearly constant channels. Correlation can make several large deviations describe one regime. The maximum ignores secondary magnitudes once the driver is fixed.

Global episode 33 activated at 09:50:49 on June 5. DV_pressure was +5.4721 Z and the next magnitude was 2.5618, a gap of 2.9103. The sampled unmatched activation also had DV_pressure as driver at +4.3402. The identity of a leading channel alone cannot distinguish outcomes.

## 3. State-conditioned attribution

Encode COMP, DV_eletric, Towers, MPG, LPS and Pressure_switch in that order from most to least significant bit. A supported state needs at least 1,000 reference rows. A channel requires finite parameters and scale above 10⁻⁶. Invalid digital keys, unseen or rare states use global values. Invalid supported scales fall back channel by channel. The local score is max |(x−μₛ)/σₛ| after selection.

Six of 20 sampled State cases had rare-state fallback. This rate reflects deliberate regime enrichment. At 09:59:54 the 011001 reference had 51,831 rows, DV_pressure mean 0.4631 and scale 0.7842. Its +2.3221 Z was also the largest conditional magnitude. Both reference selection and the higher frozen State cutoff of 11.5849 matter. Neighboring samples include 010001 and 011001. These snapshots do not identify exact transition times. A switch bit indicates the selected reference regime without establishing the cause.

## 4. Isolation Forest

If a leaf contains m observations, effective path length is traversed splits plus the expected residual search length c(m). For m > 2 the installed estimator uses 2[ln(m−1)+γ]−2(m−1)/m, with c(1)=0 and c(2)=1. Averaging effective lengths before exponentiation gives 2^(−mean(h)/c(max_samples)). This equals the historical negative score_samples convention. Offset-adjusted decision scores are excluded. Across sampled rows, mean effective depths were 11.82, 11.45 and 12.90 for A, B and C. Split frequency and early use describe path structure.

For replacement set J, Δ = A(x) − A(x with J replaced). A positive value means that specific edit lowered the score. Joint replacement of one sensor's representations measures a different nonlinear contrast from adding independent edits. IF-C's first matched activation at 21:07:42 on June 4 had Motor_current_lag_6 as largest absolute individual effect, Δ = −0.02372. The replacement raised the score. Calling this a positive driver would reverse its meaning. The H1 channel ranked first by average absolute IF-C replacement effect on shared cases. Internal isolation-tree SHAP was deliberately excluded because exponential path normalization changes the explained quantity.

## 5. PCA residuals

With frozen standardized input z, PCA center m and k orthonormal rows V, scores are (z−m)Vᵀ. Inverse projection is m + (z−m)VᵀV. The adapter calls transform and inverse_transform, zeroing only coordinates beyond the recorded retained dimension. Whitening is off. It checks against the historical reduction order. For residual e, SPE = eᵀe and MSE = Σ eⱼ²/d. Each eⱼ²/d is an exact additive term. Percentages divide by SPE and remain missing at zero.

A, B and C retain 4, 7 and 11 components explaining 96.40%, 97.48% and 95.16% of fitted variance. Large loadings describe represented variation. Large residuals describe departure from that representation. PCA-C first matched at 01:07:47 on June 5. TP2_ema_deviation_30 contributed 0.05850 standardized MSE, the largest term then. Across the shared sample H1 led mean residual importance. This illustrates why a local precursor and the global ranking can differ.

## 6. Logistic regression

For standardized input z, the margin b+βᵀz equals b+βᵀr+Σβⱼ(zⱼ−rⱼ) by adding and subtracting βᵀr. The primary reference is standardized zero and the alternative uses scaled training medians. exp(βⱼ) is the fitted conditional odds multiplier per standard deviation with other inputs fixed. The stored operational score is uncalibrated. Coefficients are sensitive to changing scaling and correlated history.

Across 16 matched fold pairs there were 52 coefficient sign reversals in 144 shared coordinates. Counts ranged from zero to nine per pair. The comparison table repeats reversal counts alongside two ranking views. Use one view when summing. Sign changes describe fitted relationships under different histories.

## 7. Random Forest

The adapter verifies class order [0,1] and checks the positive output against the mean of individual tree predictions. Weighted fitting can alter partitions and normalized weighted class mass at leaves. Comparing different fitted forests cannot isolate a pure leaf reweighting mechanism. Impurity importance aggregates training split reductions and can favor features with many possible cuts. Correlated predictors can substitute for each other.

For RF-B-F1-1h-B the saved positive-class weight was 1,064.61 versus a negative weight of 0.5002. Its first tree had eight leaves and maximum positive leaf score 0.99367. The corresponding unweighted first tree had seven leaves and maximum 0.06867. The structures differ as well as the fitted scores.

RF-U-F1-1h-B produced a single distinct vector of positive tree outputs on the bounded sample. Its historical evaluation modal share was 99.9614% with 209,739 threshold equalities. Repeated leaf-score combinations explain sample ties without establishing identical paths across the population. Local SHAP values can still vary because coalition paths differ.

## 8. Boosted trees

All 32 UBJ classifiers retain binary:logistic and their ordered feature names. Operational output uses the raw margin. Boosting adds tree leaf outputs to the initial margin. Native prediction contributions provide one bias column already incorporating the reference offset. Add it exactly once. Split weight counts usage, gain and cover average split improvement and Hessian mass, and totals sum them. Missing split features have zero structural usage. The native adapter checks n × (d+1) and compares against output_margin=True.

## 9. Shapley methods and fidelity

For a random order of d features, the chance that exactly S precedes feature j is |S|!(d−|S|−1)!/d!. Averaging v(S∪{j})−v(S) over all such predecessor sets gives φⱼ. Along each ordering, successive increments telescope to v(N)−v(∅). Averaging therefore preserves local accuracy. A feature with zero marginal effect in every coalition receives zero. Increasing every marginal effect cannot reduce its value. Missingness in this game concerns withheld features. Invalid telemetry follows the separate input policy.

Enumerating subsets costs exponentially many coalition evaluations. TreeSHAP exploits path structure. A standard bound is O(TLD²) for T trees, L leaves and maximum depth D. Path-dependent coalitions average unavailable branches using internal training path mass. Interventional estimates average model outputs with omitted coordinates drawn together from supplied training rows. They may break dependence with retained coordinates. Neither game identifies a physical intervention.

| Primary adapter | Models | Cases | Maximum absolute error | Limit |
|---|---:|---:|---:|---:|
| PCA scaled MSE | 3 | 61 | 4.44e−16 | 1e−10 |
| LR margin | 32 | 644 | 8.53e−14 | 1e−10 |
| RF positive-class score | 32 | 641 | 2.33e−12 | 1e−7 |
| XGB margin | 32 | 645 | 7.92e−6 | 2e−4 |

Error is |score−base−Σterms|. Double-precision linear algebra has tighter tolerances than the native boosted float32 path. The alternative interventional tree maximum was 5.38e−6. No approximation option was enabled. The two maximum rules passed reconstruction at 1e−12 and isolation path normalization at 1e−10. Their additive errors remain null.

## 10. Global attribution and interactions

Within each population, mean absolute contribution is Σ|φᵢⱼ|/N. Median, tenth and ninetieth percentiles, signed mean and positive/negative fractions retain distribution information. Shared rows, precursor windows, activations and regimes overlap. Never sum strata. Only within-model ranks or normalized shares support comparisons across output units.

Four representative tree models supplied interactions on eight normal cases each. Symmetric matrices sum by row to the corresponding feature contributions. Diagonal entries are main effects. Each off-diagonal cell carries half of the pair term under the symmetric convention. In XGB-U-F2-1h-B the largest off-diagonal mean magnitude was 0.332 margin units for Reservoirs and Oil_temperature. Their 64-row training correlation was 0.392. This is a model interaction under path assumptions.

## 11. Local explanations and historical alerts

Score margin is score minus the frozen cutoff. Equality is inactive. Historical activation required 30 continuous seconds above cutoff. A gap over 20 seconds, a segment change, unavailable score or non-exceedance resets progress. Sampled rows cannot establish persistence. Only retained native episode records populate activation and episode IDs. Unknown status stays null.

Across F2 in-horizon samples there were 340 below-cutoff and 104 equal pairs. No sampled pair exceeded. Full historical window summaries show eight raw exceedance rows across three balanced XGB temporal configurations at 1, 6 and 12 h, with zero active rows. The sample misses those isolated opportunities. Aggregates cannot identify each exact reset. F2 warning coverage ranged from 85.412% to 99.995%. A missed onset remains a miss.

## 12. Temporal provenance and grouping

The [provenance table](../../../reports/explainable_ai/v1/feature_provenance.csv) traces each ordered input to a sensor and formula. The stored anomaly segment features include six-row changes and lags, trailing one-minute means and five-minute sample deviations, span-30 causal EMA departures and deviations from earlier five-minute medians. The forecast B interface uses the current six channels plus lag six, seven-row mean and six-row difference for TP2 and Motor_current. Seven consecutive observations must be available on the same side and segment with gaps ≤20 seconds. Labels never enter the score vector.

For additive methods, the signed family sum Φ equals Σφⱼ within a sensor. Absolute net |Φ| ≤ Σ|φⱼ| by the triangle inequality. Their difference shows cancellation. PCA terms cannot cancel. Isolation groups use joint replacement. For temporal candidates the median temporal share across normal and precursor summaries at 1/6/12/24 hours was 39.6/33.8/35.6/19.6% for LR, 48.0/47.1/45.9/36.8% for RF and 43.5/31.0/35.5/26.8% for XGB. These are absolute feature shares before grouping.

## 13. Robustness and faithfulness

Identical repeats gave zero maximum change across 2,093 vectors. Spearman uses average tied ranks. Kendall tau-b discounts ties. Top-three membership includes all ties at the boundary. Jaccard divides intersection size by union size. All-zero vectors have undefined agreement. Constant nonzero ranks have undefined correlation.

Across two training references, 54 of 56 feature Jaccards were defined. The median was 0.50 and median Spearman was 0.885. Median sensor Jaccard was also 0.50 on 46 defined comparisons. Grouping did not uniformly stabilize rankings. IF-C lower versus upper quartiles yielded median Spearman 0.648. Small TP2 perturbations of 0.001 training standard deviations gave median overlap 1.0. State's largest observed feature change was 0.0254 Z. These tests cover a single direction and selected normal rows.

Median feature-rank correlations across matched contrasts were 0.863 for weighting, 0.783 for horizon, 0.714 for feature set, 0.441 for family and 0.331 for fold. Fold changes also change observations. Set comparisons use common names. Family changes can alter both model and attribution method.

For each deep representative, compare eight original scores with high, low, seeded random and whole-family replacements. Global mean absolute changes were 2.045, 0, 0.139 and 2.045 Z respectively. State gave 2.428, 6.084, 0 and 2.428. Replacing a low-ranked input can create a new maximum under a narrow conditional scale. RF-U-F1-1h-B had no change under these controls. IF-C's high-feature control uses the same intervention that defined the ranking, making the advantage partly circular. These 320 edits test reference-specific score sensitivity. They cannot validate maintenance actions.

## 14. Precursor review

At six seconds before F3, RF-U-F2-1h-B assigned 48.4% of absolute net sensor attribution to DV_pressure and exceeded its cutoff by 0.000701. XGB-U-F2-1h-B also led with DV_pressure at 32.4% but sat 1.395 margin units below cutoff. It had already detected the event historically. The last sample cannot stand in for the full timeline. In the final F2 sample the RF counterpart tied its cutoff with TP2_mean7 the largest TP2-family term. Its XGB counterpart was 2.933 margin units below cutoff.

Seven late processed samples per event spanned three states each. Relative to the February–March reference median, mean DV_pressure shifts were +1.245 and +1.294 recorded units for F2 and F3. Oil_temperature shifts were +12.48 and +12.00, Motor_current +4.60 and +4.04. Operating regime, seasonal effects, sensor drift and recovery status are plausible alternatives. The samples are not matched controls. Cross-model agreement is descriptive because sensors and histories overlap. The eight anomaly detectors were evaluated only for F3. F2 belongs to their training period.

Level 1 records observed behavior. Level 2 explains model response. Level 3 requires independently adjudicated mechanical evidence and remains unavailable. Weak 24-hour rankings can coexist with locally coherent explanations. IF-C's six matches preceded one event and its longest observed warning lasted 258 seconds. A long lead alone does not establish an actionable interval.

### Owner investigation checklist

- Reconcile acquisition clocks, sampling gaps, unit conversions and sensor calibration records.
- Compare pressure, current, oil temperature and switching sequences against comparable operating regimes.
- Inspect acquisition and state-encoding changes, sensor replacements and maintenance recovery boundaries.
- Verify documented onset, action, release time and log completeness with the custodian.
- Ask a qualified engineer to compare the evidence against independent inspection findings and record conflicting evidence.
- Require approved human procedures for any response. No automatic shutdown or repair follows from this review.

## 15. Interface, resources and reproduction

[The contract](contract.md) defines abstention, score units and provenance. The [coverage matrix](../../../reports/explainable_ai/v1/explainability_coverage_matrix.csv) gives all 104 statuses. Repeated evaluations cover every model. Interaction, background and replacement coverage differ.

| Family | Median score ms/row | Median explanation including score ms/row | Median explanation rows/s |
|---|---:|---:|---:|
| Global | 0.071 | 0.094 | 10,635 |
| State | 0.194 | 0.316 | 3,164 |
| IF | 0.423 | 1.968 | 508 |
| PCA | 0.072 | 0.159 | 6,301 |
| LR | 0.107 | 0.160 | 6,260 |
| RF | 0.702 | 3.256 | 311 |
| XGB | 0.100 | 0.189 | 5,294 |

Timing divides preloaded batch wall time by 19–21 cases. It includes adapter checks and attribution through group construction, excluding final serialization, file reads and plotting. Shared imports, initialization and a single batch per model limit portability. RSS is a process snapshot, not incremental memory. Stage 4 ended around 254 MiB. No streaming latency guarantee follows.

Use the existing Anaconda 3.13.5 environment at the repository root.

```powershell
& "$HOME\anaconda3\python.exe" -B -m scripts.verify_xai
& "$HOME\anaconda3\python.exe" -B -m unittest discover -s tests -p test_explainability.py -v
```

In an authorized clean workspace with verified history and development inputs, use the build procedure in [architecture](architecture.md). Preserve existing v1. The [audit](../../audits/explainable_ai/08_v1.md) distinguishes deterministic reproduction from environment-specific timing.

## Inventory and figures

[Artifact manifest](../../../reports/explainable_ai/v1/artifact_integrity_manifest.json) indexes the notebook, code, tests, technical reports and bounded evidence. The sampling and background registers link to input digests. Model-family tables retain intrinsic statistics. Local, feature and sensor tables retain bounded summaries. Timing, robustness, activation and event tables support the analyses above. Detailed matrices and local contracts stay in ignored storage.

[Figure index](figures.md) describes all exported panels and their interpretation. No model selection, threshold revision or operational release follows from the results.
