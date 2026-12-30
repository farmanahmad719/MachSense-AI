# Notebook 06 · Step 8 · Random Forest

**32/32 completed and reload-verified.** AP exceeded prevalence in 0/16 F2 runs and 6/16 F3 runs. Among the six raw columns, Oil_temperature had the largest mean importance in fold 1 and Oil_temperature in fold 2. These associations do not establish mechanical causes.

[Native results](reports/failure_prediction/random_forest/v1/results.csv) · [Diagnostics](reports/failure_prediction/random_forest/v1/effects.csv) · [Frozen settings](reports/failure_prediction/ranking_protocol/v1/settings.json) · [Comparison](reports/failure_prediction/ranking_comparison/v1/review.md)

## Method

Each decision tree recursively partitions a bootstrap sample. At a node G = 1 − Σ p_c², where p_c is the class share of the node’s weighted mass. A split reduces parent G by the child impurities weighted by their shares of mass. Sampling sqrt-sized feature subsets decorrelates trees. Averaging 100 trees’ positive leaf shares reduces variance. The depth cap of 12 and minimum leaf size of 50 can raise bias but limit memorization. Even a large forest may repeatedly learn one event signature.

Training uses two workers, seed 42, minimum split size 2 and no scaling. Class order [0, 1] is checked before taking predict_proba column 1. Impurity importance aggregates normalized weighted decreases. Correlated sensors can substitute for one another. Distinct value counts and distribution shapes change the number and quality of available splits.

Step 5 computes features independently on each full side before masks. Seven consecutive observations are needed for temporal inputs. Segment changes and gaps over 20 seconds reset history. Active, unknown, immature and nonfinite rows stay unavailable. The outcome horizon must end strictly before the side boundary. No imputation is used. Eligible counts and event IDs reconcile to Step 5. Availability and minimum window coverage describe input support only.

U gives equal costs. B uses N/(2 N_c) as explicit class weights once after final training masks. These scores are uncalibrated.

## Ranking evidence

A denotes raw inputs and B in the configuration column adds temporal inputs. Lift is AP minus prevalence. Ratio divides AP by prevalence. Constant ROC-AUC is 0.5. Common columns restrict evaluation to the timestamp intersection. Training samples still differ.

