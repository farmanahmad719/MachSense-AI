# Frozen held-out research protocol

PENDING_HUMAN_APPROVAL

3d393f73ebd0c0bda7cbe3b601ab5c255514aba2f597036f9fe20698c5528c95

Global is the reference. Both temporal challengers remain provisional.

## eligible

- Global

- IF-C

- PCA-C

## reference

- Global

## challengers

- IF-C

- PCA-C

**winner**  None

**production ready**  False

**status**  PENDING_HUMAN_APPROVAL

**roles**  {'Global': 'reference', 'State': 'scientific comparator', 'IF-A': 'scientific comparator', 'IF-B': 'scientific comparator', 'IF-C': 'challenger', 'PCA-A': 'scientific comparator', 'PCA-B': 'scientific comparator', 'PCA-C': 'challenger'}

## Global

- **model**  Global

- **family**  statistical_baseline_v2

- **experiment**  Global

- **features**  ['TP2', 'H1', 'DV_pressure', 'Reservoirs', 'Oil_temperature', 'Motor_current']

- **feature_count**  6

- **schema_sha256**  a2b9559e60ef0b675f90bb56cd01cff75d2ee661dbee9e3bc203901a246e27f8

- **configuration**  reports/statistical_baseline_v2/evaluation_configuration.json

- **configuration_sha256**  a26b160e37ca758d1e09969f1aaf7393945bd093a0193f33fad21a5cd086c227

- **artifacts**  {'reports/statistical_baseline/baseline_parameters.csv': '44b0f2a922fa9e10414608a865c4f7571e1e23865906d5d53721814679ba9f13'}

- **historical_report**  reports/statistical_baseline_v2

- **reference_rows**  824754

- **reference**  eligible normal training, both labels zero

- **representation**  analog

- **preprocessing**  float64 global Z

- **threshold**  3.1443386793426074

- **budget_threshold**  3.1443386793426074

- **calibration**  finite validation normal, both labels zero, linear P99

- **direction**  higher, strict >

- **missing**  break runs and exposure for unavailable scores

- **fallback**  none

- **explanation**  signed Z

- **persistence_seconds**  30

- **max_gap_seconds**  20

- **horizon_hours**  24

- **runtime**  {'numpy': '2.1.3', 'pandas': '2.2.3', 'scikit-learn': '1.6.1', 'scipy': '1.15.3', 'joblib': '1.4.2', 'psutil': '7.2.2', 'pyarrow': '19.0.0', 'bottleneck': '1.4.2', 'matplotlib': '3.10.0', 'python': '3.13.5'}

## IF-C

- **model**  IF-C

- **family**  isolation_forest

- **experiment**  temporal

- **features**  ['TP2', 'H1', 'DV_pressure', 'Reservoirs', 'Oil_temperature', 'Motor_current', 'TP2_change_6', 'DV_pressure_change_6', 'Reservoirs_change_6', 'Oil_temperature_change_6', 'Motor_current_change_6', 'TP2_rolling_mean_1min', 'DV_pressure_rolling_mean_1min', 'H1_rolling_std_5min', 'DV_pressure_rolling_std_5min', 'Reservoirs_rolling_std_5min', 'Motor_current_rolling_std_5min', 'TP2_lag_6', 'DV_pressure_lag_6', 'Reservoirs_lag_6', 'Motor_current_lag_6', 'TP2_ema_deviation_30', 'DV_pressure_ema_deviation_30', 'Reservoirs_ema_deviation_30', 'Oil_temperature_ema_deviation_30', 'Motor_current_ema_deviation_30', 'TP2_median_deviation_5min', 'H1_median_deviation_5min', 'DV_pressure_median_deviation_5min', 'Motor_current_median_deviation_5min']

- **feature_count**  30

- **schema_sha256**  f9d3a44820be40053fc4a85b6b96409268e55a3c2111263dbbc4d033c9d50ba0

