# Step 10 · Ranking robustness and optimization feasibility

**Defer optimization.** The most striking one-hour result depends on a small part of one event. It cannot support selecting a configuration.

## Evidence and method

The archive-aware verifier passed before implementation. The Step 9 audit, frozen parameters, post-mask weights, event assignments, chronological maturity, ordered schemas, counts and hashes verified for 3 families × 4 horizons × 2 folds × 2 sets × 2 weights. [Artifact digests](reports/failure_prediction/steps_10_12/v1/artifact_hashes.json) cover 96 estimators, 32 scalers and 96 saved evaluation arrays. Model files were hashed without deserialization. Ranking checks used stored scores only. Recomputed AP and ROC area matched native and timestamp-aligned results to absolute tolerance 1e−12.

The [score audit](reports/failure_prediction/steps_10_12/v1/scores.csv) includes class-specific and overall extrema and quantiles, distinct values at stored precision and after rounding to four decimals, repeated rows (every member of a nonsingleton group), number of tie groups, modal value and class counts. A 99% modal share flags concentration for description only. No ranking was constant. Twelve met this flag.

![Exact tie concentration](reports/failure_prediction/steps_10_12/v1/ties.png)

## Why the forest results differ

On F2, all twelve forests through 12 hours had 22–28 exact values. Zero occupied 99.948–99.972% of rows, including every positive. All higher scores belonged to negatives. Recall first increases when the full zero group enters, giving AP equal to prevalence. Negatives above zero account for the small ROC deficit below 0.5. Rounding conflates other values but cannot explain the zero mass.

On F3, the one-hour forests had 78,933–156,900 distinct scores. Unweighted A and B yielded AP 0.074353 and 0.109782 against prevalence near 0.00135. With identical evaluation timestamps their AP was 0.074355 and 0.109782. Balanced A and B yielded 0.002584 and 0.002038 on native rows. ROC area actually decreased from 0.779 to 0.698 for unweighted A to B. Strong retrieval in a small region can coexist with weaker ordering across all positive-negative pairs.

For each positive i, compute precision among all observations scoring at least its stored value, including its entire tie. AP equals the mean of these precisions. [Six chronological blocks](reports/failure_prediction/steps_10_12/v1/forest_blocks.csv) partition the 363 positives without changing ranks. The final 60 rows (09:50:09–09:59:54 on June 5) supplied 93.56% of unweighted A and 97.58% of unweighted B AP. The corresponding balanced shares were 16.98% and 17.42%. These are contributions to a ranking statistic. No warning time was measured.

## Why 24 hours fell below prevalence

All 24 configurations had native AP/prevalence between 0.5862 and 0.9230 and ROC area between 0.2108 and 0.4716. Common-support ratios remained below 0.925. The positive ranks were systematically crowded by negatives. This persists across families and is distinct from the short-horizon forest ties.

![Contribution by position in the documented positive window](reports/failure_prediction/steps_10_12/v1/bands.png)

[Window decomposition](reports/failure_prediction/steps_10_12/v1/ap_components.csv) uses the same full-cohort precision at each positive rank. In the 12–24 hour band even the largest mean precision was 0.02635 for F2 and 0.03036 for F3, below local prevalence near 0.0367 and 0.0332. The last hour also ranked poorly on F2. Extending labels to ordinary operation well before failure could dilute precursor information. The arrays establish the ordering deficit but cannot identify the mechanism.

## Matched comparisons and transfer

[Paired contrasts](reports/failure_prediction/steps_10_12/v1/matched.csv) hold all other grid coordinates fixed. Median differences in AP minus prevalence follow. Common support intersects A and B within each fold and horizon. Training populations still differ. Across events and horizons the outcome or cohort changes, so these are descriptive shifts only.

| Contrast | Native | Shared |
|---|---:|---:|
| RF minus LR | +0.000423 | +0.000423 |
| XGB minus LR | +0.000125 | +0.000113 |
| XGB minus RF | −0.000531 | −0.000530 |
| Temporal minus raw | 0.000000 | −0.000010 |
| Balanced minus unweighted | −0.000104 | −0.000104 |
| F3 minus F2 | +0.003382 | +0.003379 |
| 6h minus 1h | −0.001459 | −0.001466 |
| 12h minus 6h | −0.002843 | −0.002848 |
| 24h minus 12h | −0.005823 | −0.005797 |

A retained 100% of eligible evaluation rows and B retained 99.846–99.867%. [Fold stability](reports/failure_prediction/steps_10_12/v1/stability.csv) compares absolute within-model diagnostic ranks. LR reversed 52 of 144 coefficient signs and changed its largest absolute coefficient in 15/16 pairs. RF and XGB changed their leading feature in 5 and 0 pairs. Median rank correlations were 0.145, 0.766 and 0.700 respectively. Stable top gain alone does not imply transfer. Correlated features can redistribute importance.

[Recovery evidence](reports/failure_prediction/steps_04_06/v1/recovery.csv) shows same-segment readings four seconds after F2 ended and six seconds after F1. This documents proximity, not a confirmed recovery effect. Changes in loading, temperature or restart behavior could encode an event-specific regime. Stored scores lack regime annotations. Fold 2 adds F2 training history while changing the evaluation event, preventing attribution to either alone.

## Resource and design decision

Recorded medians across 32 fits per family, without new benchmarks.

| Family | Fit seconds | Rows/s | Bundle bytes | Complexity |
|---|---:|---:|---:|---|
| LR | 0.502 | 19,735,880 | 2,702 | 6 or 12 slopes, intercept, scaler |
| RF | 18.922 | 660,411 | 2,572,313 | 100 trees, depth capped at 12 |
| XGB | 2.028 | 1,919,943 | 201,475.5 | 150 sequential rounds, depth capped at 4 |

Grid search enumerates combinations. Random search samples a specified distribution. Bayesian optimization uses a surrogate and acquisition rule to choose subsequent trials. Each can exploit noise when many candidates reuse the same outcomes. The apparent best validation result then overstates generalization.

Nested chronological validation would select settings within earlier expanding windows, refit preprocessing only inside each training side and assess once on later untouched outer events. Event-aware splits must keep each event and its dependent warning rows together, respect maturity and include multiple independent failures across regimes. F1 alone offers no inner transfer test. F2 is reused and both F2 and F3 have already informed diagnostics. Additional independent documented failures and untouched outer windows are needed. No search or selection was performed.

[Step 10 tests](reports/failure_prediction/steps_10_12/v1/tests_10.txt) passed 5, failed 0, skipped 0.
