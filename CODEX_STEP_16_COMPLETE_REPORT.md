# MachSense AI — Step 16 · Final anomaly detection engineering audit

29 December 2026 · MetroPT-3 · Research inference package 1.0.0

## 1. Executive summary

**The three frozen candidates reproduced their original validation scores exactly.** All 262,665 positions retained their original availability. Both threshold modes reproduced decisions and operational episodes without changes. The package accepts model-ready input and provides independent, inspectable records. It has no streaming feature builder or production service.

The suite passed 274 tests. All 449 historical, 84 comparison and 110 Step 15 manifest entries verified. The historical test partition was not read. Exact held-out replay remains pending separate authorization. The observed F4 evidence does not support a unique production choice.

## 2. Scope and restrictions

Training estimates parameters. Evaluation measures fixed behavior. Serialization stores the learned state, packaging connects it to a versioned interface, and inference uses that state on new inputs. Deployment would operate the system for users. Monitoring would track behavior over time. Production readiness also requires safety and operational acceptance. The gate verified 407 historical cells at ea12006 before appending anything. Notebook state alone cannot enforce trust or repeatability. Otherwise a threshold change could masquerade as a software improvement. The original protocol digest and identities provide a reference independent of this interface. [Evidence](reports/anomaly_detection_final/governance_record.json)

No detector, scaler or operating policy was changed. No datasets or historical reports were written. The eight historical detectors remain preserved. The public registry exposes three only. No ensemble, supervised learning, API, dashboard or deployment work began.

## 3. Completion of all 24 substeps

The six phases ran sequentially. The table identifies the new zero-based cell pairs and the principal evidence. Step 16.15 covers saved evidence and validation replay. Its optional fresh test execution remains pending.

| step | work | cells | status | reference |
| --- | --- | --- | --- | --- |
| 16.1 | Governance and scope | 407–408 | Complete | [Evidence](reports/anomaly_detection_final/governance_record.json) |
| 16.2 | Historical inventory | 409–410 | Complete | [Evidence](reports/anomaly_detection_final/artifact_inventory.csv) |
| 16.3 | Global parameter restoration | 411–412 | Complete | [Evidence](reports/anomaly_detection_final/serialization_verification.csv) |
| 16.4 | Isolation Forest C | 413–414 | Complete | [Evidence](reports/anomaly_detection_final/parameter_parity.csv) |
| 16.5 | PCA-C bundle | 415–416 | Complete | [Evidence](reports/anomaly_detection_final/serialization_verification.csv) |
| 16.6 | Versioned registry | 417–418 | Complete | [Evidence](reports/anomaly_detection_final/registry_validation.json) |
| 16.7 | Trusted loading | 419–420 | Complete | [Evidence](reports/anomaly_detection_final/feature_schema_verification.csv) |
| 16.8 | Model-ready schema | 421–422 | Complete | [Evidence](reports/anomaly_detection_final/feature_schema_verification.csv) |
| 16.9 | Independent batch scoring | 423–424 | Complete | [Evidence](reports/anomaly_detection_final/score_parity.csv) |
| 16.10 | One prepared observation | 425–426 | Complete | [Evidence](reports/anomaly_detection_final/batch_sequential_parity.csv) |
| 16.11 | Temporal alert state | 427–428 | Complete | [Evidence](reports/anomaly_detection_final/alert_state_transition_tests.csv) |
| 16.12 | Stable output records | 429–430 | Complete | [Evidence](reports/anomaly_detection_final/synthetic_example.json) |
| 16.13 | Supported explanations | 431–432 | Complete | [Evidence](reports/anomaly_detection_final/explanation_parity.csv) |
| 16.14 | Serialization verification | 433–434 | Complete | [Evidence](reports/anomaly_detection_final/score_parity.csv) |
| 16.15 | Deterministic replay boundary | 435–436 | Verified scope only | [Evidence](reports/anomaly_detection_final/replay_verification.json) |
| 16.16 | Batch and sequential equivalence | 437–438 | Complete | [Evidence](reports/anomaly_detection_final/chunked_alert_parity.csv) |
| 16.17 | Computational measurements | 439–440 | Complete | [Evidence](reports/anomaly_detection_final/computational_benchmark.csv) |
| 16.18 | Failure handling and logs | 441–442 | Complete | [Evidence](reports/anomaly_detection_final/error_handling_verification.csv) |
| 16.19 | Automated tests | 443–444 | Complete | [Evidence](reports/anomaly_detection_final/automated_test_summary.csv) |
| 16.20 | Leakage and causality | 445–446 | Complete | [Evidence](reports/anomaly_detection_final/reporting_correction_verification.json) |
| 16.21 | Architecture boundary | 447–448 | Complete | [Evidence](reports/anomaly_detection_final/governance_record.json) |
| 16.22 | Reproducible package | 449–450 | Complete | [Evidence](reports/anomaly_detection_final/synthetic_example.json) |
| 16.23 | Readiness assessment | 451–452 | Complete | [Evidence](reports/anomaly_detection_final/production_readiness_matrix.csv) |
| 16.24 | Final synthesis | 453–454 | Complete | [Evidence](reports/anomaly_detection_final/final_research_conclusion.json) |

## 4. Existing repository state

The initial branch was feature/state-aware-anomaly-detection at ea12006dc813bc1a4554bc967d95cedbb214b440, three commits ahead of the local origin tracking ref. No live remote query was required. The earlier modified Step 14 report and untracked historical documents were preserved. The Step 14 baseline is 0ba27987d794e47427336f61821c5281b8e09357. The [governance record](reports/anomaly_detection_final/governance_record.json) captures the starting state.

