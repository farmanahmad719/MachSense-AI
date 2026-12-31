# Step 2 · Population and support audit

Check what each denominator includes before interpreting an AP difference or alarm rate. The [fold specification](../../../../reports/failure_prediction/steps_04_06/v1/fold_specification.json), [feature audit](../../../../reports/model_evaluation/steps_01_08/v1/training_and_feature_support.csv) and [population audit](../../../../reports/model_evaluation/steps_01_08/v1/population_audit.csv) distinguish eligibility, feature readiness, scoring and exposure.

## Chronology and maturity

Both training periods begin on February 1, 2020. Fold 1 trains through April 30 on history containing F1 and evaluates May 1 to June 1 on F2. Fold 2 trains until June 1 with F1 and F2, then evaluates June 1 to July 11 on F3. All right endpoints are exclusive. F2 enters the second training history. The folds are dependent.

For time t and horizon H, a positive requires a documented onset f with t < f ≤ t + H. A known inactive target requires t + H < B and t + H ≤ G. B ends the side of the split and G is the September 1, 2020 03:59:50 sensor proxy. Continuous maintenance coverage is unverified. Active, unknown and immature outcomes are excluded. Unavailable inputs remove score support and interrupt alert continuity.

## Verified denominators

Eligible prevalence is eligible positives divided by eligible observations. Ranking prevalence uses positives among scored observations. Availability is scored divided by eligible. Calendar span cannot substitute for valid monitored intervals. Days equal monitored seconds divided by 86,400. Observed warning seconds divided by horizon seconds give warning coverage.

[Population panels](../../../../reports/model_evaluation/steps_01_08/v1/plots/02_population.png) show 210,138 eligible observations for F2 at one hour, 209,820 on common support and 363 common positives. At 24 hours F2 drops from 7,466 eligible positives to 7,448 scored common positives. Its warning coverage is only 85.412% despite high row availability. [Timeline and prevalence](../../../../reports/model_evaluation/steps_01_08/v1/plots/02_timeline.png) show how horizon and fold change the base rate.

The eight-model development intersection covers 260,842 of 262,665 rows. The historical three-candidate intersection covers 362,179 of 364,956. The [historical population](../../../../reports/model_evaluation/steps_01_08/v1/historical_common_support.csv) is separate. Forecast intersections are checked within each event and horizon. Training counts can differ even on identical evaluation support. Counts, positive and negative partitions, feature availability and exposure were checked without summing reused populations.

## Reproduction

From the repository root, use the recorded Anaconda Python and run `python -B -m scripts.verify_evaluation`. Review the saved results in [Notebook 07](../../../../notebooks/07_model_evaluation.ipynb). The [complete report](complete_report.md) describes how to reproduce the aggregate tables in a separate directory without replacing v1.
