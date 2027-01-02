# Backend Phase 1 · Local FastAPI inference

[Installation and smoke requests](../../../api/README.md) · [OpenAPI](../../../reports/backend/v1/openapi.json) · [Example JSON](../../../reports/backend/v1/examples.json) · [Test and performance audit](../../audits/backend/README.md)

## Architecture

```mermaid
flowchart TD
    E[Environment and trusted model root] --> L[FastAPI lifespan]
    L --> P[Notebook 09 Pipeline]
    P --> F[Verified frozen model adapters]
    C[Loopback HTTP client] --> M[Request ID, size and JSON checks]
    M --> R[Versioned routes and Pydantic contracts]
    R --> H[Health, readiness and model metadata]
    L --> H
    R --> S[Inference service]
    S --> T[Single-writer state transaction]
    T --> P
    F --> A[Independent rankings, anomalies, alerts and attribution]
    A --> V[Validate result before publishing state]
    V --> J[JSON response]
    V --> T
```

The repository already contained empty api/main.py and api/schemas.py. Phase 1 fills that structure and leaves ML code under src. Environment validation restricts artifact_dir to the canonical models directory because the frozen loaders resolve pinned repository paths. A runtime cannot select an arbitrary file. The models registry also relies on the original report and configuration directories. Startup calls Pipeline once and holds the estimators in memory. Verified IF explanation backgrounds load on first use. There is no startup fallback to another model.

## HTTP interface

| Method and path | Contract |
|---|---|
| GET /health | Process liveness. May return 200 while inference is unavailable |
| GET /ready | 200 and enabled count after initialization, otherwise 503 with a safe reason |
| GET /api/v1/models | Explicitly enabled research models only |
| GET /api/v1/models/{model_id} | Model version, role, artifact hashes, schema, feature order, method, score space, history, primary and separate diagnostic threshold. Unknown or disabled IDs return 404 |
| POST /api/v1/inference | One Notebook 09 observation advances one asset and returns one result |
| POST /api/v1/inference/batch | A nonempty JSON array returns an array in arrival order with atomic history updates |
| GET /docs and /openapi.json | Swagger UI and generated schema |

Use application/json. The two POST routes accept the optional query parameter explain=true. Every enabled model runs. No client-provided model path, operating threshold, label or training parameter enters the feature matrix.

Follow the [sensor and output contract](../integrated_inference/contract.md). API metadata limits asset IDs to 128 characters, signed 64-bit segments and canonical naive timestamps within pandas nanosecond range. Omit arrival when unknown. Supply all twelve sensor fields. Explicit null measurements preserve detector-specific abstention and State fallback. Boolean, nonfinite, unexpected and malformed values are invalid.

The response preserves separate anomaly and ranking collections, timestamps, batch latency, identity, model and schema versions, thresholds, margins, alert progress, episode lifecycle and per-model availability. Raw exceedance requires strict greater-than. Activation requires 30 elapsed seconds. A gap exceeding 20 seconds, segment change, missing score or non-exceedance interrupts continuity. Explanations retain feature and sensor-family contributions, provenance, dominant sensors and fidelity metadata when available. Exception text is replaced with a safe failure code. A valid score survives attribution failure. Rankings are uncalibrated. Attributions describe model behavior only.

## State, limits and retries

One process-wide lock serializes all scoring, including independent assets, because Notebook 09 stages and replaces the complete state mapping. A shallow request copy shares frozen models and uses its own explanation flag. Pipeline.batch deep-copies history. The repository publishes the resulting history and generation only after output validation and strict serialization checks. A failed request before publication leaves previous stream history intact. The server cannot roll back after successful publication if the client disconnects.

Observation timestamps must increase within each asset. Concurrent submissions are ordered by lock acquisition. A previously accepted timestamp or late row returns 409, including a retry after a lost response. There is no replay cache or exactly-once guarantee. Do not change timestamps to force a retry. Stop and reconcile uncertain streams from a trusted source. A restart loses all process state. Multi-worker consistency and durable checkpoint recovery are outside Phase 1.

Defaults are 262,144 request bytes, 64 observations, 64 tracked assets and a ten-second lock wait. Notebook 09 also limits temporal history to 10,000 samples per asset. Assets are never silently evicted. A capacity error requires an operator decision. The timeout applies to lock acquisition only. Running inference is not cancelled.

## Errors and observability

Responses include X-Request-ID. Application errors contain code, request_id and a list of recognized invalid fields where available. The API uses 409 for ordering conflicts, 413 for body or batch limits, 415 for content type, 422 for input validation, 429 for capacity, 503 for readiness or lock timeout and 500 for unexpected errors. Requests reaching the application logger emit JSON records with elapsed milliseconds, route template, status, request ID, validated asset IDs, available score count and model versions when applicable. No whole payloads, credentials, internal paths or exception traces are included by the application logger. Avoid sensitive asset labels and restrict log access.