## 5. Changes and ownership

- [Registry](configs/anomaly_inference_registry.json) and [loader](src/anomaly_registry.py) bind three local artifacts to the approved contract.
- [Validation](src/anomaly_validation.py), [inference](src/anomaly_inference.py) and [alert state](src/anomaly_alerts.py) implement the application-facing interface.
- [Tests](tests/test_anomaly_inference.py), [synthetic example](examples/anomaly_inference_example.py), [audit harness](scripts/anomaly_audit.py) and [chart builder](scripts/anomaly_figures.py) provide repeatable checks.
- Four guides in [docs](docs/), [Step 16 evidence](reports/anomaly_detection_final/), this report, the [interview guide](CODEX_STEP_16_INTERVIEW_PREP.md) and an append to [Notebook 05](notebooks/05_anomaly_detection.ipynb) complete the package.

## 6. Notebook execution map

The isolated audit harness performed restoration, validation replay and benchmarking. The 24 added code cells were executed in sequence in a separate namespace with display capture. They loaded trusted candidates, exercised synthetic operations and reviewed evidence through 48 display calls. Notebook outputs remain external. No historical fitting, calibration or evaluation cells were rerun. The [phase log](reports/anomaly_detection_final/phase_checkpoints.csv) measures executed functions only, excluding authoring and interactive time.

## 7. Frozen protocol verification

The protocol digest is `3d393f73ebd0c0bda7cbe3b601ab5c255514aba2f597036f9fe20698c5528c95`. The raw UTF-8 JSON equals Python sorted, two-space-indented finite JSON with a terminal LF. The typed Markdown comparison, five helper hashes, source files, preprocessing configuration, ordered feature digests, three registered candidate artifacts and all six cutoffs passed. The original approval record has Step 15 scope only.

## 8. Historical artifact verification

The original Step 14 Git manifests matched their working-tree bytes. Rehashing all entries verified 449 historical dependencies and 84 comparison outputs. The six joblib files and three CSV reference tables remain in place. These identities establish agreement with a known baseline, subject to trust in local code and Git history.

## 9. Step 15 preservation

All 110 entries relative to reports/heldout_evaluation verified. The phase checkpoint and manifest digests matched final_checksums.json. The two Step 15 documents matched their recorded hashes. Before appending, the entire notebook matched the saved SHA-256. After appending, its original bytes remain available at ea12006 and the first 407 parsed cells compare equal. The current file necessarily has a different digest. Keep the original checksum record unchanged.

## 10. Complete detector inventory

Follow the eight registry records to nine parameter files. State uses both fallback and conditional tables. Each inventory record preserves the ordered inputs, digest, version requirements, reference population and configuration. The six joblib files require compatible software. Three research candidates may score independently. Other variants stay historical and the diagnostic cutoffs remain evaluation-only. State and both A and B variants of the forest and PCA missed F3. Their low workloads illustrate the risk of optimizing alert counts alone. [Evidence](reports/anomaly_detection_final/artifact_inventory.csv)

| model | role | feature_count | path | bytes | status |
| --- | --- | --- | --- | --- | --- |
| Global | reference | 6 | reports/statistical_baseline/baseline_parameters.csv | 512 | immutable reference |
| State | scientific comparator | 12 | reports/state_aware_baseline/global_fallback.csv | 512 | historical only |
| State | scientific comparator | 12 | reports/state_aware_baseline/state_parameters.csv | 24623 | historical only |
| IF-A | scientific comparator | 6 | models/isolation_forest/isolation_forest_analog.joblib | 5780733 | historical only |
| IF-B | scientific comparator | 12 | models/isolation_forest/isolation_forest_analog_digital.joblib | 5092045 | historical only |
| IF-C | challenger | 30 | models/isolation_forest/isolation_forest_temporal.joblib | 4661437 | immutable reference |
| PCA-A | scientific comparator | 6 | models/pca/pca_analog.joblib | 6043 | historical only |
| PCA-B | scientific comparator | 12 | models/pca/pca_analog_digital.joblib | 8840 | historical only |
| PCA-C | challenger | 30 | models/pca/pca_temporal.joblib | 25890 | immutable reference |

[Machine-readable results](reports/anomaly_detection_final/artifact_inventory.csv)

## 11. Global serialization mathematics

For sensor j, zⱼ = (xⱼ − μⱼ)/σⱼ. Here x is a reading and μ and σ are its frozen normal-training mean and positive scale. Taking max abs(z) lets one large standardized deviation trigger a flag across unlike units. Equal magnitudes choose the first sensor in registry order. The 512-byte CSV recovers the float64 parameters with round-trip parsing. No executable statistical object is required. In a synthetic channel with mean 10 and scale 2, values 2 and 18 both score four. The signed deviations distinguish a drop from a rise. Neither score estimates failure probability. [Evidence](reports/anomaly_detection_final/serialization_verification.csv)

## 12. Isolation Forest serialization mathematics

For n samples, c(n) = 2Hₙ₋₁ − 2(n−1)/n uses the harmonic sum H. The theoretical isolation score is two raised to −E[h(x)]/c(n). Shorter mean path length E[h] increases it. Restore the original 200 trees, max_samples 1,024 and seed 42. Use the frozen library’s negative score_samples on ordered float32 inputs to retain its path corrections. The trusted artifact occupies 4,661,437 bytes. A seed alone cannot preserve sampled rows, implementation details or tree layouts across versions. Reusing identical bytes and comparing node arrays gives stronger evidence. [Evidence](reports/anomaly_detection_final/parameter_parity.csv)

