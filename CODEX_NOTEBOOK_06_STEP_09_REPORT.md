# Notebook 06 · Step 9 · XGBoost

**32/32 completed and reload-verified.** AP exceeded prevalence in 5/16 F2 runs and 5/16 F3 runs. Among the six raw columns, Oil_temperature had the largest mean importance in fold 1 and Oil_temperature in fold 2. These associations do not establish mechanical causes.

[Native results](reports/failure_prediction/xgboost/v1/results.csv) · [Diagnostics](reports/failure_prediction/xgboost/v1/effects.csv) · [Frozen settings](reports/failure_prediction/ranking_protocol/v1/settings.json) · [Comparison](reports/failure_prediction/ranking_comparison/v1/review.md)

## Method

Boosting builds trees sequentially. F_m(x) = F_(m−1)(x) + ηf_m(x), with η = 0.05. For binary logistic loss at margin F, p = sigmoid(F), gradient g = p − y and Hessian h = p(1−p). Positive weighting multiplies both derivatives. With summed gradients G and curvature H, a leaf’s quadratic approximation gives weight −G/(H + λ) when α = 0. Each tree seeks a regularized reduction of the preceding objective. Shrinkage limits each update without guaranteeing better evaluation ranking.

CPU histogram training uses 256 bins, depth 4, child Hessian minimum 10, λ = 1, γ = 0, full rows and columns, seed 42 and two workers. No evaluation set or early stopping enters fitting. Ranking uses raw margins from the reloaded native UBJ model. Gain averages objective reduction per split using that feature. Unused features display zero. Gain, normalized forest impurity decrease and signed LR coefficients have different units and cannot be compared by magnitude.

Step 5 computes features independently on each full side before masks. Seven consecutive observations are needed for temporal inputs. Segment changes and gaps over 20 seconds reset history. Active, unknown, immature and nonfinite rows stay unavailable. The outcome horizon must end strictly before the side boundary. No imputation is used. Eligible counts and event IDs reconcile to Step 5. Availability and minimum window coverage describe input support only.

U gives equal costs. B uses negative count divided by positive count as scale_pos_weight once after final training masks. These scores are uncalibrated.

## Ranking evidence

A denotes raw inputs and B in the configuration column adds temporal inputs. Lift is AP minus prevalence. Ratio divides AP by prevalence. Constant ROC-AUC is 0.5. Common columns restrict evaluation to the timestamp intersection. Training samples still differ.

