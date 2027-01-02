# Phase 2 · SQL Server integration

[API README](../../../api/README.md) · [Data dictionary and relationships](schema.md) · [Implementation audit](../../audits/database/README.md) · [Evidence](../../../reports/database/v1/)

## Architecture

```mermaid
flowchart TD
  A[Loopback FastAPI] --> B[Validate telemetry and request bounds]
  A --> H[Asset registry and bounded histories]
  B --> S[Existing inference service]
  S --> R[SQLStreams transaction]
  R --> L[Lock sorted asset IDs and read checkpoints]
  L --> P[Notebook 09 Pipeline.batch]
  F[Verified local model files] --> P
  P --> V[Validate scores, alerts and explanations]
  V --> C[Write telemetry, predictions, explanation detail, episodes and checkpoints]
  C --> D[(MachSenseAI on SQL Server Express)]
  D --> L
  H --> D
  C --> E[Commit before success response]
  V --> X[Roll back on error]
  C --> X
```

The application keeps inference logic in the original Python pipeline. SQL mode adds a transaction around the existing single and batch service. The development database holds metadata and results. Model files stay local. The API binds to loopback and uses one worker.

## Local setup

Two running SQL Server instances were found. Both reported Windows-only authentication, version 17.0.1165.4 and no initial MachSenseAI database. Phase 2 used only **.\SQLEXPRESS** for writes. The application uses Windows integrated authentication and 64-bit Microsoft ODBC Driver 18. The local account must have access to the dedicated database. No credentials are stored. The SQL instance setting accepts only SQLEXPRESS and SQLEXPRESS01. Do not switch instances to bypass a failed check.

Use the original Notebook 09 environment, ignored model files and [Phase 1 prerequisites](../../../api/README.md). Anaconda Python 3.13.5 here already supplies SQLAlchemy 2.0.39, pyodbc 5.2.0 and greenlet. Alembic and Mako were added under the ignored project directory. The following installation command is for a fresh copy of that environment only.

```powershell
$py = Join-Path $HOME 'anaconda3/python.exe'
& $py -m pip install --target .venv/db --no-deps alembic==1.16.5 Mako==1.3.10
```

The development database and migration already exist on this machine. Verify them and run the actual application from the project root.

```powershell
$py = Join-Path $HOME 'anaconda3/python.exe'
$env:PYTHONPATH = '.venv/backend;.venv/db'
$env:MACHSENSE_SQL_ENABLED = 'true'
$env:MACHSENSE_SQL_INSTANCE = 'SQLEXPRESS'
$env:MACHSENSE_SQL_TIMEOUT = '10'
$env:MACHSENSE_ENABLED = '["Global","LR-B-F1-1h-B"]'
& $py -B -m scripts.database_setup verify
if ($LASTEXITCODE -eq 0) { & $py -B -m api.main }
```

These two model IDs reproduce the research replay. There is no ordinary default model selection. Changing the enabled set changes the checkpoint identity. Existing asset streams with incompatible state are refused. Default SQL mode is off for compatibility. Enable it explicitly for persistence. Database errors in SQL mode never switch the service to memory.

## Migration and recovery

- On a fresh authorized development instance only, run `& $py -B -m scripts.database_setup create` once. Creation checks for an existing database and refuses replacement. It creates MachSenseAI, records a database-level ownership marker and applies the schema. If provisioning stops before the marker is written, stop and inspect ownership manually. Do not overwrite or auto-adopt a database.
- For the marked development database, back up before schema changes. Use `& $py -B -m scripts.database_setup upgrade` and then `& $py -B -m scripts.database_setup verify`. The programmatic Alembic environment requires the guarded connection. Revision ms01 runs [schema.sql](../../../database/schema.sql) in a transaction. Preserve that file with the revision. Add a new revision for subsequent changes.
- Registry initialization inserts into an empty model table under a transaction lock, then compares every registered field and all units against the frozen contract. A partial or different registry fails validation. Registry seeding has its own transaction. A failed seed can leave the schema installed but unready. Inspect the cause before retrying.
- There is no destructive downgrade. A failed transaction rolls back. After a committed migration, stop writes, preserve backups and investigate a forward corrective revision. A compatible earlier application can be restarted only after checking the schema and checkpoint versions. Never replace an existing database.
- In SSMS connect using Windows Authentication, select MachSenseAI and inspect [read-only checks](../../../database/verify.sql). The DDL file is for inspection. Direct execution would bypass Alembic bookkeeping.