## 13. PCA serialization mathematics

Standardize each channel with its fitted mean and scale. Given standardized z, PCA center m and retained columns V, compute t = Vᵀ(z−m) and ẑ = m + Vt. Residual r = z−ẑ yields SPE = Σrⱼ² and MSE = SPE/30. Diagnostic T² = Σtₗ²/λₗ uses retained eigenvalues. The 30 by 30 basis retained 11 components. Maximum orthogonality error was 1.89 × 10⁻¹⁵, below 10⁻¹². The scaler sets sensor units while PCA centers the standardized coordinates. Losing either changes the reconstruction and can move a point across the strict decision boundary. [Evidence](reports/anomaly_detection_final/serialization_verification.csv)

The bundle occupies 25,890 bytes. Finite fitted arrays, positive scaling factors, ordered names, center, component basis, eigenvalues and retained count were checked. T² measures in-subspace variation. Large in-subspace deviations may have modest reconstruction error.

## 14. Registry design

The loader compares deterministic JSON with a complete schema derived from the pinned protocol. This enforces ordered feature names, versions, exact cutoff values, role assignments, missingness and time rules. Package 1.0.0 uses schema 1 and artifact digests as learned versions. The diagnostic mode uses budget_threshold. The registry leaves winner null and production readiness false. Yes. A new interface release can still reference the exact same artifact hash. A changed hash requires investigation even if filenames are identical. [Evidence](reports/anomaly_detection_final/registry_validation.json)

| model | primary | diagnostic | features | dtype |
| --- | --- | --- | --- | --- |
| Global | 3.1443386793426074 | 3.1443386793426074 | 6 | float64 |
| IF-C | 0.5849131839654956 | 0.5897753818143452 | 30 | float32 |
| PCA-C | 0.4072845704205488 | 0.4114262901790516 | 30 | float64 |

## 15. Secure loading architecture

Resolve a fixed local path, reject substitutions and traversal, check runtime versions and verify SHA-256 before deserializing the same bytes in memory. Validate estimator structure after loading. All three snapshots loaded. Each constructor verifies again. Keep an engine for repeated requests and reconstruct it explicitly after a controlled upgrade. Joblib uses pickle machinery that can execute code. An attacker controlling the trusted reference and artifact can replace both. Restrict storage and code writes and establish trusted provenance independently. [Evidence](reports/anomaly_detection_final/feature_schema_verification.csv)

The constructor reads only pinned paths. Integrity is verified on the byte buffer passed to joblib.load. The current engine remains a snapshot of verified in-memory state. It does not poll disk for subsequent replacements. The implementation assumes a trusted Python process and permission-controlled local installation. There is no external signature service.

## 16. Input schema validation

Input is a named table with timezone-naive project timestamps, integer segments and six or 30 real numeric features. Reorder by registry name. Reject duplicates, missing columns, invalid metadata and empty batches. Preserve rows containing missing or infinite values as unscorable. Exclude labels and context. No training-range filter is applied because unusual values can be the signal. The former violates the request contract. A single missing value has a known position and must interrupt that stream without discarding neighboring valid scores. [Evidence](reports/anomaly_detection_final/feature_schema_verification.csv)

## 17. Batch inference

Select one engine and mode per call. For finite score A and cutoff τ, the raw flag is A > τ. Equality gives false and an unavailable score gives null. Each result stays at its original position. The validation run produced 262,665 Global scores and 260,842 for each temporal model. Do not average native scores from different families. Allowing arbitrary overrides would make workload and episode timing irreproducible. Named modes preserve the exact validated rules. [Evidence](reports/anomaly_detection_final/score_parity.csv)

Example from the repository root with a prepared frame named features follows. No labels are needed.

```python
from src.anomaly_inference import AnomalyInferenceEngine
engine = AnomalyInferenceEngine.from_registry(model_id="Global")
records = engine.score_batch(features, explain=True)
```

## 18. Single-observation inference

score_one constructs a single named row and delegates to the same batch path. Individual scores agreed exactly on the bounded fixtures. A prepared temporal row already encodes history supplied upstream. The scorer cannot manufacture a five-minute rolling statistic from one raw reading. A first observation starts a clock at zero. The engine needs subsequent uninterrupted exceedances spanning at least 30 seconds before an operational alert exists. [Evidence](reports/anomaly_detection_final/batch_sequential_parity.csv)

## 19. Stateful alert engine

Each AlertStream owns a detector, artifact version, threshold mode and stream. For a raw run starting at s, elapsed duration at t equals t−s. Require 0 < Δt ≤ 20 seconds and activate at duration ≥ 30 seconds. Break on a segment change, unavailable score or non-exceedance. A switch change alone is irrelevant. Reject duplicates and reversed timestamps before mutation. The synthetic sequence produced four episodes for each detector. State is volatile. A fresh instance begins with no history. Explicit reset clears IDs and timing. Reusing state for another stream, model or mode is rejected. [Evidence](reports/anomaly_detection_final/alert_state_transition_tests.csv)

A synthetic above-cutoff sequence at 0, 10, 20 and 30 seconds qualifies at 30 seconds. The next sample at 51 seconds starts pending again because 21 exceeds 20. A sample exactly 20 seconds after its predecessor would keep continuity. The positions of chunk boundaries do not enter the rule.