- **configuration**  reports/isolation_forest/temporal/model_configuration.json

- **configuration_sha256**  ca59023dc412bce7642ff6cc1363ca6cd76008c0af3d8f70d4eb848925d47b9f

- **artifacts**  {'models/isolation_forest/isolation_forest_temporal.joblib': 'dae4d324420ec09c8e6e1ae3ebb77f211d7a91a972223d4b3f0fa55f89821263'}

- **historical_report**  reports/isolation_forest/temporal

- **reference_rows**  818991

- **reference**  eligible normal training, both labels zero

- **representation**  temporal

- **preprocessing**  float32 unscaled

- **threshold**  0.5849131839654956

- **budget_threshold**  0.5897753818143452

- **calibration**  finite validation normal, both labels zero, linear P99

- **direction**  higher, strict >

- **missing**  break runs and exposure for unavailable scores

- **fallback**  none

- **explanation**  median perturbation

- **persistence_seconds**  30

- **max_gap_seconds**  20

- **horizon_hours**  24

- **runtime**  {'numpy': '2.1.3', 'pandas': '2.2.3', 'scikit-learn': '1.6.1', 'scipy': '1.15.3', 'joblib': '1.4.2', 'psutil': '7.2.2', 'pyarrow': '19.0.0', 'bottleneck': '1.4.2', 'matplotlib': '3.10.0', 'python': '3.13.5'}

## PCA-C

- **model**  PCA-C

- **family**  pca

- **experiment**  temporal

- **features**  ['TP2', 'H1', 'DV_pressure', 'Reservoirs', 'Oil_temperature', 'Motor_current', 'TP2_change_6', 'DV_pressure_change_6', 'Reservoirs_change_6', 'Oil_temperature_change_6', 'Motor_current_change_6', 'TP2_rolling_mean_1min', 'DV_pressure_rolling_mean_1min', 'H1_rolling_std_5min', 'DV_pressure_rolling_std_5min', 'Reservoirs_rolling_std_5min', 'Motor_current_rolling_std_5min', 'TP2_lag_6', 'DV_pressure_lag_6', 'Reservoirs_lag_6', 'Motor_current_lag_6', 'TP2_ema_deviation_30', 'DV_pressure_ema_deviation_30', 'Reservoirs_ema_deviation_30', 'Oil_temperature_ema_deviation_30', 'Motor_current_ema_deviation_30', 'TP2_median_deviation_5min', 'H1_median_deviation_5min', 'DV_pressure_median_deviation_5min', 'Motor_current_median_deviation_5min']

- **feature_count**  30

- **schema_sha256**  f9d3a44820be40053fc4a85b6b96409268e55a3c2111263dbbc4d033c9d50ba0

- **configuration**  reports/pca/temporal/model_configuration.json

- **configuration_sha256**  04d3e0805d93d2fe296c418d876d9f442fc9e7379af6ee72ac1f343e26b89564

- **artifacts**  {'models/pca/pca_temporal.joblib': '1db4914557eb5fbcab0805828cca0e781d20f7b9bd95505d42e2d5ed8b9dbfd6'}

- **historical_report**  reports/pca/temporal

- **reference_rows**  818991

- **reference**  eligible normal training, both labels zero

- **representation**  temporal

- **preprocessing**  float64 frozen scaler

- **threshold**  0.4072845704205488

- **budget_threshold**  0.4114262901790516

- **calibration**  finite validation normal, both labels zero, linear P99

- **direction**  higher, strict >

- **missing**  break runs and exposure for unavailable scores

- **fallback**  none

- **explanation**  squared residual

- **persistence_seconds**  30

- **max_gap_seconds**  20

- **horizon_hours**  24

- **runtime**  {'numpy': '2.1.3', 'pandas': '2.2.3', 'scikit-learn': '1.6.1', 'scipy': '1.15.3', 'joblib': '1.4.2', 'psutil': '7.2.2', 'pyarrow': '19.0.0', 'bottleneck': '1.4.2', 'matplotlib': '3.10.0', 'python': '3.13.5'}

