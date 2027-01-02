# Telemetry and result contract · version 1

[Machine-readable field order](../../../reports/integrated_inference/v1/telemetry.json) · [Registry](../../../reports/integrated_inference/v1/registry.json) · [Three complete examples](../../../reports/integrated_inference/v1/examples.json)

Pass a dictionary to Pipeline.step or a nonempty ordered list to Pipeline.batch. Use integer version 1, nonblank string asset, integer segment_id and canonical timezone-naive ISO timestamp such as 2026-01-01T00:07:10. Optional arrival follows the same clock. Observation times must strictly increase per asset. Sensor keys are mandatory even when a measurement is null. JSON object key order is immaterial because projection follows the registry. Additional fields are rejected.

Analog values are finite processed numbers in the original scale. TP2, H1, DV_pressure and Reservoirs use bar, Oil_temperature uses °C and Motor_current uses A per the [state report](../anomaly_detection/state_aware_detection.md). Notebook 06 specifies unchanged processed values without unit conversion. COMP, DV_eletric, Towers, MPG, LPS and Pressure_switch accept numeric zero or one. Boolean values, strings, nonfinite numbers and out-of-domain bits are rejected. Null bits allow State to use its frozen global fallback and disable detectors requiring complete bits. No sensor range test or imputation was added.

| Result field | Interpretation |
|---|---|
| version, identity | Output version and digest of the enabled registry, sensor fields, units, reference pin and version |
| asset, timestamp, segment_id | Observation key, also carried by successful explanations |
| quality, missing, reset | Complete or partial input, missing names and history boundary |
| anomaly, ranking | Disjoint maps keyed by model ID. Only rankings have forecast horizons |
| batch_ms | Shared batch processing time before final JSON validation. External wall timings include that validation |
| limitations | Research scope |

Each map entry carries model_id, version, schema, timestamp, horizon_hours, score_type, score, threshold, margin, available, reason, quality_flags, fallback, alert and explanation. The schema matches Notebook 08 feature_hash. The primary threshold is in the model's own score space. Unavailable scores and margins are null. The State fallback object reports use, affected sensor count and reason. Historical diagnostic budgets remain registry metadata only.

An alert reports raw, active, status, elapsed seconds, activation, episode_id, ended_episode and reset. Episode numbers are local to the pipeline identity, asset and model. Status is unavailable, below_or_equal, pending or active. Null active denotes unavailable. A terminating observation identifies the previous episode. A pending run is interrupted by equality, a lower or absent score, a segment change or a gap over 20 seconds. The first observation at or beyond 30 continuous seconds activates it.

Attribution records use the Notebook 08 explanation fields, including method, model and background hashes, signed or unsigned contributions, family groups, baseline, tolerance and applicable additivity error. Disabled, unavailable or failed explanations carry explanation_available=false and unavailable_reason. Interpret deviations, replacement effects, contributions and model margins only within their specified model. No cross-model aggregation, probability conversion, root-cause inference, RUL or control action is defined.

Replay emits a separate rejection event with asset, timestamp and rejected reason for duplicate or late delivery. Other validation errors raise and abort the request. Use api.encode to produce strict JSON. Nonfinite output values fail serialization.
