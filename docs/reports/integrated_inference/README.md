# Notebook 09 · Integrated predictive maintenance

**RESEARCH_INTEGRATION_VERIFIED** for synthetic engineering replay. This result covers interfaces, numerical agreement and recovery. It provides no estimate of future failure detection performance.

[Executed notebook](../../../notebooks/09_integrated_inference.ipynb) · [System design](architecture.md) · [Input and output contract](contract.md) · [Integrity audit](../../audits/integrated_inference/README.md) · [Reproduction](reproduction.md) · [Evidence directory](../../../reports/integrated_inference/v1/)

## Scope and evidence

1. **Preflight.** Reviewed Notebook 05 detector contracts, Notebook 06 frozen inference, Notebook 07 verification ledger and Notebook 08 attribution registry. The application uses model-ready projection and the supervised persistence helper. The retrospective exposure and episode evaluation functions remain outside real-time inference. The environment record lists actual signatures, package versions and hardware. Original Git state and file hashes are in preflight.json.
2. **Inventory.** Eight detectors and 96 supervised configurations have 104 matching explanation adapters. Global remains the reference. IF-C and PCA-C remain provisional challengers. State, IF-A/B, PCA-A/B and the supervised configurations remain research candidates. The supervised grid crosses three families, two folds, four horizons, two feature sets and two weights. Fold 1 evaluates documented event F2 and fold 2 evaluates F3. These IDs are evaluation metadata only. Registry fields preserve model artifacts, preprocessing, schema hashes, precision, thresholds and diagnostic budgets. No production default exists.
3. **Telemetry.** Enforced the twelve-sensor contract, optional arrival clock and per-asset chronology. Nulls provide explicit missing readings. Invalid schemas, values and labels fail closed.
4. **Features.** Implemented bounded, causal segment histories and elapsed-window checks. A ramp from 0 through 30 independently gives lag 24, inclusive seven-row mean 27, one-minute mean 27.5 and deviation from the prior median 15.5. A future-row perturbation left earlier scores unchanged. Each supervised configuration was checked against the frozen feature implementation on the last two fixture rows.
5. **Anomalies.** Scored Global and State standardized deviations, negative Isolation Forest score_samples and scaled PCA residual MSE independently. Unsupported state cells retain global fallback details. Diagnostic budgets never enter alerts.
6. **Supervised inference.** LR uses its frozen scaler and decision margin. RF retains its positive-class ranking output. XGBoost returns raw margins. All rankings are uncalibrated. No retrospective inputs, fitting or operating-point changes occurred.
7. **Persistence.** A synthetic spike at 370 seconds did not activate Global. The sustained run starting at 400 seconds activated at 430 seconds on A. B retained independent state. The boundary tests cover exactly 20 seconds, a longer gap, equality, missing scores, 30 seconds and segment changes.
8. **Attribution.** The full 104-model pipeline consumed 44 synthetic history rows and explained the next two observations per configuration. All 208 explanations were available. Maximum observed absolute score difference against the frozen scoring paths was 2.78 × 10⁻¹⁷. Existing checks cover Z deviations, replacement effects, residuals, linear margins, RF TreeSHAP and XGBoost margin SHAP. Replacement effects and deviations are nonadditive. Shared scorers make this a wiring and regression check. Independent mathematical tests supplement it.
9. **Results.** The three strict JSON examples show startup, sustained exceedance and a missing sensor. A forced attribution exception preserved the valid prediction. The activation field can be null, false or true.
10. **Simulation.** The eight-model demonstration uses Global, State, IF-C, PCA-C and four balanced temporal fold-1 LR horizons. The two-asset fixture includes stable operation, gradual TP2 drift, isolated and sustained excursions, recovery, missing TP2, COMP transition, a sampling interruption, segment restart, duplicate and out-of-order delivery. Of 130 deliveries, 128 were accepted and two rejected. All 700 available paired scores agreed within their own tolerances, with maximum absolute difference 5.69 × 10⁻¹⁴ or less. All availability and alert decisions matched.
11. **Recovery.** A versioned checkpoint after observation 88 captured an active episode. All 40 subsequent prediction-only records matched uninterrupted execution apart from timing. Maximum serialized two-asset state was 4,605 bytes. This measures JSON size, not the heap size of Python objects.
12. **Performance.** See the measurements below. These results describe a two-model local workload.
13. **Regression.** The final four suites passed 149 tests with zero failures, errors or skips. The audit retains the earlier report-access error and its resolution.
14. **Visual evidence.** Thirteen figures in the notebook cover architecture, telemetry, thresholds, persistence, horizons, availability, attribution, numerical differences, restoration, latency, throughput, serialized state and asset isolation. Synthetic excursions carry no failure labels.
15. **Disposition.** Original models, thresholds, notebooks and historical evidence were preserved. No missing required artifact was found. Field validation, operational policy and service engineering remain open.

## Timing results

Global and LR-B-F1-1h-B ran on Windows 11, Intel64 family 6 model 191, 24 logical processors, 16,886,128,640 bytes RAM and Anaconda Python 3.13.5. Each mode and batch size used three repetitions of 96 synthetic observations, spaced ten event seconds apart, cycling TP2 from 0 to 4. Each warm repetition started after seven history observations. Latency measures whole calls including output validation. Throughput divides total rows by summed wall time.

| Output | Rows/call | Calls | Median ms | P95 ms | P99 ms | Rows/s |
|---|---:|---:|---:|---:|---:|---:|
| Scores | 1 | 288 | 21.73 | 31.47 | 36.11 | 43.4 |
| Scores | 8 | 36 | 27.01 | 35.42 | 37.10 | 291.8 |
| Scores | 32 | 9 | 55.06 | 60.81 | 62.30 | 602.6 |
| With attribution | 1 | 288 | 46.77 | 59.37 | 71.86 | 21.4 |
| With attribution | 8 | 36 | 68.01 | 81.16 | 162.43 | 111.7 |
| With attribution | 32 | 9 | 132.14 | 144.28 | 145.88 | 252.4 |

New pipeline construction took 3.786 s for scores and 3.265 s with explanations in an already running Python process. First single calls took 12.05 and 19.62 ms with the temporal model still warming up. Warm single-call feature, model and attribution medians were 3.35, 14.26 and 0 ms for scores, and 3.73, 15.94 and 21.91 ms with explanations. Maximum sampled warm RSS was 231,149,568 bytes. The recorded CSV includes assembly overhead, invocation timings, RSS and state size. Medians of components need not sum to median wall time.

Only nine warm calls underlie each size-32 percentile. Cache state, scheduler load, resident libraries and competing processes affect timings. No fresh OS boot, full fleet concurrency, network overhead, continuous soak or simultaneous 104-model performance measurement was attempted. No latency guarantee follows.

## Mentor review priorities

Review the processing-clock convention, the separation of diagnostic budgets from primary thresholds and the trusted checkpoint boundary. Require independent event and asset coverage, representative missing-data patterns, alarm workload measurement and operator review before considering deployment. A model contribution is evidence about model behavior only. No model was promoted and no automated maintenance decision was implemented.
