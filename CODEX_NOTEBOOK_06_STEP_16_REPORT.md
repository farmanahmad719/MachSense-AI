# Notebook 06 · Step 16 · Frozen inference and engineering audit

**96/96 frozen configurations loaded and passed synthetic numerical and decision checks.** All 96 native event-window traces reproduced their saved activation and episode results. Full historical stream replay remains unavailable. Offline reproducibility does not establish reliable industrial prediction.

[Evidence index and graphs](reports/failure_prediction/frozen_inference/v1/review.md) · [Machine-readable audit](reports/failure_prediction/frozen_inference/v1/final_audit.json) · [Source](src/failure_inference.py) · [Tests](reports/failure_prediction/frozen_inference/v1/automated_tests.txt)

## 16.1–16.3 · Trusted artifacts

Preflight ran the archive-aware historical verifier and the mentor-review verifier before appending cells. The [Step 15 snapshot](archive/notebooks/failure_prediction/steps_01_15/v1/06_failure_prediction.ipynb) preserves all 261 previous cells. Historical step manifests still reference the original notebook bytes. The Step 16 audit resolves the sealed Step 15 digest against that snapshot and checks equality of the entire old cell prefix. The clarified reading copies identify fold 2 as evaluating event F3. Their unmodified report text and corrected statements were checked against the originals.

- Step 13 registry SHA-256 `6b302c5822644529a8d52d366462342df0cd937c7e458a52c1546c3d71a0179b`
- Step 15 protocol SHA-256 `bfd7156eba89d997ad75c0d76336a7e544e9d119c363eb0101d2049f9a788e01`
- Package manifest SHA-256 `c33f358fcf93d07569a5a22d51f2d8428e92f0adec14aebadfa4bb2ace4e54e0`

The reference package binds three families × two folds × four horizons × two sets × two weights. Each entry identifies training fold, evaluated event, schema, artifact digests, threshold, timing, orientation, readiness and versions. The F2 token in RF-U-F2-1h-A denotes fold 2. All 32 LR scalers and all 96 estimators retain their original paths and bytes. The 96 saved evaluation arrays were hash-checked, without scoring observations.

The trusted source pins the package manifest. The loader checks the metadata files, runtime, threshold registry, registered directory, file name and SHA-256 of the exact bytes deserialized. LR and forest use local joblib bytes. XGBoost loads native UBJ bytes. Hashes detect change against the trusted reference. An attacker controlling both code and manifest could substitute malicious data. Pickle remains unsafe for untrusted sources.

## 16.4–16.9 · Interface contract

Pass timezone-naive datetime values in increasing order within each stream and model, a nonempty string stream ID, integer segment ID and ordered numeric TP2, H1, DV_pressure, Reservoirs, Oil_temperature, Motor_current. Use the original processed scale. The frozen input registry specifies numeric type without a complete unit contract. No units were guessed. This interface does not ingest unverified raw telemetry. Unexpected columns, reordered inputs, missing fields, ambiguous timestamps, duplicates and reversals fail before state is committed. Numeric nulls and nonfinite measurements abstain. No label or future knowledge is required.

A session retains at most seven TP2 and motor-current pairs per model and stream, plus timestamps, segment and alert state. Each temporal triple is x[t−6], Σᵢ₌₀⁶ x[t−i]/7 and x[t]−x[t−6]. Irregular sampling changes the elapsed span. A missing participating sensor invalidates dependent rolling windows. Missing H1 affects its current row only. Gaps above 20 seconds and segment changes discard prior history. A gap exactly 20 seconds preserves it. Keep sessions separate across partitions. Reset explicitly when a stream identity is reused. Session mutation is single-caller and process-local.

For LR use the fitted StandardScaler and decision_function, for RF the original positive-class predict_proba after [0,1] checks, and for XGBoost output_margin=True. The score is compared as a Python float with the exact Step 13 threshold. Strict greater-than excludes equality. Null decisions reset persistence and remain unavailable. A raw run must span 30 elapsed seconds. The first qualifying observation activates the episode without backdating. No automated intervention is implied.

```python
from src.failure_inference import load_model, StreamState
from scripts.inference_exercise import fixture

model = load_model("LR-U-F1-1h-B")
state = StreamState()
frame = fixture()
first = model.score_batch(frame.iloc[:7], state)
next_row = model.score_observation(frame.iloc[7].to_dict(), state)
```

The first row yields warm-up with null score and decisions. Row eight has score 0.9906052803423755, threshold −5.413090701039733, ten seconds of exceedance and pending status. This is not a 99% risk estimate. Use the loaded object to avoid repeating verification on every call. Module-level convenience functions load on each invocation.

## 16.10–16.11 · Two replay scopes

The 36-row constructed fixture contains a 20-second gap, a 21-second gap, a segment boundary, missing TP2 and infinite Reservoirs. The ordered path is compared with eight chunks and single observations, then with three repeated whole batches. All 48 raw models scored 34 rows each. The 48 temporal models scored 14 each. Step 5 eligible feature values matched exactly on this fixture. There were 55 synthetic episodes across model runs. Availability, reset reasons, raw and persistent decisions, activation times and episode identities agreed. Reloaded discrete-state digests matched 96/96.