|   fold |   hours | configuration   | weight   |   prevalence |      ap |     auc |     lift |    ratio |   common_ap |   common_auc |
|-------:|--------:|:----------------|:---------|-------------:|--------:|--------:|---------:|---------:|------------:|-------------:|
|      1 |       1 | A               | U        |      0.00173 | 0.00173 | 0.49975 |  0.00000 |  1.00000 |     0.00173 |      0.49975 |
|      1 |       1 | A               | B        |      0.00173 | 0.00173 | 0.49974 |  0.00000 |  1.00000 |     0.00173 |      0.49974 |
|      1 |       1 | B               | U        |      0.00173 | 0.00173 | 0.49981 |  0.00000 |  1.00000 |     0.00173 |      0.49981 |
|      1 |       1 | B               | B        |      0.00173 | 0.00173 | 0.49986 |  0.00000 |  1.00000 |     0.00173 |      0.49986 |
|      1 |       6 | A               | U        |      0.01046 | 0.01046 | 0.49975 |  0.00000 |  1.00000 |     0.01048 |      0.49974 |
|      1 |       6 | A               | B        |      0.01046 | 0.01046 | 0.49975 |  0.00000 |  1.00000 |     0.01048 |      0.49974 |
|      1 |       6 | B               | U        |      0.01048 | 0.01048 | 0.49980 |  0.00000 |  1.00000 |     0.01048 |      0.49980 |
|      1 |       6 | B               | B        |      0.01048 | 0.01048 | 0.49986 |  0.00000 |  1.00000 |     0.01048 |      0.49986 |
|      1 |      12 | A               | U        |      0.02114 | 0.02114 | 0.49974 |  0.00000 |  1.00000 |     0.02117 |      0.49974 |
|      1 |      12 | A               | B        |      0.02114 | 0.02114 | 0.49973 |  0.00000 |  1.00000 |     0.02117 |      0.49973 |
|      1 |      12 | B               | U        |      0.02117 | 0.02117 | 0.49980 |  0.00000 |  1.00000 |     0.02117 |      0.49980 |
|      1 |      12 | B               | B        |      0.02117 | 0.02117 | 0.49986 |  0.00000 |  1.00000 |     0.02117 |      0.49986 |
|      1 |      24 | A               | U        |      0.03675 | 0.02326 | 0.25868 | -0.01349 |  0.63292 |     0.02324 |      0.25836 |
|      1 |      24 | A               | B        |      0.03675 | 0.02542 | 0.27637 | -0.01133 |  0.69168 |     0.02540 |      0.27624 |
|      1 |      24 | B               | U        |      0.03672 | 0.02335 | 0.27734 | -0.01336 |  0.63604 |     0.02335 |      0.27734 |
|      1 |      24 | B               | B        |      0.03672 | 0.02348 | 0.26185 | -0.01324 |  0.63941 |     0.02348 |      0.26185 |
|      2 |       1 | A               | U        |      0.00135 | 0.07435 | 0.77855 |  0.07301 | 55.24379 |     0.07436 |      0.77844 |
|      2 |       1 | A               | B        |      0.00135 | 0.00258 | 0.70908 |  0.00124 |  1.92003 |     0.00259 |      0.70894 |
|      2 |       1 | B               | U        |      0.00135 | 0.10978 | 0.69800 |  0.10843 | 81.45893 |     0.10978 |      0.69800 |
|      2 |       1 | B               | B        |      0.00135 | 0.00204 | 0.64664 |  0.00069 |  1.51209 |     0.00204 |      0.64664 |
|      2 |       6 | A               | U        |      0.00810 | 0.01093 | 0.47580 |  0.00283 |  1.34915 |     0.01094 |      0.47555 |
|      2 |       6 | A               | B        |      0.00810 | 0.00766 | 0.45051 | -0.00044 |  0.94510 |     0.00766 |      0.45025 |
|      2 |       6 | B               | U        |      0.00811 | 0.01021 | 0.41550 |  0.00210 |  1.25885 |     0.01021 |      0.41550 |
|      2 |       6 | B               | B        |      0.00811 | 0.00620 | 0.38745 | -0.00191 |  0.76488 |     0.00620 |      0.38745 |
|      2 |      12 | A               | U        |      0.01634 | 0.01059 | 0.30763 | -0.00575 |  0.64815 |     0.01060 |      0.30735 |
|      2 |      12 | A               | B        |      0.01634 | 0.01048 | 0.30188 | -0.00586 |  0.64152 |     0.01049 |      0.30158 |
|      2 |      12 | B               | U        |      0.01636 | 0.01033 | 0.28664 | -0.00602 |  0.63180 |     0.01033 |      0.28664 |
|      2 |      12 | B               | B        |      0.01636 | 0.01035 | 0.29148 | -0.00601 |  0.63256 |     0.01035 |      0.29148 |
|      2 |      24 | A               | U        |      0.03318 | 0.02860 | 0.45014 | -0.00458 |  0.86197 |     0.02863 |      0.44994 |
|      2 |      24 | A               | B        |      0.03318 | 0.02944 | 0.46642 | -0.00374 |  0.88731 |     0.02947 |      0.46620 |
|      2 |      24 | B               | U        |      0.03323 | 0.02892 | 0.45363 | -0.00431 |  0.87038 |     0.02892 |      0.45363 |
|      2 |      24 | B               | B        |      0.03323 | 0.03002 | 0.47023 | -0.00321 |  0.90346 |     0.03002 |      0.47023 |

### Matched AP differences

- Balanced minus unweighted spans -0.107744 to +0.002160 (5 positive).
- Temporal minus raw spans -0.001942 to +0.035429 (10 positive) on native rows and -0.001923 to +0.035427 (4 positive) on shared rows.
- F3 minus F2 spans -0.010839 to +0.108052 (9 positive).

## Diagnostics

![Effects](reports/failure_prediction/random_forest/v1/effects.png)

Mean diagnostic across horizons, within each fold, set and weight. Blank cells mark absent features.

