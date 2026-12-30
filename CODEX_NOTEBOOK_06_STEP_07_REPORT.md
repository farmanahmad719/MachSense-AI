# Notebook 06 · Step 7 · Logistic Regression

**32/32 completed and reload-verified.** AP exceeded prevalence in 0/16 F2 runs and 8/16 F3 runs. All fits converged in 11.0–38.0 iterations. Oil_temperature changed sign in 10 of 16 matched comparisons.

[Native results](reports/failure_prediction/logistic_regression/v1/results.csv) · [Diagnostics](reports/failure_prediction/logistic_regression/v1/effects.csv) · [Frozen settings](reports/failure_prediction/ranking_protocol/v1/settings.json) · [Comparison](reports/failure_prediction/ranking_comparison/v1/review.md)

## Method

For training-standardized inputs z, the linear decision is s = b + Σ βⱼ zⱼ. The intercept b is the score at the training means. A coefficient gives the signed score change per training standard deviation conditional on the other columns. The sigmoid p = 1/(1 + exp(−s)) enters binary cross-entropy −y log p − (1−y) log(1−p). Minimize the sum of weighted losses plus ‖β‖²/(2C). L2 shrinks slopes and leaves the intercept unpenalized. C is fixed at 1. The LBFGS budget is 1,000 iterations with tolerance 0.0001.

StandardScaler fits unweighted means and population variances exclusively on eligible training rows. It uses unit scale for constant columns. Each JSON stores means, standard deviations, effective scales and intercept. Evaluation uses the frozen transform and decision_function. Correlated lags can destabilize signs.

Step 5 computes features independently on each full side before masks. Seven consecutive observations are needed for temporal inputs. Segment changes and gaps over 20 seconds reset history. Active, unknown, immature and nonfinite rows stay unavailable. The outcome horizon must end strictly before the side boundary. No imputation is used. Eligible counts and event IDs reconcile to Step 5. Availability and minimum window coverage describe input support only.

U gives equal costs. B uses N/(2 N_c) as explicit class weights once after final training masks. These scores are uncalibrated.

## Ranking evidence

A denotes raw inputs and B in the configuration column adds temporal inputs. Lift is AP minus prevalence. Ratio divides AP by prevalence. Constant ROC-AUC is 0.5. Common columns restrict evaluation to the timestamp intersection. Training samples still differ.

