# Preliminary development comparison · Notebook 06

All 96 configurations remain visible. Each row pairs algorithms on identical observations. A is raw and B adds temporal features. U is unweighted and B in the weight column is balanced. Fold 1 evaluates F2 and fold 2 evaluates F3.

[Complete native and shared metrics](comparison.csv) · [Paired table](preliminary.csv) · [Protocol amendment](../ranking_protocol/v1/amendment.md)

|   fold |   hours | configuration   | weight   |   ap LR |   ap RF |   ap XGB |   auc LR |   auc RF |   auc XGB |
|-------:|--------:|:----------------|:---------|--------:|--------:|---------:|---------:|---------:|----------:|
|      1 |       1 | A               | B        | 0.00138 | 0.00173 |  0.00175 |  0.40724 |  0.49974 |   0.48835 |
|      1 |       1 | A               | U        | 0.00137 | 0.00173 |  0.00162 |  0.41441 |  0.49975 |   0.43565 |
|      1 |       1 | B               | B        | 0.00140 | 0.00173 |  0.00173 |  0.41604 |  0.49986 |   0.49205 |
|      1 |       1 | B               | U        | 0.00149 | 0.00173 |  0.00163 |  0.46827 |  0.49981 |   0.39270 |
|      1 |       6 | A               | B        | 0.00888 | 0.01046 |  0.01047 |  0.45668 |  0.49975 |   0.48823 |
|      1 |       6 | A               | U        | 0.00898 | 0.01046 |  0.01005 |  0.45864 |  0.49975 |   0.45338 |
|      1 |       6 | B               | B        | 0.00896 | 0.01048 |  0.01045 |  0.45971 |  0.49986 |   0.49427 |
|      1 |       6 | B               | U        | 0.00909 | 0.01048 |  0.00962 |  0.46141 |  0.49980 |   0.44577 |
|      1 |      12 | A               | B        | 0.01642 | 0.02114 |  0.02123 |  0.42178 |  0.49973 |   0.48396 |
|      1 |      12 | A               | U        | 0.01652 | 0.02114 |  0.02000 |  0.42164 |  0.49974 |   0.44339 |
|      1 |      12 | B               | B        | 0.01656 | 0.02117 |  0.02111 |  0.42363 |  0.49986 |   0.49227 |
|      1 |      12 | B               | U        | 0.01689 | 0.02117 |  0.02452 |  0.43305 |  0.49980 |   0.55152 |
|      1 |      24 | A               | B        | 0.02323 | 0.02542 |  0.02191 |  0.26792 |  0.27637 |   0.22650 |
|      1 |      24 | A               | U        | 0.02437 | 0.02326 |  0.02173 |  0.31704 |  0.25868 |   0.22158 |
|      1 |      24 | B               | B        | 0.02299 | 0.02348 |  0.02233 |  0.25987 |  0.26185 |   0.24465 |
|      1 |      24 | B               | U        | 0.02431 | 0.02335 |  0.02153 |  0.31607 |  0.27734 |   0.21081 |
|      2 |       1 | A               | B        | 0.00545 | 0.00258 |  0.00822 |  0.58228 |  0.70908 |   0.71518 |
|      2 |       1 | A               | U        | 0.00544 | 0.07435 |  0.02025 |  0.62224 |  0.77855 |   0.77455 |
|      2 |       1 | B               | B        | 0.00540 | 0.00204 |  0.00528 |  0.56094 |  0.64664 |   0.68965 |
|      2 |       1 | B               | U        | 0.00560 | 0.10978 |  0.01435 |  0.60017 |  0.69800 |   0.70963 |
|      2 |       6 | A               | B        | 0.00753 | 0.00766 |  0.00764 |  0.45789 |  0.45051 |   0.46166 |
|      2 |       6 | A               | U        | 0.00938 | 0.01093 |  0.00884 |  0.53239 |  0.47580 |   0.48597 |
|      2 |       6 | B               | B        | 0.00654 | 0.00620 |  0.00631 |  0.42756 |  0.38745 |   0.40294 |
|      2 |       6 | B               | U        | 0.00930 | 0.01021 |  0.00687 |  0.52618 |  0.41550 |   0.43781 |
|      2 |      12 | A               | B        | 0.01297 | 0.01048 |  0.00982 |  0.41130 |  0.30188 |   0.24235 |
|      2 |      12 | A               | U        | 0.01661 | 0.01059 |  0.00994 |  0.50551 |  0.30763 |   0.25599 |
|      2 |      12 | B               | B        | 0.01208 | 0.01035 |  0.01032 |  0.38493 |  0.29148 |   0.28657 |
|      2 |      12 | B               | U        | 0.01684 | 0.01033 |  0.01045 |  0.49699 |  0.28664 |   0.27594 |
|      2 |      24 | A               | B        | 0.02729 | 0.02944 |  0.02669 |  0.42408 |  0.46642 |   0.42548 |
|      2 |      24 | A               | U        | 0.03063 | 0.02860 |  0.02693 |  0.47158 |  0.45014 |   0.42053 |
|      2 |      24 | B               | B        | 0.02543 | 0.03002 |  0.02731 |  0.40240 |  0.47023 |   0.43618 |
|      2 |      24 | B               | U        | 0.02983 | 0.02892 |  0.02729 |  0.45501 |  0.45363 |   0.43073 |

