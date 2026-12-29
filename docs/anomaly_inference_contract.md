# MachSense model-ready inference contract v1

Use `AnomalyInferenceEngine.from_registry(model_id='Global')` from src.anomaly_inference. Each instance holds one verified snapshot. Use IF-C or PCA-C independently. The [registry](../configs/anomaly_inference_registry.json) records exact names, order, versions and thresholds. No path or numeric cutoff is accepted.

## Input

- score_batch accepts a nonempty pandas DataFrame. All column names must be unique. Results follow positional order even with repeated index labels. Stateless scoring does not require chronological ordering.
- timestamp must be a nonmissing timezone-naive pandas datetime in the project clock. segment_id must be a nonmissing integer. Chronological processing requires strictly increasing times per stream. No timezone conversion or physical range filter is applied.
- Global takes TP2, H1, DV_pressure, Reservoirs, Oil_temperature and Motor_current. Both temporal detectors require the 30 precomputed features in engine.features. Provide actual segment-aware history upstream. A single raw sample cannot supply rolling, lagged or smoothed features.
- Provide integer or real floating columns. Missing or infinite input values interrupt only the affected rows. Missing columns, complex numbers, booleans, mixed strings and malformed metadata reject a request. The engine selects ordered names. Extra fields including labels, event IDs and optional operating context are excluded.
- score_one(timestamp, segment_id, features) accepts the same contract with a mapping and explicit timestamp and segment arguments. An individual missing numeric reading can be supplied as float('nan'). Explicit metadata takes precedence.
- Both methods default to threshold_mode='primary' and explain=False. The only alternative mode is 'diagnostic', reserved for research. Extra input fields cannot override configuration.

## Output

Each row is a JSON-ready mapping. Neither scores nor flags estimate failure probability.

| Fields | Type and meaning |
| --- | --- |
| timestamp, segment_id | ISO timestamp string, integer segment |
| model_id, model_version | Stable name and SHA-256 artifact identity |
| score, threshold, threshold_mode | Nullable numeric score, full-precision cutoff, primary or diagnostic |
| scoring_status, reason | scorable or unscorable, null or missing_or_nonfinite |
| raw_anomaly | Boolean strict exceedance or null when unavailable |
| explanation | Null unless requested and scorable. Global returns sensor, signed_z, absolute_z, observed, mean and std. PCA returns mse, spe, t2, squared residuals, percent, largest feature and sensor_squared. Zero SPE gives null percentages and no largest feature. IF-C explicitly reports unavailable. |
| alert_state, alert_active | not_evaluated and null before state processing. Then normal, pending, active or unscorable. Unknown activity is null. |
| elapsed_exceedance_seconds, episode_id | Seconds from raw start or null for unavailable/unevaluated. Positive local ID only while active. |
| stream_id, reset_reason | Stream identity and optional gap, segment, below_or_equal or unscorable reason after processing |
| activation, active_count, active_span_seconds | ISO start or null, observed active count, seconds through current sample or null. First active row has span zero. |

## State and failures

Use one AlertStream(model_id, stream_id, threshold_mode) per ordered stream. Call update(row, stream_id) only on trusted engine outputs and carry the same object across chunk boundaries. A run activates after at least 30 elapsed seconds. A segment change, gap over 20 seconds, unavailable row or score at or below cutoff breaks it. A switch change alone is irrelevant. A new above-cutoff observation after a break starts pending immediately. Duplicate or reversed timestamps reject before mutation.

Reset explicitly on restart or discarded history. IDs restart at one. There is no persistent state restoration, ordering buffer, synchronization or cross-process coordination. Create fresh instances on mode/version changes. Keep caller-owned stream labels consistent.

SchemaError rejects requests. IntegrityError rejects invalid installations. Unexpected numeric, deserialization and state errors propagate. Stop processing an inconsistent stream and investigate before resetting. No error becomes a normal result. The machsense.anomaly logger attaches operation and category or timing/count fields to log records. Use an application formatter to retain these attributes. Never log full input frames by default.
