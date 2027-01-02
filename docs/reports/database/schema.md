# MachSenseAI · revision ms01

[DDL and exact data types](../../../database/schema.sql) · [SSMS checks](../../../database/verify.sql)

```mermaid
erDiagram
  ASSETS ||--o{ TELEMETRY : owns
  CONTRACTS ||--o{ TELEMETRY : defines
  TELEMETRY ||--o{ PREDICTIONS : produces
  MODELS ||--o{ PREDICTIONS : scores
  PREDICTIONS ||--|| EXPLANATIONS : records
  ASSETS ||--o{ EPISODES : experiences
  MODELS ||--o{ EPISODES : tracks
  ASSETS ||--o| CHECKPOINTS : resumes
  TELEMETRY ||--o| CHECKPOINTS : latest
  ASSETS {
    nvarchar asset_id PK
    nvarchar asset_name
    nvarchar machine_type
    datetime2 registered_at
    nvarchar operational_status
    nvarchar metadata_json
    bit active
    bit synthetic
  }
  CONTRACTS {
    int version PK
    nvarchar units_json
  }
  TELEMETRY {
    bigint observation_id PK
    nvarchar asset_id FK
    bigint observed_ns
    bigint arrival_ns
    bigint segment_id
    int version FK
    float TP2
    float H1
    float DV_pressure
    float Reservoirs
    float Oil_temperature
    float Motor_current
    tinyint COMP
    tinyint DV_eletric
    tinyint Towers
    tinyint MPG
    tinyint LPS
    tinyint Pressure_switch
    varchar quality
    nvarchar missing_json
    datetime2 accepted_at
  }
  MODELS {
    varchar model_id PK
    varchar model_version
    varchar family
    varchar research_role
    nvarchar artifacts_json
    char schema_digest
    int horizon_hours
    nvarchar features_json
    varchar feature_set
    varchar score_type
    float threshold
    varchar threshold_role
    float diagnostic_threshold
    varchar method
  }
  PREDICTIONS {
    bigint prediction_id PK
    bigint observation_id FK
    varchar model_id FK
    varchar model_version FK
    varchar category
    float score
    float margin
    bit raw_decision
    bit available
    varchar reason
    datetime2 inferred_at
    float batch_ms
    nvarchar alert_json
    nvarchar fallback_json
  }
  EXPLANATIONS {
    bigint prediction_id PK,FK
    varchar method
    bit available
    nvarchar reason
    nvarchar dominant_sensor
    float fidelity_error
    nvarchar detail_json
  }
  EPISODES {
    bigint episode_id PK
    nvarchar asset_id FK
    varchar model_id FK
    varchar model_version FK
    bigint sequence_no
    bigint activation_ns
    bigint last_active_ns
    bigint closure_ns
    varchar status
    varchar closure_reason
    nvarchar quality_json
    datetime2 acknowledged_at
    nvarchar acknowledged_by
  }
  CHECKPOINTS {
    nvarchar asset_id PK,FK
    int version
    bigint generation
    bigint last_ns FK
    bigint segment_id
    char pipeline_digest
    char payload_digest
    nvarchar payload_json
  }
```

## Data dictionary and invariants

- **assets** uses a binary collation for case-sensitive identity. All registrations are synthetic by constraint. The server supplies registration time in UTC. Metadata carries no credentials.
- **contracts** stores one validated JSON unit mapping per input version. All telemetry in this phase references version 1.
- **telemetry** uses signed nanoseconds since the project clock epoch, with no timezone conversion. Nullable arrival uses the same convention. Database acceptance time is UTC. Six float(53) analog readings retain double precision. TP2, H1, DV_pressure and Reservoirs use bar, Oil_temperature uses °C and Motor_current uses A. The six digital columns accept zero, one or SQL NULL. Quality distinguishes complete and partial input and missing_json names absent measurements. Unique index uq_asset_time prevents duplicate observations and supports range retrieval.
- **models** contains one frozen version per registered ID. The model ID/version pair is a referenced candidate key. Digests, ordered feature list and score space preserve identity. Diagnostic budgets are isolated. Actual artifacts remain on disk. A second version under an existing ID would require a migration.
- **predictions** links to an observation and a frozen model/version. Asset and time come through telemetry. Score type, threshold and forecast horizon come from the immutable registry. Unique key uq_prediction prevents two outputs for the same observation and model. ix_prediction_model supports model lookup. The category distinguishes anomaly from ranking. Availability constraints enforce null score, margin and decision when abstaining. Inferred_at is database insertion UTC and batch_ms is the shared pipeline duration before persistence. Alert and fallback snapshots retain the original decision context.
- **episodes** has its own database ID. The pipeline episode number is sequence_no, unique per asset and model. The filtered unique index uq_open_episode permits one open episode per pair. ix_episode_time supports asset timeline queries. Live updates track the last active sample. Closure records the first terminating observation and reason. The latest quality flags are retained. Optional human acknowledgement columns are reserved. There is no classification of unmatched, unevaluable or verified false alarms and no automatic action.
- **explanations** uses a shared prediction key. Each committed prediction has one row even when attribution is unavailable. Searchable fields include the leading sensor and applicable additivity error. JSON stores all contributions, grouped features, references, digests, method assumptions and warnings where available. Contributions do not establish mechanical cause.
- **checkpoints** has at most one row per asset. The pair of asset ID and last_ns references an accepted observation. Generation counts committed observations. The pipeline digest binds contract, units, enabled model versions, ordered schemas and artifact hashes. The payload contains bounded history, EMA state, segment, last time, run progress and model-local active episode references. SHA-256 checks consistency. Checkpoints are replaced only on successful commits.
- **alembic_version** is migration infrastructure outside the eight domain tables. Foreign keys do not cascade deletions. SQL Server checks JSON syntax and API validation enforces the field contracts.
