# Frozen inference v1 · research package

[Engineering report](../../../../CODEX_NOTEBOOK_06_STEP_16_REPORT.md) · [Model registry](model_registry.json) · [Manifest](package_manifest.json) · [Final audit](final_audit.json) · [Synthetic examples](output_examples.json)

The repository-relative package depends on the existing ignored model directory. Keep the original paths and pinned runtime. Never substitute a downloaded or unregistered pickle. Archive the trusted original binaries alongside the repository when transferring the research environment.

[Input](input_schema.json) · [Causal features](feature_contract.json) · [Outputs](output_schema.json) · [Policy](alert_policy.json) · [Load verification](serialization_verification.csv) · [Numerical parity](synthetic_score_parity.csv) · [State parity](streaming_parity.csv) · [Window checks](window_replay.csv) · [Cost](computational_metrics.csv)

[Architecture](plots/architecture.png) · [History](plots/feature_flow.png) · [Warm-up](plots/warmup.png) · [Numerical errors](plots/parity.png) · [Persistence](plots/persistence.png) · [Bytes](plots/sizes.png) · [Local latency](plots/latency.png) · [Evidence gaps](plots/readiness.png)

A synthetic LR-U-F1-1h-B run at 00:00:00 abstains during warm-up. At 00:01:10 the score is 0.9906052803423755 against −5.413090701039733. It has exceeded for ten seconds. The raw flag is true and the persistent flag remains false.

**REPRODUCIBLE_OFFLINE_RESEARCH_CANDIDATE** · No independently validated or production-approved model.