|   fold |   hours | configuration   | weight   |   prevalence |      ap |     auc |     lift |    ratio |   common_ap |   common_auc |
|-------:|--------:|:----------------|:---------|-------------:|--------:|--------:|---------:|---------:|------------:|-------------:|
|      1 |       1 | A               | U        |      0.00173 | 0.00162 | 0.43565 | -0.00011 |  0.93795 |     0.00162 |      0.43592 |
|      1 |       1 | A               | B        |      0.00173 | 0.00175 | 0.48835 |  0.00002 |  1.01299 |     0.00175 |      0.48865 |
|      1 |       1 | B               | U        |      0.00173 | 0.00163 | 0.39270 | -0.00010 |  0.94086 |     0.00163 |      0.39270 |
|      1 |       1 | B               | B        |      0.00173 | 0.00173 | 0.49205 |  0.00000 |  1.00132 |     0.00173 |      0.49205 |
|      1 |       6 | A               | U        |      0.01046 | 0.01005 | 0.45338 | -0.00041 |  0.96043 |     0.01006 |      0.45365 |
|      1 |       6 | A               | B        |      0.01046 | 0.01047 | 0.48823 |  0.00001 |  1.00125 |     0.01049 |      0.48852 |
|      1 |       6 | B               | U        |      0.01048 | 0.00962 | 0.44577 | -0.00086 |  0.91797 |     0.00962 |      0.44577 |
|      1 |       6 | B               | B        |      0.01048 | 0.01045 | 0.49427 | -0.00002 |  0.99775 |     0.01045 |      0.49427 |
|      1 |      12 | A               | U        |      0.02114 | 0.02000 | 0.44339 | -0.00114 |  0.94617 |     0.02004 |      0.44368 |
|      1 |      12 | A               | B        |      0.02114 | 0.02123 | 0.48396 |  0.00009 |  1.00411 |     0.02126 |      0.48421 |
|      1 |      12 | B               | U        |      0.02117 | 0.02452 | 0.55152 |  0.00335 |  1.15819 |     0.02452 |      0.55152 |
|      1 |      12 | B               | B        |      0.02117 | 0.02111 | 0.49227 | -0.00006 |  0.99720 |     0.02111 |      0.49227 |
|      1 |      24 | A               | U        |      0.03675 | 0.02173 | 0.22158 | -0.01502 |  0.59132 |     0.02170 |      0.22106 |
|      1 |      24 | A               | B        |      0.03675 | 0.02191 | 0.22650 | -0.01484 |  0.59616 |     0.02188 |      0.22613 |
|      1 |      24 | B               | U        |      0.03672 | 0.02153 | 0.21081 | -0.01519 |  0.58625 |     0.02153 |      0.21081 |
|      1 |      24 | B               | B        |      0.03672 | 0.02233 | 0.24465 | -0.01439 |  0.60802 |     0.02233 |      0.24465 |
|      2 |       1 | A               | U        |      0.00135 | 0.02025 | 0.77455 |  0.01890 | 15.04548 |     0.02025 |      0.77444 |
|      2 |       1 | A               | B        |      0.00135 | 0.00822 | 0.71518 |  0.00687 |  6.10715 |     0.00822 |      0.71507 |
|      2 |       1 | B               | U        |      0.00135 | 0.01435 | 0.70963 |  0.01300 | 10.64913 |     0.01435 |      0.70963 |
|      2 |       1 | B               | B        |      0.00135 | 0.00528 | 0.68965 |  0.00394 |  3.92146 |     0.00528 |      0.68965 |
|      2 |       6 | A               | U        |      0.00810 | 0.00884 | 0.48597 |  0.00074 |  1.09105 |     0.00884 |      0.48573 |
|      2 |       6 | A               | B        |      0.00810 | 0.00764 | 0.46166 | -0.00046 |  0.94272 |     0.00764 |      0.46140 |
|      2 |       6 | B               | U        |      0.00811 | 0.00687 | 0.43781 | -0.00124 |  0.84708 |     0.00687 |      0.43781 |
|      2 |       6 | B               | B        |      0.00811 | 0.00631 | 0.40294 | -0.00180 |  0.77792 |     0.00631 |      0.40294 |
|      2 |      12 | A               | U        |      0.01634 | 0.00994 | 0.25599 | -0.00640 |  0.60846 |     0.00995 |      0.25571 |
|      2 |      12 | A               | B        |      0.01634 | 0.00982 | 0.24235 | -0.00652 |  0.60098 |     0.00983 |      0.24203 |
|      2 |      12 | B               | U        |      0.01636 | 0.01045 | 0.27594 | -0.00591 |  0.63892 |     0.01045 |      0.27594 |
|      2 |      12 | B               | B        |      0.01636 | 0.01032 | 0.28657 | -0.00604 |  0.63090 |     0.01032 |      0.28657 |
|      2 |      24 | A               | U        |      0.03318 | 0.02693 | 0.42053 | -0.00626 |  0.81148 |     0.02695 |      0.42034 |
|      2 |      24 | A               | B        |      0.03318 | 0.02669 | 0.42548 | -0.00649 |  0.80437 |     0.02672 |      0.42530 |
|      2 |      24 | B               | U        |      0.03323 | 0.02729 | 0.43073 | -0.00594 |  0.82118 |     0.02729 |      0.43073 |
|      2 |      24 | B               | B        |      0.03323 | 0.02731 | 0.43618 | -0.00592 |  0.82183 |     0.02731 |      0.43618 |

### Matched AP differences

- Balanced minus unweighted spans -0.012030 to +0.001225 (8 positive).
- Temporal minus raw spans -0.005898 to +0.004520 (7 positive) on native rows and -0.005900 to +0.004481 (7 positive) on shared rows.
- F3 minus F2 spans -0.014072 to +0.018629 (8 positive).

