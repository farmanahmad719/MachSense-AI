# Notebook 06 · Step 3 · Class imbalance strategy

**Recommendation for mentor review.** Keep an unweighted reference and one class-balanced comparison per algorithm on identical chronological training rows. Treat event balancing as an optional sensitivity analysis. All weights are provisional. No model, horizon or threshold has been selected. The supervised protocol remains **PENDING_HUMAN_APPROVAL**.

[Executed companion notebook](notebooks/06_failure_prediction_step_03.ipynb) · [Weight comparison](reports/failure_prediction/class_imbalance/v1/class_weight_comparison.csv) · [Fold specification](reports/failure_prediction/class_imbalance/v1/weighting_specification.json)

## Evidence and calculation

The [implementation](scripts/imbalance_strategy.py) verifies checksums on the Step 1 proposed folds, event support and horizon counts and the Step 2 eligibility summary. It checks training totals across steps. For the May cut, fit negatives plus May negatives plus extra purged rows exhaust historical training negatives. F1 and F2 separately account for the fit and May positives. The June fold reproduces the entire verified training population. Evaluation counts serve only to reconcile saved aggregates. No evaluation statistic enters the weight formulas.

For each horizon H and cut B use only eligible training rows with t + H < B. Both folds begin February 1, 2020. The May 1 cut trains on F1 and the June 1 cut on F1 and F2. The CSV gives exclusive observation cutoffs. Let N = N₀ + N₁ after exclusion. Unit weights give each row equal influence in the objective. Balanced weights w₀ = N/(2N₀), w₁ = N/(2N₁) give each class N/2 total weight and retain mean weight one. XGBoost’s candidate scale_pos_weight = N₀/N₁ = w₁/w₀ leaves negative weight at one. The relative weighting agrees, but absolute scaling can affect regularization and tree growth.

The one-hour XGBoost ratio falls from 2,131.03 for F1 alone to 1,278.14 with both events. The 24-hour ratios are 99.22 and 59.91. These values describe the retained training samples. They cannot determine a maintenance cost ratio or identify a preferred horizon.

## Event concentration

![Positive weight by event](reports/failure_prediction/class_imbalance/v1/event_shares.png)

Each bar divides the event’s positive rows by all training positives at that horizon. A common positive multiplier cancels. F2 contributes 363 of 661 one-hour rows and 7,466 of 13,767 day-ahead rows. Its share ranges from 54.23% to 54.92% across horizons. Sampling cadence and interruptions affect row counts. The shares do not establish severity or independent information.

For an exploratory alternative keep negative weight w₀ and replace each positive weight with N/(2 E nₑ), where E counts retained events and nₑ counts eligible positives assigned to event e. Use nearest future onset, once per row. Event identity is bookkeeping only. With two events each receives N/4 total weight. At one hour F1 rows would receive 709.32 each and F2 rows 582.31 each. With F1 alone this reduces to ordinary balanced weighting. Blank F2 weights in that fold mean absent. Equal event mass can amplify sparse or poorly observed episodes. It cannot create independent evidence.

## Provisional experiments

- **Logistic Regression** — Compare unit weights with an explicit fold-specific class_weight dictionary. The weighted loss places more emphasis on missed positives. Correlated rows from a single precursor can dominate coefficients.
- **Random Forest** — Compare unit weights with the same fixed class weights across trees. Weights change split impurity and leaf class proportions. Avoid per-bootstrap rebalancing in this comparison so the intended objective stays fixed.
- **XGBoost** — Compare scale_pos_weight of 1 against the fold ratio. Large ratios amplify gradients from positive rows, including mislabeled ones. Never combine the ratio with another class correction.
- **Event sensitivity** — If separately approved, supply the complete event-based sample weights in place of class weighting. Keep any additional class multiplier neutral.

Unweighted learning preserves empirical frequency and provides a baseline, but common normal periods can dominate loss. Balancing may improve sensitivity at the cost of extra false alarms. Neither guarantees calibrated probabilities. Under ideal binary weighted log loss with a true conditional probability p, the optimum is w₁p / (w₁p + w₀(1−p)). Thus a score of 0.5 under balanced loss can correspond to the original positive prevalence. This illustration does not offer a probability correction for fitted trees, event-specific weighting or distribution shift. Treat outputs as scores. Assess future performance on untouched, unweighted chronological exposure under the pending protocol.

## Recalculation and temporal safeguards

After the chronological split and maturity purge, remove active or censored labels. Apply fold-local feature availability, segment resets, warm-up and quality rules. Validate binary targets, align keys and recount each surviving class and event for each horizon and feature set. Recalculate all weights from those training counts alone and record exclusions, support and the feature mask version. If either class disappears, stop that fold. Explicitly flag disappearing events and review fold validity before any fit. Never substitute global weights. Historical labels remain conditional on provisional log coverage.

Random oversampling repeats correlated precursor rows without adding events. Before splitting it can place duplicates across folds. SMOTE can interpolate incompatible operating states, switch values or lag histories, and future neighbors can leak across cuts. Shuffled undersampling can discard rare normal transitions and distort time exposure or lag construction. Training-only row removal after causal feature construction need not leak, but still changes the reference population. Preserve complete chronological evaluation streams and natural alert workload.

## Verification

[12 synthetic checks](reports/failure_prediction/class_imbalance/v1/automated_tests.txt) passed with zero failures or skips. They cover class mass, relative weights, missing and invalid targets, empty and single-class inputs, event mass and recalculation after filtering. Run from the repository root with the Step 1 Python environment.

```powershell
& ~/anaconda3/python.exe -B -m unittest discover -s tests -p test_imbalance_strategy.py -v
```

The companion notebook preserves both earlier notebook hashes. Its code cells use saved aggregate evidence only. No datasets, model fitting, sampling, calibration or performance-based selection were involved. Stop at Step 3 for mentor review.