## Horizons and events

These descriptive means give each set and weighting combination equal weight within a fold and horizon. Longer windows have more positive rows. Compare AP to the local prevalence and check ROC area against 0.5. Of 96 rankings, 24 exceeded prevalence, 12 tied it within 1e−12 and 60 fell below it.

|   fold |   hours | algorithm   |   prevalence |      ap |     auc |     lift |
|-------:|--------:|:------------|-------------:|--------:|--------:|---------:|
|      1 |       1 | LR          |      0.00173 | 0.00141 | 0.42649 | -0.00032 |
|      1 |       1 | RF          |      0.00173 | 0.00173 | 0.49979 |  0.00000 |
|      1 |       1 | XGB         |      0.00173 | 0.00168 | 0.45219 | -0.00005 |
|      1 |       6 | LR          |      0.01047 | 0.00898 | 0.45911 | -0.00149 |
|      1 |       6 | RF          |      0.01047 | 0.01047 | 0.49979 |  0.00000 |
|      1 |       6 | XGB         |      0.01047 | 0.01015 | 0.47041 | -0.00032 |
|      1 |      12 | LR          |      0.02116 | 0.01660 | 0.42503 | -0.00456 |
|      1 |      12 | RF          |      0.02116 | 0.02116 | 0.49978 |  0.00000 |
|      1 |      12 | XGB         |      0.02116 | 0.02172 | 0.49278 |  0.00056 |
|      1 |      24 | LR          |      0.03674 | 0.02373 | 0.29023 | -0.01301 |
|      1 |      24 | RF          |      0.03674 | 0.02388 | 0.26856 | -0.01286 |
|      1 |      24 | XGB         |      0.03674 | 0.02187 | 0.22589 | -0.01486 |
|      2 |       1 | LR          |      0.00135 | 0.00547 | 0.59141 |  0.00413 |
|      2 |       1 | RF          |      0.00135 | 0.04719 | 0.70807 |  0.04584 |
|      2 |       1 | XGB         |      0.00135 | 0.01203 | 0.72225 |  0.01068 |
|      2 |       6 | LR          |      0.00811 | 0.00819 | 0.48601 |  0.00008 |
|      2 |       6 | RF          |      0.00811 | 0.00875 | 0.43232 |  0.00064 |
|      2 |       6 | XGB         |      0.00811 | 0.00741 | 0.44710 | -0.00069 |
|      2 |      12 | LR          |      0.01635 | 0.01463 | 0.44968 | -0.00172 |
|      2 |      12 | RF          |      0.01635 | 0.01044 | 0.29691 | -0.00591 |
|      2 |      12 | XGB         |      0.01635 | 0.01013 | 0.26521 | -0.00621 |
|      2 |      24 | LR          |      0.03321 | 0.02829 | 0.43827 | -0.00491 |
|      2 |      24 | RF          |      0.03321 | 0.02925 | 0.46011 | -0.00396 |
|      2 |      24 | XGB         |      0.03321 | 0.02705 | 0.42823 | -0.00615 |

