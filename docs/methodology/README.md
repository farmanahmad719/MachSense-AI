# How to read the evaluation

A row measures sensor conditions at one instant. An episode groups persistent activations. An event is a documented failure. These units answer different questions.

| Question | Evidence to inspect |
|---|---|
| Do higher scores concentrate near failures? | Compare average precision with prevalence on identical eligible rows. Check [ranking results](../../reports/failure_prediction/ranking_comparison/v1/review.md) within each fold. |
| Would an operator receive a useful warning? | Check activation time against the qualifying window, event coverage and lead time. The [episode policy correction](../reports/anomaly_detection/evaluation_policy.md) explains why exposure matters. |
| How often would an operator investigate? | Compare unmatched episodes per monitored day alongside missing coverage. Incomplete maintenance records limit attribution. |
| Can performance transfer to another event? | Read the [temporal fold specification](../../reports/failure_prediction/steps_04_06/v1/fold_specification.json) and [independence audit](../../reports/failure_prediction/independent_evaluation/v1/independence_audit.md). |

The anomaly shortlist used validation evidence. The final period was excluded from fitting and calibration, although earlier exploration covered it. For supervised forecasting, neighboring rows can share a future failure. A model identifier containing F1 or F2 names the fold, while the event field identifies the failure. Fold 1 evaluates event F2 and Fold 2 evaluates F3.