|   fold |   hours | configuration   | weight   |   prevalence |      ap |     auc |     lift |   ratio |   common_ap |   common_auc |
|-------:|--------:|:----------------|:---------|-------------:|--------:|--------:|---------:|--------:|------------:|-------------:|
|      1 |       1 | A               | U        |      0.00173 | 0.00137 | 0.41441 | -0.00036 | 0.79275 |     0.00137 |      0.41445 |
|      1 |       1 | A               | B        |      0.00173 | 0.00138 | 0.40724 | -0.00034 | 0.80129 |     0.00139 |      0.40694 |
|      1 |       1 | B               | U        |      0.00173 | 0.00149 | 0.46827 | -0.00024 | 0.86010 |     0.00149 |      0.46827 |
|      1 |       1 | B               | B        |      0.00173 | 0.00140 | 0.41604 | -0.00033 | 0.81106 |     0.00140 |      0.41604 |
|      1 |       6 | A               | U        |      0.01046 | 0.00898 | 0.45864 | -0.00148 | 0.85855 |     0.00899 |      0.45826 |
|      1 |       6 | A               | B        |      0.01046 | 0.00888 | 0.45668 | -0.00158 | 0.84909 |     0.00889 |      0.45631 |
|      1 |       6 | B               | U        |      0.01048 | 0.00909 | 0.46141 | -0.00139 | 0.86735 |     0.00909 |      0.46141 |
|      1 |       6 | B               | B        |      0.01048 | 0.00896 | 0.45971 | -0.00151 | 0.85565 |     0.00896 |      0.45971 |
|      1 |      12 | A               | U        |      0.02114 | 0.01652 | 0.42164 | -0.00462 | 0.78148 |     0.01653 |      0.42121 |
|      1 |      12 | A               | B        |      0.02114 | 0.01642 | 0.42178 | -0.00472 | 0.77688 |     0.01644 |      0.42136 |
|      1 |      12 | B               | U        |      0.02117 | 0.01689 | 0.43305 | -0.00428 | 0.79790 |     0.01689 |      0.43305 |
|      1 |      12 | B               | B        |      0.02117 | 0.01656 | 0.42363 | -0.00461 | 0.78205 |     0.01656 |      0.42363 |
|      1 |      24 | A               | U        |      0.03675 | 0.02437 | 0.31704 | -0.01238 | 0.66310 |     0.02437 |      0.31764 |
|      1 |      24 | A               | B        |      0.03675 | 0.02323 | 0.26792 | -0.01353 | 0.63196 |     0.02321 |      0.26825 |
|      1 |      24 | B               | U        |      0.03672 | 0.02431 | 0.31607 | -0.01240 | 0.66217 |     0.02431 |      0.31607 |
|      1 |      24 | B               | B        |      0.03672 | 0.02299 | 0.25987 | -0.01373 | 0.62614 |     0.02299 |      0.25987 |
|      2 |       1 | A               | U        |      0.00135 | 0.00544 | 0.62224 |  0.00409 | 4.03969 |     0.00566 |      0.62240 |
|      2 |       1 | A               | B        |      0.00135 | 0.00545 | 0.58228 |  0.00411 | 4.05259 |     0.00568 |      0.58249 |
|      2 |       1 | B               | U        |      0.00135 | 0.00560 | 0.60017 |  0.00425 | 4.15700 |     0.00560 |      0.60017 |
|      2 |       1 | B               | B        |      0.00135 | 0.00540 | 0.56094 |  0.00405 | 4.00794 |     0.00540 |      0.56094 |
|      2 |       6 | A               | U        |      0.00810 | 0.00938 | 0.53239 |  0.00128 | 1.15782 |     0.00942 |      0.53252 |
|      2 |       6 | A               | B        |      0.00810 | 0.00753 | 0.45789 | -0.00057 | 0.92918 |     0.00756 |      0.45809 |
|      2 |       6 | B               | U        |      0.00811 | 0.00930 | 0.52618 |  0.00118 | 1.14593 |     0.00930 |      0.52618 |
|      2 |       6 | B               | B        |      0.00811 | 0.00654 | 0.42756 | -0.00157 | 0.80617 |     0.00654 |      0.42756 |
|      2 |      12 | A               | U        |      0.01634 | 0.01661 | 0.50551 |  0.00028 | 1.01708 |     0.01666 |      0.50562 |
|      2 |      12 | A               | B        |      0.01634 | 0.01297 | 0.41130 | -0.00337 | 0.79375 |     0.01299 |      0.41147 |
|      2 |      12 | B               | U        |      0.01636 | 0.01684 | 0.49699 |  0.00049 | 1.02979 |     0.01684 |      0.49699 |
|      2 |      12 | B               | B        |      0.01636 | 0.01208 | 0.38493 | -0.00428 | 0.73850 |     0.01208 |      0.38493 |
|      2 |      24 | A               | U        |      0.03318 | 0.03063 | 0.47158 | -0.00255 | 0.92304 |     0.03071 |      0.47176 |
|      2 |      24 | A               | B        |      0.03318 | 0.02729 | 0.42408 | -0.00589 | 0.82241 |     0.02736 |      0.42430 |
|      2 |      24 | B               | U        |      0.03323 | 0.02983 | 0.45501 | -0.00340 | 0.89780 |     0.02983 |      0.45501 |
|      2 |      24 | B               | B        |      0.03323 | 0.02543 | 0.40240 | -0.00780 | 0.76523 |     0.02543 |      0.40240 |

### Matched AP differences

- Balanced minus unweighted spans -0.004765 to +0.000017 (2 positive).
- Temporal minus raw spans -0.001863 to +0.000373 (8 positive) on native rows and -0.001936 to +0.000361 (7 positive) on shared rows.
- F3 minus F2 spans -0.004479 to +0.006259 (11 positive).

## Diagnostics

![Effects](reports/failure_prediction/logistic_regression/v1/effects.png)

Matched sign reversals across folds (16 comparisons per raw feature, 8 per temporal feature) are TP2 7, H1 2, DV_pressure 7, Reservoirs 0, Oil_temperature 10, Motor_current 6, TP2_prior6 3, TP2_mean7 4, TP2_delta6 2, Motor_current_prior6 2, Motor_current_mean7 4, Motor_current_delta6 5.

Total training took 18.46 s and scoring took 0.40 s. Batch throughput ranged from 11,396,403 to 31,655,721 rows/s. Saved bundles occupied 2,470–2,934 bytes each. Maximum absolute reload difference was 0. The per-run JSON files include parameters, schema, counts, environment, timings and hashes. Model files and evaluation arrays remain under ignored models/failure_prediction/logistic_regression/v1/.

## Verification and limits

[Forecast tests](reports/failure_prediction/ranking_protocol/v1/tests.txt) recorded 33 passed, 0 failed and 0 skipped. They cover chronological masking, leakage, scaling, weights, orientation, metrics, reproducibility, reloads, access and archived evidence. See the [audit](reports/failure_prediction/ranking_comparison/v1/audit.json) and [interview notes](CODEX_NOTEBOOK_06_STEPS_07_09_INTERVIEW_PREP.md).

Only two documented failures ever enter training. Fold 1 learns from F1 and evaluates F2 in May 2020. Fold 2 learns from F1 and F2 and evaluates F3 from June 1 to July 11 exclusive. Each evaluation has one event. Reuse of F2 makes folds dependent. Positive rows are temporally dependent and maintenance-log completeness remains unverified. Earlier EDA exposed aspects of the later record. Ranking under documented labels cannot establish actionable warning reliability. No model is authorized for industrial deployment. No tuning, calibration, alert evaluation, final selection or held-out access occurred.
