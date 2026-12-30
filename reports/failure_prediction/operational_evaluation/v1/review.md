# Step 13 evidence index

[Report](../../../../CODEX_NOTEBOOK_06_STEP_13_REPORT.md) · [Approval](approval.json) · [Configuration](evaluation_configuration.json) · [Access audit](data_access_audit.json) · [Frozen thresholds](threshold_registry.json) · [Replay](score_replay_verification.json) · [Tests](automated_tests.txt)

Use id and support as the join key. The F1/F2 marker in an identifier denotes fold number. Fold 1 evaluates F2 and fold 2 evaluates F3. A/B denotes raw/temporal features, U/B unweighted/balanced. NA means undefined. All plots are exploratory.

[Training rates and ties](plots/training.png) · [Evaluation and detection](plots/decisions.png) · [Workload and lead](plots/workload.png) · [Coverage](plots/coverage.png) · [Active duration](plots/sustained.png) · [Episodes](plots/episodes.png) · [Ranking versus workload](plots/ranking.png)

| Event | 1 hour | 6 hours | 12 hours | 24 hours |
|---|---|---|---|---|
| F2 | [May](plots/F2_1h.png) | [May](plots/F2_6h.png) | [May](plots/F2_12h.png) | [May](plots/F2_24h.png) |
| F3 | [June](plots/F3_1h.png) | [June](plots/F3_6h.png) | [June](plots/F3_12h.png) | [June](plots/F3_24h.png) |

The threshold summary counts eligible finite training negatives. Point metrics distinguish full-side exclusions from eligible but unavailable vectors. Coverage refers to scored / eligible rows. Event coverage uses seconds. Episode means and peaks use active samples only. A blank lead is undefined. Timeline markers use recorded times, with grey lines or ticks for interruptions. Native plots use separate score axes.