![Average precision](ap.png)
![ROC area](auc.png)
![AP above baseline](lift.png)

## Paired contrasts

Weights subtract U from balanced, sets subtract A from B, and folds subtract F2 from F3. Each row summarizes 16 matched native AP differences. The largest absolute change in the set contrast after aligning evaluation timestamps was 0.0002258. Shared support leaves the training population and weights specific to each feature set. The common cohort is exactly B, checked against A by timestamp and label. Its prevalence is the shared constant AP reference.

| contrast   | algorithm   |   minimum |   maximum |   positive |   negative |
|:-----------|:------------|----------:|----------:|-----------:|-----------:|
| weights    | LR          |  -0.00476 |   0.00002 |          2 |         14 |
| weights    | RF          |  -0.10774 |   0.00216 |          5 |          5 |
| weights    | XGB         |  -0.01203 |   0.00123 |          8 |          8 |
| sets       | LR          |  -0.00186 |   0.00037 |          8 |          8 |
| sets       | RF          |  -0.00194 |   0.03543 |         10 |          6 |
| sets       | XGB         |  -0.00590 |   0.00452 |          7 |          9 |
| folds      | LR          |  -0.00448 |   0.00626 |         11 |          5 |
| folds      | RF          |  -0.01084 |   0.10805 |          9 |          7 |
| folds      | XGB         |  -0.01407 |   0.01863 |          8 |          8 |

![Weight differences](weights.png)
![Set differences](sets.png)
![Fold differences](folds.png)

## Score distributions and cost

The PR and ROC panels show ranking across score orderings. Precision near the start of retrieval can reflect just a few adjacent positives. PR uses the native A reference line for context. Each metric uses its own exact population. Lines use up to 2,000 ordered curve points for legibility. Metrics use every available score and AP sums precision weighted by recall increments.

![Precision and recall](pr.png)
![ROC](roc.png)

Medians below describe local batch execution. Training seconds include LR scaling. Throughput includes schema checks and transformation. Bundle bytes exclude prediction arrays and JSON. Timings depend on machine load and cannot establish online latency.

| algorithm   |   train_s |     throughput |         bytes |
|:------------|----------:|---------------:|--------------:|
| LR          |   0.50223 | 19735883.77010 |    2702.00000 |
| RF          |  18.92243 |   660410.90747 | 2572313.00000 |
| XGB         |   2.02842 |  1919942.76333 |  201475.50000 |

![Fit seconds](train_s.png)
![Scoring throughput](throughput.png)
![Bundle bytes](bytes.png)

## Reproduction

Use the recorded Anaconda environment from the repository root. Run the new cells in notebooks/06_failure_prediction.ipynb in order. The runner reuses completed checkpoints and verifies hashes and evaluation alignment. Run `python -B -m scripts.check_ranking` to independently reload and rescore all artifacts after generating the figures. Run `python -B -m unittest discover -s tests -p "test_forecast*.py" -v` for the synthetic and integrity suite. The audit and model reloads require the locally preserved ignored model directory.

Only two documented failures ever enter training. Fold 1 learns from F1 and evaluates F2 in May 2020. Fold 2 learns from F1 and F2 and evaluates F3 from June 1 to July 11 exclusive. Each evaluation has one event. Reuse of F2 makes folds dependent. Positive rows are temporally dependent and maintenance-log completeness remains unverified. Earlier EDA exposed aspects of the later record. Ranking under documented labels cannot establish actionable warning reliability. No model is authorized for industrial deployment. No tuning, calibration, alert evaluation, final selection or held-out access occurred.