## scenarios

- primary_full

- primary_common

- budget_common

- budget_full

**primary**  primary_full by model, paired primary_common on confirmatory set intersection

**diagnostics**  budget_common and budget_full use saved validation cutoffs unchanged. Report actual normal rates. No equal-rate guarantee.

## procedure

- Stop until a human approves the externally recorded protocol digest and explicitly authorizes held-out access.

- Verify approved hashes for code, notebook functions, configurations, artifacts and ordered inputs before loading.

- Read only required held-out fields after authorization. Separate labels. No fitting, tuning or selection.

- Score with the registered pipelines. Apply strict > with no rounding. Keep unavailable positions.

- Restart at missing scores, segment changes and gaps over 20 s. State changes alone do not reset. Activate after 30 elapsed seconds.

- Regenerate episodes and v2 evaluation per scenario. Save all outcomes and diagnostics, including failures.

- Preserve negative results. No replacement or revision after viewing outcomes. Label any later eight-model analysis exploratory with its own intersection.

**boundary**  Start at configured test_start. Use the predeclared exclusive partition end B. For an open final partition use the successor tick of its last original processed timestamp at source resolution. Never subtract H from model-ready end.

**coverage**  Use documented reliable log endpoint G capped at original processed coverage. If undocumented, assume last original processed timestamp only for conditional documented-event reporting. Do not infer log completeness.

**evaluation**  H=24h. t+H<B and t+H<=G. Sum max(0,min(b,B-H,G-H)-a) on connected intervals. Separate zero and partial coverage. Match activation in [onset-H,onset) to earliest future positive-coverage event.

## primary metrics

- eligible event recall

- unmatched per monitored day

- episode precision

- earliest lead seconds per event

- eligible seconds

- warning coverage

## secondary

- scoring coverage

- confusion counts

- precision

- recall

- specificity

- F1

- balanced accuracy

- ROC area

- AP and prevalence

- ties and actual rates

- persistence and durations

- matched, unmatched, unevaluable and missed counts

- state and gap diagnostics

## plots

- coverage

- ROC and PR

- confusion matrices

- workload versus lead

- event timelines

- state burden

- active duration

## reports

- access audit

- replay checks

- population and threshold tables

- point and operational tables

- episodes and event matches

- all negative findings

**acceptance**  Require technical gates and preserve missing lead as undefined. Industrial limits and safety approval absent. No deployment or unique winner from sparse events.

**sources**  {'src/evaluate.py': '9fc0e4f4ac488d2f591ccc3d9d7b47fd8774c115ace30890475b615555fff8b3', 'src/isolation_forest.py': '4b045ec9a2ce3075ebf47cc4aab6a1585642a384c6353397d9225ab03748cfb9', 'src/state_aware.py': 'b96b35f8d3a213303625d15d2ba13268695e381618a03e057a7dc559501dc08e', 'src/pca_detector.py': '401d62634ea6d82d2949e4628f11b5c4c9599d41e326c54b2535d7c812261ff6', 'configs/preprocessing_config.json': '1fc789513929decb16a39da1504ced289d21748af8e57084ce1d9aa2567ee7d8'}

**helper hashes**  {'135': '0ef1bfc4a2486a03401999ef55ea710cce3584889cd3e6191f1d5d1b30e2a174', '165': 'c91ab9e2f14af7bf24e3ae492f1d0f0cfde00f471d4460e3509125ed9be4ba0a', '178': '9f5deb5813b4d817fd8215f789eb074164a0975648bdbb1dceb8a151c7d4332c', '248': '9d46ef81b5b20ce40ac2d904ed386aa11c04ce7919023f8addf9c492e3798dd1', '280': 'fe5c437e68bd049284560c6e62a33f44c8fe865c0aed99368f7b20a2fee08cc4'}