![gap](reports/anomaly_detection_final/plots/gap.png)

## 20. Standardized output

Stateless rows contain model identity, time, segment, score, threshold, mode, reason and raw decision. Their alert state is not_evaluated. Updating a stream adds timing, local episode identity, active count and reset reason. The synthetic missing row had null score and decision. Strict JSON encoding rejects nonfinite tokens. A valid non-exceedance, an unavailable score and an unevaluated alert require different operator responses. Null preserves that distinction. [Evidence](reports/anomaly_detection_final/synthetic_example.json)

The [field contract](docs/anomaly_inference_contract.md) specifies types and units. Local episode IDs are scoped to a stream instance and reset cycle. Consumers must distinguish unscorable from normal and score-only from alert-evaluated.

## 21. Explanation capabilities

Global reports the signed extremum with its reading and reference. PCA returns squared residuals, family totals and percentages 100rⱼ²/SPE. For zero SPE, shares and largest contributor remain undefined. Checks covered 32 valid validation examples per model. IF-C explicitly reports feature attribution unavailable. Correlated rolling features can share the same physical source. A reconstruction discrepancy suggests what to inspect. It cannot establish mechanical causality. [Evidence](reports/anomaly_detection_final/explanation_parity.csv)

## 22. Serialization round trip

Compare original and independently restored scores on aligned rows. For absolute differences eᵢ = abs(originalᵢ − restoredᵢ), report maximum and arithmetic mean over finite pairs. Compare missing masks separately. Predeclared absolute and relative tolerances were 10⁻¹² with zero permitted decision changes. Maximum and mean errors were exactly zero for every detector. Small numerical differences around a strict threshold can reset an entire run. An acceptable average error could still hide an operational change. [Evidence](reports/anomaly_detection_final/score_parity.csv)

| model | bytes | method | structure |
| --- | --- | --- | --- |
| Global | 512 | unchanged local reference | ordered float64 mean and positive standard deviation |
| IF-C | 4661437 | unchanged local reference | 200 trees, max_samples=1024, seed=42 |
| PCA-C | 25890 | unchanged local reference | 11 of 30, maximum orthogonality error 1.887379141862766e-15 |

[Machine-readable results](reports/anomaly_detection_final/serialization_verification.csv)

The comparison restored original references with the historical loaders, then loaded the same immutable bytes through the new loader. Exact checks covered Global means and scales, all tree nodes and values, and scaler and PCA arrays. The engine avoids a second serialization format. Consult [the original and packaged digests](reports/anomaly_detection_final/serialization_verification.csv).

## 23. Numerical parity

The original calculation and new batch stream agreed at every finite position. Mask equality was checked separately. No score-error histogram is shown because all errors collapse to zero. The scatter plots thin finite pairs to every 80th row for display only.

| model | rows | valid | max_error | mae | mask_equal | decision_changes |
| --- | --- | --- | --- | --- | --- | --- |
| Global | 262665 | 262665 | 0 | 0 | True | 0 |
| IF-C | 262665 | 260842 | 0 | 0 | True | 0 |
| PCA-C | 262665 | 260842 | 0 | 0 | True | 0 |

[Machine-readable results](reports/anomaly_detection_final/score_parity.csv)

![Global](reports/anomaly_detection_final/plots/Global.png)

## 24. Validation replay

The only observation-level read in the verification harness projected timestamp, segment_id and 30 required features from validation.parquet. The historical primary boolean decision and missing-mask hashes matched. Both threshold modes were checked against the original decisions and notebook persistence helpers. No validation labels were needed. All six streams matched active positions, activation timestamps and counts per episode.

| model | mode | episodes | active | changes |
| --- | --- | --- | --- | --- |
| Global | primary | 50 | 1745 | 0 |
| Global | diagnostic | 50 | 1745 | 0 |
| IF-C | primary | 114 | 941 | 0 |
| IF-C | diagnostic | 92 | 792 | 0 |
| PCA-C | primary | 49 | 1091 | 0 |
| PCA-C | diagnostic | 48 | 1083 | 0 |

[Machine-readable results](reports/anomaly_detection_final/decision_parity.csv)

## 25. Held-out replay authorization

Repeatability checks a fixed setup. Reproducibility also depends on preserving code, data, environment and provenance. Step 16 verified saved Step 15 digests and replayed validation only. Step 15 replay(reason) writes separately and reuses the original gate. Its prior authorization does not authorize a new test read. Separate explicit approval is required. Compare chronological scores, missing masks, decisions, counts, episode boundaries, matches, exposure and lead. Runtime and timestamps vary. Saved hashes alone cannot establish independent test reproduction. [Evidence](reports/anomaly_detection_final/replay_verification.json)

**HELDOUT_REPLAY_PENDING_AUTHORIZATION.** The saved three score digests and 12 decision digests are recorded in [replay verification](reports/anomaly_detection_final/replay_verification.json). Saved files were verified by hash. No fresh held-out confusion matrices, episode matches, missing masks, exposure totals or lead times were generated. Any later exact replay requires prior explicit permission and a reason, plus separate timestamped outputs. The historical replay helper accepts the earlier approval record, so it must not be treated as an authorization control for a new run.

## 26. Batch and sequential parity

Compare one-row calls and chunks of 3, 4, 5, 6, 7, 11 and 15 rows against batch results. The 20-row synthetic stream exercises activation and interruptions. The first 64 validation rows include 33 scorable temporal positions. All 48 model, fixture and size combinations agreed. Full validation also matched the original episode helper in both modes. The scorer receives prepared inputs. An online history buffer must independently reproduce feature values, warm-up rules and segment boundaries. [Evidence](reports/anomaly_detection_final/chunked_alert_parity.csv)