Maximum absolute batch versus single difference was 5.68434×10⁻¹⁴, versus chunks 4.26326×10⁻¹⁴, and between repeated batches 1.11022×10⁻¹⁶. The check is |a−b| ≤ 10⁻¹² + 10⁻¹²|b| for numerical scores only. This allows small floating-point reduction differences. No tolerance enters decisions.

An initial benchmark size lookup used incorrect Path indexing and was fixed before recording results. An initial byte-identity assertion also exposed RF variation. The original numerical and state checks were retained. Of 288 repeated batches, 254 were numerically identical. All 34 nonidentical repeats came from the parallel forest, consistent with final-bit summation order effects. No model setting changed. LR batch shape also affects last bits. XGBoost matched exactly. A fresh pass found 322 exact ties and a smallest nonzero absolute threshold distance of 0.0006349396653320127. No decision changed. Exact arithmetic equality on arbitrary future inputs, different runtimes or adversarial near-threshold scores is not established.

[Saved-window replay](reports/failure_prediction/frozen_inference/v1/window_replay.csv) used 359,784 trace entries across 96 configurations, including 108 unavailable positions. The stored score, segment, relative time and flags were used directly. Minutes converted to seconds were checked within 10⁻⁹ seconds of integer seconds. No window started above cutoff or carried an active episode. All raw exceedance masks, active masks, first activations, 203 matched spans, counts and durations agreed. Missing trace flags represent absence of an exceedance, while API decisions stay null. Defined leads matched within 10⁻¹⁰ minutes.

**Complete historical replay is unavailable.** The traces do not retain full-fold unavailable rows and segments or full shared-support histories. Reconstructing all unmatched episodes, exposure and workload from score-only NPZs would require unsupported continuity assumptions. No datasets were reopened and no real scores were generated.

## 16.12–16.14 · Testing and local cost

[109 tests passed](reports/failure_prediction/frozen_inference/v1/robustness_test_results.csv), 0 failed, 0 skipped. This includes 26 new and 83 regression tests. Coverage includes digest and runtime rejection, path allowlisting, schema and atomic validation, causal history, prefixes, state isolation, frozen library calls, threshold semantics, maturity, exposure, episodes, comparisons and protocol preservation. Fit-based historical experiments were excluded. Tests do not establish distributed state recovery, concurrent writes, latency under load or independent field behavior.

| Family | Verified load ms | First batch ms | Warm batch ms | Warm observation ms | Input rows/s | Bundle bytes |
|---|---:|---:|---:|---:|---:|---:|
| LR | 43.82 | 7.87 | 6.90 | 4.12 | 5,217 | 2,702 |
| RF | 100.94 | 43.82 | 42.39 | 39.45 | 849 | 2,572,313 |
| XGB | 59.17 | 8.35 | 7.67 | 4.25 | 4,698 | 201,475.5 |

Family medians cover 32 configurations each. Load includes integrity checks. First batch follows one load per configuration without clearing OS caches. Warm costs use three timings per model, with six rows of history before a single observation. Input throughput includes abstentions. Separate available-row throughput is in [measurements](reports/failure_prediction/frozen_inference/v1/computational_metrics.csv). Peak sampled process working-set high-water mark was 198,168,576 bytes, including libraries and previous models. Serialized session medians were 268 bytes for A and 410 for B. These approximate storage size, not resident heap usage. Historical benchmarks remain unchanged. No service guarantee follows.

![Measured parity](reports/failure_prediction/frozen_inference/v1/plots/parity.png)

## 16.15–16.16 · Reproduction and disposition

Run these read-only checks in the recorded Anaconda environment from the repository root. The full reference package requires the original local ignored binaries and traces. Run only the appended Step 16 cells for interactive review.

```powershell
& ~/anaconda3/python.exe -B -m scripts.inference_guard failure_audit verify
& ~/anaconda3/python.exe -B -m unittest discover -s tests -p test_failure_inference.py
git diff --check
```

The Step 16 guard blocks Python dataset opens. Its initial extension rule also blocked a historical correlation report. The exact report path was allowed solely for hashing. The [access audit](reports/failure_prediction/frozen_inference/v1/data_access_audit.json) documents the guard scope. This is not OS-level native-library instrumentation. No fitting, calibration, threshold adjustment, real prediction, held-out access, model selection or deployment occurred.

[Final audit](reports/failure_prediction/frozen_inference/v1/final_audit.json) · [Package manifest](reports/failure_prediction/frozen_inference/v1/package_manifest.json) · [Integrity record and Git status](reports/failure_prediction/frozen_inference/v1/artifact_integrity_manifest.json)

**REPRODUCIBLE_OFFLINE_RESEARCH_CANDIDATE**. Engineering checks apply to the frozen environment, constructed inputs and retained evidence. Independent validation and production release remain unavailable.
