# Notebook 06 · Step 5 · Feature eligibility and leakage prevention

**All 32 fold-side, horizon and feature combinations retained both classes and all expected covered events.** Ten synthetic tests passed. Causality is conditional on the same-time measurements arriving before the decision.

[Ordered contract](reports/failure_prediction/steps_04_06/v1/feature_specification.json) · [Leakage inventory](reports/failure_prediction/steps_04_06/v1/feature_leakage_audit.csv) · [Availability](reports/failure_prediction/steps_04_06/v1/feature_availability.csv) · [Event windows](reports/failure_prediction/steps_04_06/v1/feature_coverage.csv)

## Feature design

Set A uses the Global registry order of TP2, H1, DV_pressure, Reservoirs, Oil_temperature and Motor_current. The fixed historical schema is a design prior. No full-training selection screen was reused. Set B adds six local features to capture pressure dynamics and motor load with bounded memory. For TP2 and Motor_current use the sixth preceding sample, the mean of seven consecutive samples ending now and the difference from six samples earlier. The mean divides by seven only with complete history. The span varies with cadence and is approximately a minute at nominal sampling.

The Step 1 reconstruction supplies the 42 lag names omitted from the historical 814-name availability file. It combines 33 selected and nine removed lag names. The original 856-feature inventory and 527 selected names describe historical screening. The 513 model-ready columns represent a different stage. No equality between these populations is assumed. Only six source names and six new formulas are admitted. All other names are denied, including all failure targets, event and future-time information, retrospective statistics, metadata, missingness proxies, anomaly scores and state references.

## Verification

Work from each complete chronological side. Compute float64 features before applying horizon masks. Reset at the side start, segment change or gap over 20 seconds. Nonfinite values become unavailable. Verify the original key order, exact equality after truncating each side halfway and synthetic invariance to future changes. No imputation, learned screening or resampling occurred.

Set A retained 100%. Set B retained 99.8457–99.8708%. Every lost row belongs to the first six readings at side start or after a discontinuity. At 24 h the May evaluation loses 18 positives and F2 warning coverage falls from 85.62% to 85.41%. The June training side loses 30 positives, including the same 18. Do not add across folds. F3 loses no positives. Coverage measures time rather than sample fraction.

Future imputation if approved, scaling, variance and correlation screens, feature selection and any learned references must be fit on eligible training history only and frozen for evaluation. Recompute training weights after final eligibility. Reject a configuration if a class or required covered event disappears. Confirm actual sensor delivery latency before deployment.


[Companion notebook](notebooks/06_failure_prediction_steps_04_06.ipynb) · [Synthetic test log](reports/failure_prediction/steps_04_06/v1/tests_5.txt) · [Integrity record](reports/failure_prediction/steps_04_06/v1/artifact_integrity_manifest.json)