| model | fixture | rows | valid | max_error | decision_changes | active | episodes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Global | synthetic | 20 | 18 | 0 | 0 | 6 | 4 |
| Global | validation | 64 | 64 | 0 | 0 | 0 | 0 |
| IF-C | synthetic | 20 | 18 | 0 | 0 | 6 | 4 |
| IF-C | validation | 64 | 33 | 0 | 0 | 0 | 0 |
| PCA-C | synthetic | 20 | 18 | 0 | 0 | 6 | 4 |
| PCA-C | validation | 64 | 33 | 0 | 0 | 0 | 0 |

[Machine-readable results](reports/anomaly_detection_final/batch_sequential_parity.csv)

## 27. Chunk-boundary alert parity

One state object per model and stream survived boundaries during qualification, at activation and across active spans. Cases covered discontinuities, unavailable rows and segment transitions. Each synthetic model produced six active readings in four episodes. The short validation slice had no active episodes. Full validation supplied positive operational cases. The separate synthetic gap example isolates an active-to-pending reset.

![timeline](reports/anomaly_detection_final/plots/timeline.png)

## 28. Computational performance

Measurements used Windows 11 on an Intel64 Family 6 Model 191 processor with 16 physical cores, 24 logical processors and 16,886,128,640 RAM bytes. The approved runtime is listed below. Peak Windows process working set reached 548,835,328 bytes during the combined validation harness. Cumulative process peaks include reference arrays and prior models, so a per-model memory ranking would be misleading.

| Package | Version |
| --- | --- |
| bottleneck | 1.4.2 |
| joblib | 1.4.2 |
| matplotlib | 3.10.0 |
| numpy | 2.1.3 |
| pandas | 2.2.3 |
| psutil | 7.2.2 |
| pyarrow | 19.0.0 |
| python | 3.13.5 |
| scikit-learn | 1.6.1 |
| scipy | 1.15.3 |

Use perf_counter around each operation. Throughput is N/T rows per second for N observations in T seconds. T/N averages over a batch. Single-request latency requires separate calls. A 2,048-row batch reached about 211k, 77k and 196k rows/s for Global, IF-C and PCA-C. These are local timings without transport or streaming features. A fresh process pays initialization costs. Retaining a verified engine avoids repeated loading. The filesystem cache can still be warm even in a fresh process. Each in-process operation used one warm-up then five timed calls, except 25 for single calls and warm feature metadata. P95 is descriptive only for the latter 25-call series. A separate five-process experiment timed the first constructor after imports with no model warm-up. No OS cache flush was attempted.

| model | repetitions | min_ms | median_ms | max_ms |
| --- | --- | --- | --- | --- |
| Global | 5 | 27.1214 | 29.0682 | 30.7103 |
| IF-C | 5 | 57.2406 | 59.448 | 59.7601 |
| PCA-C | 5 | 37.3424 | 40.983 | 44.2712 |

[Machine-readable results](reports/anomaly_detection_final/first_load_in_new_process.csv)

| model | operation | n | reps | median_s | min_s | max_s | p95_s | per_row_s | rows_per_s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Global | fresh_load | 1 | 5 | 0.0127287 | 0.0114905 | 0.0157564 | — | 0.0127287 | 78.56262 |
| Global | warm_features | 1 | 25 | 1.99987e-07 | 9.998621e-08 | 6.000046e-07 | 2.999994e-07 | 1.99987e-07 | 5000326 |
| Global | one | 1 | 25 | 0.0021787 | 0.0019446 | 0.0025955 | 0.00256624 | 0.0021787 | 458.9893 |
| Global | batch | 32 | 5 | 0.0020596 | 0.0019562 | 0.0023976 | — | 6.43625e-05 | 15537 |
| Global | batch | 256 | 5 | 0.0031113 | 0.0029698 | 0.0038243 | — | 1.215352e-05 | 82280.72 |
| Global | batch | 2048 | 5 | 0.0097066 | 0.0095396 | 0.0127604 | — | 4.739551e-06 | 210990.5 |
| Global | projection | 2048 | 5 | 0.0005439 | 0.0004678 | 0.0006345 | — | 2.655762e-07 | 3765398 |
| Global | explain_batch | 256 | 5 | 0.0072898 | 0.00668 | 0.0076294 | — | 2.847578e-05 | 35117.56 |
| Global | alerts | 2048 | 5 | 0.0193841 | 0.0189702 | 0.0208456 | — | 9.464893e-06 | 105653.6 |
| IF-C | fresh_load | 1 | 5 | 0.0447751 | 0.0432531 | 0.0453715 | — | 0.0447751 | 22.33384 |
| IF-C | warm_features | 1 | 25 | 2.000015e-07 | 1.000008e-07 | 4.00003e-07 | 2.800021e-07 | 2.000015e-07 | 4999962 |
| IF-C | one | 1 | 25 | 0.009639 | 0.0092002 | 0.0104747 | 0.01030166 | 0.009639 | 103.7452 |
| IF-C | batch | 32 | 5 | 0.0098394 | 0.0091966 | 0.0108176 | — | 0.0003074813 | 3252.231 |
| IF-C | batch | 256 | 5 | 0.0118684 | 0.0113453 | 0.0130929 | — | 4.636094e-05 | 21569.88 |
| IF-C | batch | 2048 | 5 | 0.0267629 | 0.0264872 | 0.0488106 | — | 1.306782e-05 | 76523.84 |
| IF-C | projection | 2048 | 5 | 0.0008109 | 0.0007504 | 0.0010751 | — | 3.959473e-07 | 2525589 |
| IF-C | explain_batch | 256 | 5 | 0.0125595 | 0.0118557 | 0.0130531 | — | 4.906055e-05 | 20382.98 |
| IF-C | alerts | 2048 | 5 | 0.0205541 | 0.0197384 | 0.0207808 | — | 1.003618e-05 | 99639.49 |
| PCA-C | fresh_load | 1 | 5 | 0.0123411 | 0.0118677 | 0.0138477 | — | 0.0123411 | 81.03005 |
| PCA-C | warm_features | 1 | 25 | 2.000015e-07 | 1.000008e-07 | 4.00003e-07 | 2.800021e-07 | 2.000015e-07 | 4999962 |
| PCA-C | one | 1 | 25 | 0.0030246 | 0.0028631 | 0.0035538 | 0.00346322 | 0.0030246 | 330.6222 |
| PCA-C | batch | 32 | 5 | 0.0028623 | 0.0026323 | 0.0031902 | — | 8.944687e-05 | 11179.82 |
| PCA-C | batch | 256 | 5 | 0.0038356 | 0.0036676 | 0.0039991 | — | 1.498281e-05 | 66743.14 |
| PCA-C | batch | 2048 | 5 | 0.0104566 | 0.0101544 | 0.0106035 | — | 5.105762e-06 | 195857.2 |
| PCA-C | projection | 2048 | 5 | 0.0008393 | 0.0008274 | 0.0008788 | — | 4.098145e-07 | 2440129 |
| PCA-C | explain_batch | 256 | 5 | 0.022044 | 0.0215756 | 0.0233195 | — | 8.610938e-05 | 11613.14 |
| PCA-C | alerts | 2048 | 5 | 0.0200882 | 0.0199386 | 0.0207207 | — | 9.808691e-06 | 101950.4 |

