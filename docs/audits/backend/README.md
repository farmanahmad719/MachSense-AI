# Backend Phase 1 verification

**RESEARCH_BACKEND_VERIFIED** for local synthetic inference on one worker. [Startup guide](../../../api/README.md) · [Architecture](../../reports/backend/README.md) · [Evidence](../../../reports/backend/v1/)

## Preservation and preflight

The [initial Git state](../../../reports/backend/v1/preflight.txt) recorded branch feature/state-aware-anomaly-detection and four existing root report changes. They were left untouched. Empty api/main.py, api/schemas.py and .env.example placeholders were available. The original requirements.txt and pyproject.toml were empty. API dependencies are isolated in api/requirements.txt. The default interpreter did not provide the required frozen runtime. Three missing packages were installed under ignored .venv/backend alongside the existing Anaconda environment. Sandbox access to this install required running the API checks with elevated tool permissions.

Notebook 09 verification passed before and after implementation with 45 sealed file checks and 45 historical comparisons. It checks all 104 registered configurations and their verified dependencies. The root README is one of the sealed files. Startup instructions live in the API README to preserve the historical digest. No historical report, manifest, notebook, model or ML implementation changed. No dataset was used for API workloads. The regression harness blocks project dataset opens, runs existing historical tests including saved-report checksum checks and writes only new backend results.

## Automated checks

[Machine-readable totals](../../../reports/backend/v1/tests.json) · [Detailed results](../../../reports/backend/v1/tests.txt)

| Suite | Passed | Failed | Errors | Skipped |
|---|---:|---:|---:|---:|
| Backend | 14 | 0 | 0 | 0 |
| Integrated inference | 11 | 0 | 0 | 0 |
| Anomaly inference | 81 | 0 | 0 | 0 |
| Failure inference | 26 | 0 | 0 | 0 |
| Explainability | 31 | 0 | 0 | 0 |
| Total | 163 | 0 | 0 | 0 |

The API tests use synthetic inputs and compare ten explained results for Global, State and LR-B-F1-1h-B against a separate direct Notebook 09 call after removing timing fields. They cover nulls, nonfinite values, wrong fields, bit domains, warm-up, active and inactive assets, rollback, exact threshold equality, simultaneous retries, resource limits and redacted errors. Four identical simultaneous requests yielded one acceptance and three conflicts. A simulated digest failure kept health available and readiness unavailable. A simulated attribution exception preserved the score. Expected rejection logs are part of negative tests.

The [live HTTP smoke run](../../../reports/backend/v1/smoke.json) checked liveness, readiness, Swagger HTML and its bootstrap, OpenAPI, both model endpoints and both inference calls. All returned 200. The example sequence activated Global episode 1 at 30 seconds. Both enabled models supplied explanations by the final row. External Swagger scripts and interactive browser rendering were not tested.

## Loopback measurements

[Fresh process](../../../reports/backend/v1/startup.json) · [Raw timings and environment](../../../reports/backend/v1/performance.json)

A fresh Python launch through the first successful readiness response took 4.760 seconds in one trial. A separate in-process application and Uvicorn initialization took 4.926 seconds after imports. The first inference call took 47.95 ms with temporal history still warming. These trials have different start points and cache conditions.

The test machine ran Windows 11, Anaconda Python 3.13.5, Intel64 family 6 model 191, 24 logical processors and 16,886,128,640 bytes RAM. The workload used Global and LR-B-F1-1h-B as explicit examples. Each mode used three repetitions of 24 HTTP requests, new synthetic assets per repetition and seven warm-up readings per asset. Inputs advanced ten event seconds at a time. Four-client tests issued groups of concurrent calls for distinct assets against one worker.

| Attribution | Batch | Clients | Median ms | P95 ms | P99 ms | Rows/s |
|---|---:|---:|---:|---:|---:|---:|
| Off | 1 | 1 | 35.24 | 42.81 | 45.28 | 28.77 |
| Off | 8 | 1 | 43.78 | 64.32 | 67.83 | 169.56 |
| Off | 1 | 4 | 113.13 | 142.34 | 144.65 | 30.27 |
| On | 1 | 1 | 70.59 | 93.07 | 99.65 | 13.92 |
| On | 8 | 1 | 73.93 | 95.76 | 106.06 | 105.76 |
| On | 1 | 4 | 222.62 | 296.84 | 315.15 | 15.29 |

The median single-request cost increased by 35.35 ms with attribution. Times cover an HTTP call through receipt of the response. Throughput includes client-side checks and scheduling. Peak sampled process RSS was 210,571,264 bytes including the in-process client. Samples were taken after each repetition. Asset counts grew across modes. The global writer lock increases queue time under contention. These measurements provide no industrial latency or memory guarantee.

## Security and remaining work

- The supported launcher restricts the bind address to loopback. CORS is disabled unless explicitly configured for exact origins. It grants no credentials. There is no authentication or TLS. Local processes can access the service. Do not expose it to a network.
- The service checks declared and streamed body size, batch length, asset capacity and lock wait. It does not impose a hard deadline on model execution or a response-size limit. Bound upstream traffic before any broader use. The request middleware uses Starlette's cached body implementation. Retest after dependency changes.
- Registered artifacts and the local verification ledger are trusted inputs. No upload or arbitrary deserialization route exists. Logs include asset identifiers and request metadata. Restrict access and retention. No secrets are required. This was a code and behavior review without vulnerability scanning or third-party assurance.
- Provide authenticated access, dependency review, durable ordering and recovery, replay reconciliation, model version transitions, workload admission, monitoring and independent field validation before considering wider use. Multi-worker consistency, databases, frontend, containers, deployment and machine control remain outside this phase.