## Try the API

In a second PowerShell terminal register a new synthetic asset and post a deterministic batch. Give each new example a fresh ID. A successful registration remains in SQL.

```powershell
$base = 'http://127.0.0.1:8000/api/v1'
$id = 'synthetic-demo-' + [guid]::NewGuid().ToString('N')
$asset = @{asset_id=$id;asset_name=$id;machine_type='simulation';synthetic=$true}
Invoke-RestMethod "$base/assets" -Method Post -ContentType application/json -Body ($asset | ConvertTo-Json)
$rows = 0..3 | ForEach-Object {
    @{version=1;asset=$id;segment_id=0;timestamp=('2026-01-01T00:00:{0:00}' -f ($_*10))
      TP2=20;H1=8;DV_pressure=0;Reservoirs=9;Oil_temperature=60;Motor_current=2
      COMP=1;DV_eletric=0;Towers=1;MPG=1;LPS=0;Pressure_switch=1}
}
Invoke-RestMethod "$base/inference/batch?explain=true" -Method Post -ContentType application/json -Body (ConvertTo-Json -InputObject $rows)
Invoke-RestMethod "$base/assets/$id/telemetry?limit=4"
Invoke-RestMethod "$base/assets/$id/predictions?limit=8"
Invoke-RestMethod "$base/assets/$id/alerts"
```

| Method | Path under /api/v1 | Behavior |
|---|---|---|
| POST | /assets | Register a unique synthetic asset, 201. An existing ID returns 409 |
| GET | /assets | Sorted asset page |
| GET | /assets/{asset_id} | Registration, status, active flag and metadata |
| POST | /inference | Commit one observation and its model results |
| POST | /inference/batch | Commit the complete ordered array or reject it as a unit |
| GET | /assets/{asset_id}/telemetry | Newest observations first with contract units and quality |
| GET | /assets/{asset_id}/predictions | Joined scores, thresholds, horizons, schema, episode state and model provenance |
| GET | /assets/{asset_id}/alerts | Episodes ordered by activation, including closed episodes |
| GET | /alerts/{episode_id} | One database episode ID |
| GET | /predictions/{prediction_id}/explanation | Method, availability, reference and attribution detail |

Registration accepts an ASCII identifier of 1–128 letters, digits, dots, underscores or hyphens except standalone dot or double dot. Name and machine type are required. Send synthetic=true. Default operational status is unknown. Active controls admission and carries no diagnostic meaning. Metadata is a map of up to 32 string pairs.

List routes accept limit 1–200, default 50, and offset 0–1,000,000. The three asset histories accept paired start and end canonical naive ISO timestamps spanning at most 31 days. Start is inclusive and end exclusive. Alerts filter by activation. Omitted bounds return the newest page. Use integer-capable clients to preserve nanosecond values. Results may shift between offset pages when new data arrives.

The original model and process routes remain. Check /ready before requests. Unknown assets return 404, inactive assets and incompatible checkpoints return 409, admission limits return 429 and database or lock failures return 503. A retry with an already accepted timestamp returns 409 without a second write. After a lost response, query the stored timeline and predictions before resubmission. No cached retry response or exactly-once delivery guarantee is provided.

## Replay and benchmark

Run with the same environment after setup. Tests explicitly isolate Phase 1 memory-mode suites. The two following commands create new labeled synthetic assets and retain results. Each execution refreshes the corresponding Phase 2 evidence. They never purge earlier records.

```powershell
& $py -B -m scripts.database_tests
& $py -B -m scripts.database_measure
sqlcmd -S '.\SQLEXPRESS' -E -C -b -d MachSenseAI -i database/verify.sql
& $py -B -m scripts.integration_verify
```