|   fold | set   | weight   |     TP2 |      H1 |   DV_pressure |   Reservoirs |   Oil_temperature |   Motor_current | TP2_prior6          | TP2_mean7           | TP2_delta6           | Motor_current_prior6   | Motor_current_mean7   | Motor_current_delta6   |
|-------:|:------|:---------|--------:|--------:|--------------:|-------------:|------------------:|----------------:|:--------------------|:--------------------|:---------------------|:-----------------------|:----------------------|:-----------------------|
|      1 | A     | B        | 0.29333 | 0.08284 |       0.03710 |      0.17082 |           0.37250 |         0.04341 |                     |                     |                      |                        |                       |                        |
|      1 | A     | U        | 0.16269 | 0.23142 |       0.02739 |      0.20443 |           0.34832 |         0.02574 |                     |                     |                      |                        |                       |                        |
|      1 | B     | B        | 0.16588 | 0.07471 |       0.02777 |      0.06234 |           0.20985 |         0.01451 | 0.11992554495467198 | 0.2612356396637948  | 0.005348175143315555 | 0.023046759384456317   | 0.03352293550049767   | 0.0018690363002519062  |
|      1 | B     | U        | 0.08346 | 0.13301 |       0.03852 |      0.07782 |           0.22686 |         0.02647 | 0.07682039202180121 | 0.2181353197420948  | 0.03823237757676128  | 0.022887420884111775   | 0.05709835243264685   | 0.0006861849351443197  |
|      2 | A     | B        | 0.14998 | 0.09192 |       0.17973 |      0.10206 |           0.39174 |         0.08456 |                     |                     |                      |                        |                       |                        |
|      2 | A     | U        | 0.14346 | 0.18876 |       0.11660 |      0.20011 |           0.30237 |         0.04871 |                     |                     |                      |                        |                       |                        |
|      2 | B     | B        | 0.08026 | 0.06069 |       0.12848 |      0.06278 |           0.27126 |         0.03253 | 0.05950842162829066 | 0.15718182210316636 | 0.011923878800759041 | 0.03941287248266662    | 0.08653645740934511   | 0.009434656537131356   |
|      2 | B     | U        | 0.07181 | 0.12196 |       0.08921 |      0.10012 |           0.20971 |         0.03024 | 0.06857932941289543 | 0.16454137200916127 | 0.0314529168512685   | 0.03269380458152368    | 0.07299024168956454   | 0.006683636297179894   |

Each forest contains 100 trees. Observed depths span 2–12 and leaves per tree span 3–836. The first RF-U-F1-1h-A attempt wrote model and scores before NumPy integer diagnostics interrupted JSON export. Both attempts remain local. The second used identical settings and supplies the recorded timings.

Total training took 511.97 s and scoring took 10.73 s. Batch throughput ranged from 454,939 to 1,904,206 rows/s. Saved bundles occupied 107,593–9,979,913 bytes each. Maximum absolute reload difference was 3.33e-16. The per-run JSON files include parameters, schema, counts, environment, timings and hashes. Model files and evaluation arrays remain under ignored models/failure_prediction/random_forest/v1/.

## Verification and limits

[Forecast tests](reports/failure_prediction/ranking_protocol/v1/tests.txt) recorded 33 passed, 0 failed and 0 skipped. They cover chronological masking, leakage, scaling, weights, orientation, metrics, reproducibility, reloads, access and archived evidence. See the [audit](reports/failure_prediction/ranking_comparison/v1/audit.json) and [interview notes](CODEX_NOTEBOOK_06_STEPS_07_09_INTERVIEW_PREP.md).

Only two documented failures ever enter training. Fold 1 learns from F1 and evaluates F2 in May 2020. Fold 2 learns from F1 and F2 and evaluates F3 from June 1 to July 11 exclusive. Each evaluation has one event. Reuse of F2 makes folds dependent. Positive rows are temporally dependent and maintenance-log completeness remains unverified. Earlier EDA exposed aspects of the later record. Ranking under documented labels cannot establish actionable warning reliability. No model is authorized for industrial deployment. No tuning, calibration, alert evaluation, final selection or held-out access occurred.
