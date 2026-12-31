# Explanation contract 1.0

The [machine-readable contract](../../../reports/explainable_ai/v1/explanation_output_contract.json) lists required keys, observed Python types and optional research extensions. Use JSON null when unavailable. No NaN or infinity is permitted.

## Calling convention

Instantiate Explainer with a registered ID. Call local on a Series whose name is its timestamp, or batch on a timestamp-indexed DataFrame containing only the exact ordered feature names. The interface expects ready features. The caller owns upstream history and timestamp validation. The selected method must match the registry. For IF pass an ordered finite training reference and its identifier. LR accepts an optional alternative reference. Reference provenance is the caller's responsibility for direct use. The analysis runner checks the approved draws and recorded digests.

| Fields | Meaning |
|---|---|
| schema_version, model_id, model_version, explanation_method | Contract and frozen adapter identity |
| timestamp, feature_schema_hash, model_artifact_hash | Input key, ordered feature digest and primary artifact digest. Auxiliary hashes are in the registry. |
| reference_id, background_digest, reference_assumptions | Reference identifier, optional replacement-vector digest and coalition semantics. The separate registry hashes whole draws. |
| score, score_type, score_space, threshold, threshold_margin | Frozen output, semantics and strict comparison metadata |
| explanation_available, unavailable_reason, quality_flags | Checked availability, reason for abstention and limitations |
| base_value, feature_contributions, sensor_group_contributions | Bias and signed terms for additive methods. Maximum models return signed deviations. Isolation returns separate feature and joint replacement effects. |
| dominant_sensors, additivity_error, numerical_tolerance | Largest absolute group effect with schema-order ties, absolute reconstruction error and predeclared limit |
| runtime_ms, warning, alert_active | Batch-amortized time, causal disclaimer and unknown historical status by default |
| segment, event, case, input_hash, episode_id | Optional offline enrichment using original identifiers |

A failed artifact check stops loading. Invalid ordered inputs, missing values, unsupported method selection and failed arithmetic checks trigger explicit abstention. The batch policy rejects the whole request when one vector violates the batch contract. Invalid State bits invoke the historical global fallback with a flag. The explanation response may omit a score on abstention. The calling prediction service must retain its independently computed score and decision. It must never substitute zero or treat unknown alert state as inactive.

A future authorized consumer could display the original decision, score space, reference, top effects, active flags and warning separately, keyed by timestamp and immutable identity. Reject unknown versions and stale identity joins. Preserve nulls, surface unavailable reasons and retain human review. No API, dashboard, actuator or operational integration was created.