[Machine-readable results](reports/anomaly_detection_final/computational_benchmark.csv)

Warm access means reading feature metadata on a retained engine. Projection measures named selection and schema checks. Per-row validity is included in scoring. The alert timing includes an explicit reset per batch. At 256 rows, requesting explanations added about 4.18 ms for Global and 18.21 ms for PCA-C relative to separate batch medians. IF-C returned only an unavailable marker. The Step 15 timings excluded this standardized interface and used different row counts.

![scaling](reports/anomaly_detection_final/plots/scaling.png)

## 29. Error handling

Request errors reject invalid schema or mode. Fatal integrity failures prevent loading. Missing numeric inputs remain row-level interruptions. The machsense.anomaly logger attaches operation-specific attributes including model identity, counts, duration, exception category or reset reason. It does not log whole sensor records. Corrupt state requires an explicit reset. Track unavailable rows separately from normal scores, then alert workload, reset reasons and latency by model version. A drop in alerts can also mean lost measurements. [Evidence](reports/anomaly_detection_final/error_handling_verification.csv)

## 30. Observability

The logger emits structured attributes on operation-specific records. Aggregate scorable and unavailable counts support coverage monitoring. Reset causes distinguish missing data from segment changes. Rejected requests include exception category. A future adapter would need a structured formatter, delivery guarantees, access controls and retention limits. No external telemetry was configured.

## 31. Automated tests

Discover existing suites with the approved Anaconda environment. Synthetic tests exercise typed inputs, trust failures, score direction, exact equality, time boundaries, JSON and independent streams. All 81 new cases and 193 previous cases passed with no errors or skips. Existing ordinary tests use synthetic inputs and historical metadata. Silent fallback could label an unavailable sensor normal. The negative tests verify that integrity failures surface before deserialization and malformed input is never treated as a healthy observation. [Evidence](reports/anomaly_detection_final/automated_test_summary.csv)

| total | new | passed | failed | errors | skipped | elapsed_s | python |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 274 | 81 | 274 | 0 | 0 | 0 | 1.765539 | 3.13.5 |

The two existing empty placeholder suites add no tests. The [case log](reports/anomaly_detection_final/error_handling_verification.csv) lists the new passing cases. The original 193 cases ran alongside them.

## 32. Leakage audit

Only prepared validation features entered new numerical verification. Named feature selection excluded labels. The audit reviewed the projection, original split configuration, historical approval, four recorded Step 15 accesses, stored scores, earlier helpers and AST calls. The input validation tests change extra labels without moving scores. No new detector training, calibration, parameter search, data export to upstream paths or candidate replacement occurred. Earlier exploratory notebooks used the entire dataset.

## 33. Causality audit

Historical reference logic uses both labels equal to zero. The historical scikit-learn estimators and scaler were restored without fitting. Temporal transformations depend on Notebook 04 segment-aware preparation. Nine historical feature-family audit entries recorded successful checks. This review did not regenerate any features. Offline event evaluation matches each qualifying activation to the first eligible future onset within 24 hours. Exposure counts connected seconds clipped by the exclusive partition boundary and assumed log endpoint. Missing scores break the monitoring clock. [Recorded feature checks](reports/anomaly_detection_final/causality_audit.csv)

## 34. Historical reporting correction

