# Proposed supervised threshold policy v1

**PENDING_HUMAN_APPROVAL** · Research only · No real threshold exists under this proposal.

Require separate explicit authorization for each of frozen-model training-score generation, real threshold calculation and Step 13 evaluation. None is authorized here. Keep the held-out partition locked.

## Reference population

For each fixed model, version, fold, horizon, feature set and weighting choice, use its original training side only. Reconstruct the original causal features, reset history at discontinuities and reproduce the final training mask. Require a known, mature horizon-specific label of zero, inactive failure state, complete inputs and a finite score. Documented normal means no documented positive for this target. It cannot certify healthy machinery. Retain unavailable rows in the timeline and report exclusions. Do not pool models, reweight rows, fit parameters or use evaluation outcomes.

After approval, verify the exact frozen estimator and preprocessing hashes, schema, direction and reference counts. Record the reference digest, exclusions, sample size and distinct values. An empty finite reference produces unavailable status and blocks decisions. In-sample tree scores may be optimistic and transfer poorly.

## Proposed rule

Use q = 0.99 as the primary research candidate, in keeping with the project's anomaly percentile approach. For sorted scores indexed from zero, interpolate linearly at (N−1)q between adjacent values. Freeze Q_q before any evaluation. Raw exceedance requires score > Q_q. Equality is inactive. Missing or nonfinite inputs produce unavailable status. Never jitter, randomly split ties or adjust q to match an observed workload.

Report the share strictly above and the mass exactly equal to the candidate. The attainable point rates come from whole score groups only. The nominal 1% is a training reference. Neither persistence, temporal clustering nor changes in operating regime preserve that percentage as an episode rate.

## Persistence

Track one state per monitored stream and frozen model identity. Process strictly increasing observations. Begin a run on its first exceedance. Reset on segment change, a gap over 20 seconds, unavailable score, or non-exceedance. A current exceedance after a discontinuity starts a new run. Activate at the first observed exceedance at least 30 seconds after run start. Never backdate. One uninterrupted active run forms one episode ending at its last active observation. Do not bridge excluded or unavailable rows.

[Machine-readable policy](threshold_policy.json) · [Proposed Step 13 specification](operational_specification.md)