## Diagnostics

![Effects](reports/failure_prediction/xgboost/v1/effects.png)

Mean diagnostic across horizons, within each fold, set and weight. Blank cells mark absent features.

|   fold | set   | weight   |        TP2 |         H1 |   DV_pressure |   Reservoirs |   Oil_temperature |   Motor_current | TP2_prior6         | TP2_mean7          | TP2_delta6         | Motor_current_prior6   | Motor_current_mean7   | Motor_current_delta6   |
|-------:|:------|:---------|-----------:|-----------:|--------------:|-------------:|------------------:|----------------:|:-------------------|:-------------------|:-------------------|:-----------------------|:----------------------|:-----------------------|
|      1 | A     | B        |  889.98149 |  840.72974 |    1081.88227 |    490.79283 |       53616.16504 |       319.19843 |                    |                    |                    |                        |                       |                        |
|      1 | A     | U        |  206.36285 | 1136.43891 |      46.95359 |     40.67002 |        2673.39520 |        95.95893 |                    |                    |                    |                        |                       |                        |
|      1 | B     | B        |  127.61234 |  927.98408 |    1350.97236 |   4539.56113 |        5285.63003 |       124.27608 | 128.3607635498047  | 88049.26647949219  | 102.35238647460938 | 769.1793823242188      | 597.7742729187012     | 118.85179138183594     |
|      1 | B     | U        |   21.36241 |   34.27531 |      26.77554 |  29076.92276 |         344.90596 |         5.59963 | 4.549147605895996  | 1320.8817520141602 | 5.813730239868164  | 23.911508560180664     | 35.46396827697754     | 4.382820129394531      |
|      2 | A     | B        | 1190.62381 | 2673.68268 |   11580.06030 |   3759.80243 |       16580.56226 |      5221.49182 |                    |                    |                    |                        |                       |                        |
|      2 | A     | U        |  161.84678 |   63.33532 |     197.40231 |     67.86155 |         487.30366 |        94.45646 |                    |                    |                    |                        |                       |                        |
|      2 | B     | B        |  662.48084 | 2656.36984 |   10991.64673 |   5395.82550 |       10811.11646 |      1251.10329 | 1299.9294867515564 | 26436.536376953125 | 977.1049041748047  | 4545.410430908203      | 5802.2509765625       | 946.8729648590088      |
|      2 | B     | U        |   39.90680 |   66.09524 |     223.07809 |    768.39559 |         213.14983 |        76.49821 | 60.09960746765137  | 535.3576698303223  | 22.09467089176178  | 97.59704947471619      | 132.1266222000122     | 12.203053951263428     |

All fits completed 150.0 rounds under XGBoost 3.4.1.

Total training took 62.49 s and scoring took 3.67 s. Batch throughput ranged from 1,441,951 to 3,344,582 rows/s. Saved bundles occupied 111,697–250,315 bytes each. Maximum absolute reload difference was 0. The per-run JSON files include parameters, schema, counts, environment, timings and hashes. Model files and evaluation arrays remain under ignored models/failure_prediction/xgboost/v1/.

## Verification and limits

[Forecast tests](reports/failure_prediction/ranking_protocol/v1/tests.txt) recorded 33 passed, 0 failed and 0 skipped. They cover chronological masking, leakage, scaling, weights, orientation, metrics, reproducibility, reloads, access and archived evidence. See the [audit](reports/failure_prediction/ranking_comparison/v1/audit.json) and [interview notes](CODEX_NOTEBOOK_06_STEPS_07_09_INTERVIEW_PREP.md).

Only two documented failures ever enter training. Fold 1 learns from F1 and evaluates F2 in May 2020. Fold 2 learns from F1 and F2 and evaluates F3 from June 1 to July 11 exclusive. Each evaluation has one event. Reuse of F2 makes folds dependent. Positive rows are temporally dependent and maintenance-log completeness remains unverified. Earlier EDA exposed aspects of the later record. Ranking under documented labels cannot establish actionable warning reliability. No model is authorized for industrial deployment. No tuning, calibration, alert evaluation, final selection or held-out access occurred.