The saved training references excluded both positive labels. Validation informed calibration and the shortlist. Notebooks 01 and 02 explored the entire dataset. Earlier exposure may have shaped hypotheses. Check the corrected common coverage fractions 260,842/262,665 and 362,179/364,956. All six corrected rows and the unaffected records reconciled. Source checks, historical hashes and instrumented execution support a bounded claim. They cannot prove the absence of every past influence or verify a future streaming implementation. [Evidence](reports/anomaly_detection_final/reporting_correction_verification.json)

The original six coverage rows used validation coverage of 1 within a prefiltered intersection. The [aligned comparison](reports/heldout_evaluation/aligned_validation_test_comparison.csv) gives 99.30596% and 99.23909%, a change of −0.06687 percentage points or about −0.06734% relative. All other rows agreed. The first export and audit note remain intact.

## 35. Architecture diagrams

Follow the architecture from historical training through trusted loading and named feature projection to score-only records and optional alert state. Event matching and exposure normalization belong to a separate offline path. The architecture document shows eleven diagrams, including future interfaces. Labels cannot enter the online score matrix. A causal feature builder would supply prepared rows. A service could route ordered streams and persist outputs. Authentication, concurrency and delivery guarantees would require independent engineering. [Evidence](reports/anomaly_detection_final/governance_record.json)

[Eleven architecture diagrams](docs/anomaly_detection_architecture.md)

## 36. Model card

The [research model card](docs/anomaly_model_card.md) describes the intended population, training and calibration lineage, local artifact trust, primary metrics, missing-feature behavior, unsupported uses and requirement for human oversight. No score is a calibrated failure probability.

## 37. Reproduction instructions

Use the original repository layout with pinned runtime and verified artifact references. Run the synthetic example from the repository root. Its six timestamps go from pending through activation, missingness and a fresh pending run. No historical notebook execution or dataset is needed for the example. A clone without the trusted binaries cannot load the temporal candidates. One authoritative file avoids divergent copies. Portability then depends on restoring the exact trusted bytes and environment. [Evidence](reports/anomaly_detection_final/synthetic_example.json)

Follow the [PowerShell reproduction guide](docs/anomaly_reproduction_guide.md). Keep the original Git history and preserve working-tree line endings for byte-sensitive evidence. The loader verifies Python and package versions. Tree representation, floating-point accumulation, serialization formats and strict comparisons can all change across runtimes.

## 38. Graph inventory

Eighteen figures combine related questions in shared panels. Synthetic timelines show interruption and qualification. Historical comparisons use saved aggregate values only. Benchmark figures are local observations. All PNGs passed structural verification.

| figure | interpretation |
| --- | --- |
| [Global  /  Restored score compared with original](reports/anomaly_detection_final/plots/Global.png) | All finite scores agree exactly in the full replay. Display points overlap. |
| [IF-C  /  Restored score compared with original](reports/anomaly_detection_final/plots/IF-C.png) | All finite scores agree exactly in the full replay. Display points overlap. |
| [PCA-C  /  Restored score compared with original](reports/anomaly_detection_final/plots/PCA-C.png) | All finite scores agree exactly in the full replay. Display points overlap. |
| [Absolute score error](reports/anomaly_detection_final/plots/errors.png) | Every error is zero. Both the maximum and mean are zero for each detector. |
| [Single-row replay](reports/anomaly_detection_final/plots/single.png) | All rows agree. Bounded fixtures do not establish live feature parity. |
| [All chunk sizes](reports/anomaly_detection_final/plots/chunks.png) | All rows agree. Bounded fixtures do not establish live feature parity. |
| [Qualification and interruption](reports/anomaly_detection_final/plots/timeline.png) | 30 s qualifies. Missing rows at 50 and 170 s interrupt activity. Segment changes at 130 s. |
| [Continuity across a recording gap](reports/anomaly_detection_final/plots/gap.png) | A 21-second gap resets an active run. The first new sample starts at zero. |
| [Registered file sizes](reports/anomaly_detection_final/plots/size.png) | The forest is the largest. File size does not measure process memory. |
| [Fresh engine construction](reports/anomaly_detection_final/plots/fresh_load.png) | Includes verification and deserialization. OS caches may be warm. |
| [One model-ready observation](reports/anomaly_detection_final/plots/one.png) | IF-C has the highest median latency. Transport is excluded. |
| [Throughput for 2,048 rows](reports/anomaly_detection_final/plots/throughput.png) | Global leads in this workload. Scoring includes output records. |
| [Batch size and throughput](reports/anomaly_detection_final/plots/scaling.png) | Larger batches amortize request overhead. Legend gives rows per call. |
| [ROC area](reports/anomaly_detection_final/plots/roc_auc.png) | All three ranking areas rose. Points overlap in time. |
| [Average precision](reports/anomaly_detection_final/plots/average_precision.png) | PCA-C has the highest recorded F4 AP. Event evidence is sparse. |
| [First matched lead](reports/anomaly_detection_final/plots/lead_seconds.png) | IF-C activated earliest in each period. Lead does not measure duration. |
| [Review workload](reports/anomaly_detection_final/plots/Unmatched_episodes_per_monitored_day.png) | Global has the lowest F4 burden. Unmatched alerts need review. |
| [Longest matched activity](reports/anomaly_detection_final/plots/duration.png) | IF-C peaked at 30 seconds on F4. No F4 match sustained five minutes. |

## 39. Research candidate assessment

All three frozen components remain independently usable for model-ready research inference. Global has the simplest explanation and lowest recorded F4 burden. IF-C warned earliest but briefly. PCA-C ranked F4 points best by ROC area and AP. No post-test rule selects a winner. The historical protocol and results remain unchanged. Can an upstream causal feature builder reproduce the prepared inputs on independent streams with gaps and restarts? That verification requires a separate scope. No supervised or deployment work began. [Evidence](reports/anomaly_detection_final/final_research_conclusion.json)

