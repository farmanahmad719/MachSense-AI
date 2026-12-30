# Step 12 · Operational threshold policy design

**PENDING_HUMAN_APPROVAL** · Stop for mentor review.

[Threshold proposal](reports/failure_prediction/steps_10_12/v1/threshold_policy.md) · [JSON](reports/failure_prediction/steps_10_12/v1/threshold_policy.json) · [Step 13 specification](reports/failure_prediction/steps_10_12/v1/operational_specification.md)

ROC area summarizes ordering of positive-negative pairs. Average precision emphasizes precision where recall increases. Neither describes how long a warning persists, whether maintenance can intervene in time, which documented events are missed, or the workload from unmatched episodes. Coverage gaps further limit interpretation. Concentrated late rankings in Step 10 make this distinction consequential.

## Proposed reference and synthetic behavior

For each frozen configuration the candidate is the linearly interpolated 99th percentile of finite eligible documented-normal training scores only. Strict exceedance excludes equality. The 1% point budget is a research reference with no industrial acceptance meaning.

Synthetic checks with 1,000 points and five equal high scores produced five exceedances (0.5%). Twenty equal highs yielded none because the quantile equaled the high value. Ten distinct ordered points yielded one exceedance (10%). Constant references yielded none. Empty or entirely nonfinite references were unavailable. No ties were split. No real threshold or real decision was calculated.

## Compatibility review

[AlertStream](src/anomaly_alerts.py) provides the 30-second elapsed rule, inclusive 20-second continuity limit, segment and unavailable resets and first-observed activation. Its constructor requires registered anomaly models and detector cutoffs. The supervised design mirrors its timing semantics in synthetic tests only. Nonfinite supervised inputs must be represented as unavailable before stream handling. No historical implementation was changed.

[Evaluation utilities](src/evaluate.py) support exclusive split maturity, inclusive ground-truth maturity, monitored intervals, coverage, chronological activation matching, lead and episode metrics. Their input must first mark missing-row breaks. Saved score arrays contain time, labels and scores but lack segment and unavailable-row history. They cannot establish continuity alone. Sustained pre-event active duration needs an explicit interval calculation beyond the existing lead-time output.

## Acceptance gate

Minimum actionable warning duration, maximum acceptable maintenance workload, costs of missed failures and unnecessary inspections, maintenance-log completeness and independent safety acceptance remain unknown. The 30-second persistence rule supplies no evidence of actionable maintenance time.

Separate explicit authorization is required for frozen-model training-score generation, threshold calculation and Step 13 operational evaluation. No held-out access, model fitting, new real predictions, calibration, threshold tuning, operational assessment or selection occurred.

[Step 12 synthetic checks](reports/failure_prediction/steps_10_12/v1/tests_12.txt) passed 8, failed 0, skipped 0. Across Steps 10–12 the focused suite passed 17, failed 0, skipped 0.
