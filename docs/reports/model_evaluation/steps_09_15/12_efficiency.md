# 12 · Historical computation and engineering constraints

[Measurements](../../../../reports/model_evaluation/steps_09_15/v1/computational_efficiency.csv) preserve four contexts. The anomaly comparison uses 32,768 common rows with projection separately timed. The [final anomaly interface](../../../../reports/model_evaluation/steps_09_15/v1/anomaly_interface.csv) covers three models, individual calls and 32/256/2,048-row batches on Windows, Intel family 6 model 191, 24 logical processors. Forecast ranking uses each native scored batch. The frozen Python 3.13.5 Windows interface uses a 36-row fixture. Its rows_per_s counts inputs, available_per_s counts ready outputs. Do not infer identical hardware for runs lacking CPU metadata. [Environment records](../../../../reports/model_evaluation/steps_09_15/v1/benchmark_comparability.json).

For N scored rows in t seconds, throughput = N/t and batch_mean_ms = 1,000t/N. Forecast batch_mean_ms refers to ranking, warm_batch_ms to the fixture. Relative runtime and size divide by Global in the same anomaly comparison. Global processed 3.414 million rows/s and IF-C 0.164 million. Global has no historical fit measurement. Global, IF-C and PCA-C single-call medians were 2.179, 9.639 and 3.025 ms. Peak process and working-set bytes include runtime overhead.

| Forecast family | Median fit s | Median artifact bytes | Median warm ms | Median input rows/s |
|---|---:|---:|---:|---:|
| LR | 0.502 | 2,702 | 4.120 | 5,217 |
| RF | 18.922 | 2,572,313 | 39.451 | 849 |
| XGB | 2.028 | 201,475.5 | 4.254 | 4,698 |

These are family summaries over 32 configurations each. [Efficiency panels](../../../../reports/model_evaluation/steps_09_15/v1/plots/12_efficiency.png) restrict the workload overlay to fold 2, 24 h, common support. Bytes use a logarithmic scale. [Common anomaly throughput](../../../../reports/model_evaluation/steps_09_15/v1/plots/11_budget.png) uses a different interface.

## Prediction cost per ready vector

For d channels, Global scans standardized deviations in O(d). State adds a switch-key lookup and fallback before O(d) scoring. LR costs O(d) for its dot product. Isolation Forest averages paths in O(TL) for T trees of mean traversed depth L. RF averages votes or scores and XGBoost sums leaf margins at the same traversal order. PCA projects and reconstructs in O(dk) for k components. These bounds exclude feature work, loading and scheduling.

Global uses stored statistics. Joblib estimators and scalers need compatible libraries, and boosted models use UBJ. Load once under a verified registry. A and B forecast vectors have 6 and 12 fields. B retains six prior rows. C anomaly features need lag, time-window and exponential state. Bound state per asset, reset at discontinuities, abstain on unavailable inputs and measure receipt-to-decision latency including feature work. Offline deterministic replay cannot establish live ordering, queue delays, restart recovery or safety.
