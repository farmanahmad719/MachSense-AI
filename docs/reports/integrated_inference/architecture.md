# Inference architecture · v1

![Data flow](../../../reports/integrated_inference/v1/architecture.png)

The sole entry point is [Pipeline](../../../src/integrated_inference.py). Supply a unique, nonempty model list and choose whether to request attributions. The integration registry references existing files. Startup verifies all registered artifacts and runtime constraints before constructing the requested models. Missing files, incompatible runtimes, invalid feature digests and modified parameters stop initialization. Verified trusted artifacts remain local. Only the three approved anomaly inference IDs use the narrow Notebook 05 engine. Notebook 08 supplies State, IF-A/B and PCA-A/B through their existing scorers. Supervised scoring uses the verified Frozen wrapper and its original scaler where applicable.

## State ownership and timing

A single writer owns each pipeline. Each call stages a copy of all stream state and commits after strict JSON validation. Batches advance history in arrival order, score eligible rows together and then advance independent alert histories in event order. Duplicate times across different assets are valid. Invalid batches leave accepted history unchanged. Replay uses arrival time when supplied for sleeping and observation time for features and persistence. Speed zero runs without waiting. Positive speed divides interarrival seconds by the supplied factor.

An asset keeps a five-minute sample buffer, EMA statistics and independent model runs. Raw-only pipelines retain no feature samples. Temporal buffers reject over 10,000 samples per asset. The number of asset IDs is unrestricted and requires admission control before service use. A gap over 20 seconds or a different segment starts fresh history. Interleaving other assets leaves existing histories intact.

Notebook 04 lag and derived anomaly features use float32 storage. Change uses the stored lag. The trailing mean uses (t−60s,t] with five valid samples. Sample standard deviation uses (t−300s,t] with 24. Both require full elapsed windows. The robust median uses [t−300s,t) with 24 valid samples and is rounded to float32 before subtraction. EMA uses span 30, adjust=False, 30 valid observations and decaying old weight across nulls. Rolling moments are recomputed on retained values. Last-bit differences from incremental pandas accumulators remain possible. Notebook 06 temporal inputs use seven float64 readings for TP2 and Motor_current, with the oldest value, inclusive mean and difference in registry order. Neither training nor retrospective evaluation enters this path.

## Trust and recovery

The failure package pin and Notebook 08 verification ledger anchor the model bytes. The statistical and tree adapters preserve Notebook 08 semantics. Isolation Forest uses the first 32 model_ready training background rows, the pinned background registry and its CSV digest, with median analog and modal binary replacements. The join checks observation identity, model version, feature hash, artifact hash and score within the original tolerance. Any attribution exception is recorded separately.

Checkpoints use JSON, an integration identity, monotonically increasing observation count and payload SHA-256. A temporary file in the destination directory is flushed and atomically replaced. Keep the latest returned digest in a separate trusted store and pass it to restore. A fresh process relies on that store for freshness. A file and digest supplied together by an untrusted party cannot establish authenticity. Local single-writer recovery does not cover distributed ordering, crash consistency of upstream offsets or power loss during directory updates.

## Future service boundary

Before FastAPI work, agree on asset authentication, schema negotiation, clock conventions, quotas and ownership of stream partitions. Define idempotence and late-event policy, durable offsets, trusted checkpoint generations, audit retention, model rollout and rollback, and independent explanation deadlines. Measure representative workloads under backpressure and failure injection. Field evaluation must establish data quality, coverage, alarm burden, lead time and human response on independent assets and events. No service, equipment control or automatic maintenance action is included.