| model | roc_auc | average_precision | recall | Matched_episodes | Unmatched_episodes | lead_seconds | longest_s | Unmatched_episodes_per_monitored_day |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Global | 0.8430195 | 0.05736924 | 0.03120453 | 9 | 33 | 4043 | 297 | 0.7862874 |
| IF-C | 0.8651072 | 0.0982305 | 0.09571011 | 56 | 110 | 46633 | 30 | 2.640935 |
| PCA-C | 0.8963459 | 0.1130687 | 0.05638609 | 12 | 66 | 22096 | 218 | 1.584561 |

[Machine-readable results](reports/anomaly_detection_final/candidate_assessment.csv)

The table reproduces Step 15 primary available results. The validation shortlist was informed by F3. IF-C’s 56 matches on F4 refer to the same failure and its longest span was only 30 seconds. PCA-C’s initial F4 match lasted one active observation. Global’s longest match lasted 297 seconds. A match establishes temporal proximity. It cannot establish causality.

## 40. Production readiness

The matrix separates verified research engineering from missing operational evidence. F4 had about 71% warning-window coverage. All three matched it, but none sustained a five-minute match. The saved lead and workload results answer different questions. Independent failures, complete maintenance logs, useful warning requirements and operator limits remain unresolved. Tests establish behavior under specified inputs. They cannot establish safe response actions, adequate warning value, monitoring reliability or acceptance by maintenance staff. [Evidence](reports/anomaly_detection_final/production_readiness_matrix.csv)

| stage | item | status | evidence |
| --- | --- | --- | --- |
| Research | Artifact integrity | Verified | frozen_artifact_verification.csv and automated_test_summary.csv |
| Research | Automated testing | Verified | frozen_artifact_verification.csv and automated_test_summary.csv |
| Research | Reproducibility | Partially verified | Validation replay, prior EDA and one partial F4 event |
| Research | Historical leakage limitations | Partially verified | Validation replay, prior EDA and one partial F4 event |
| Research | Warning reliability | Partially verified | Validation replay, prior EDA and one partial F4 event |
| Research | Held-out replay | Pending authorization | HELDOUT_REPLAY_PENDING_AUTHORIZATION |
| Inference | Model loading | Verified | error_handling_verification.csv and chunked_alert_parity.csv |
| Inference | Input validation | Verified | error_handling_verification.csv and chunked_alert_parity.csv |
| Inference | Batch inference | Verified | error_handling_verification.csv and chunked_alert_parity.csv |
| Inference | Single-observation inference | Verified | error_handling_verification.csv and chunked_alert_parity.csv |
| Inference | Alert-state parity | Verified | error_handling_verification.csv and chunked_alert_parity.csv |
| Inference | Explanations | Partially verified | Global and PCA available. IF-C unavailable |
| Integration | Streaming feature parity | Not verified | Outside model-ready serial inference |
| Integration | API integration | Not verified | Outside model-ready serial inference |
| Integration | Database integration | Not verified | Outside model-ready serial inference |
| Integration | Concurrency | Not verified | Outside model-ready serial inference |
| Integration | Load testing | Not verified | Outside model-ready serial inference |
| Deployment | Independent failure evidence | Not verified | No approved deployment evidence |
| Deployment | Maintenance-log completeness | Not verified | No approved deployment evidence |
| Deployment | Workload acceptance | Not verified | No approved deployment evidence |
| Deployment | Authentication | Not verified | No approved deployment evidence |
| Deployment | Authorization | Not verified | No approved deployment evidence |
| Deployment | Monitoring | Not verified | No approved deployment evidence |
| Deployment | Incident handling | Not verified | No approved deployment evidence |
| Deployment | Rollback | Not verified | No approved deployment evidence |
| Deployment | Operator approval | Not verified | No approved deployment evidence |
| Deployment | Industrial safety | Not verified | No approved deployment evidence |

## 41. Known limitations

Only four failures were documented across the dataset, with one eligible event per formal comparison. The test period was historically explored. Positive rows are temporally dependent. F4 coverage was 70.60–70.96%. Unmatched activations are not necessarily confirmed false alarms. Neither a single hit nor a single miss establishes stable performance across future failures.

## 42. Unresolved issues

Independent failures, upstream parity, maintenance-log completeness, useful intervention time and acceptable workload remain unresolved. State is volatile. Concurrency, application authentication, incident handling and safety approval have no deployment evidence. Fresh held-out replay needs new authorization and remains optional for this package.

## 43. Git status

Step 16 changes are unstaged. HEAD remains ea12006. No commit, push, merge or historical cleanup was performed. The pre-existing Step 14 modifications and untracked documents remain separate. The final evidence manifest excludes itself and final_checksums.json. The latter anchors the manifest and source and document files, and excludes its own bytes.

## 44. Final Notebook 05 status

The notebook now has 455 cells with the previous 407 preserved. All 24 new review and demonstration cells executed in isolation. The old missing ID at index 6 remains untouched. Notebook validation was performed on a deep copy. No fully executed historical notebook is claimed.

## 45. Recommended next stage

Define a separate validation plan for causal online feature parity under warm-up, gaps, restarts and out-of-order telemetry. Establish service and safety requirements with maintainers before integration. Any future test-informed development requires independent evaluation evidence. Notebook 06 has not started.
