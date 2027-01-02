# MachSense AI · local research API

## Phase 2 · SQL Server persistence

The dedicated development database already exists on this machine. Run the following commands from the repository root in PowerShell. See the [database guide](../docs/reports/database/README.md) for installation on a fresh machine, asset registration, migration safeguards and SQL history queries.

```powershell
$py = Join-Path $HOME 'anaconda3/python.exe'
$env:PYTHONPATH = '.venv/backend;.venv/db'
$env:MACHSENSE_SQL_INSTANCE = 'SQLEXPRESS'
$env:MACHSENSE_SQL_ENABLED = 'true'
$env:MACHSENSE_ENABLED = '["Global","LR-B-F1-1h-B"]'
& $py -B -m scripts.database_setup verify
if ($LASTEXITCODE -eq 0) { & $py -B -m api.main }
```

SQL mode requires registered synthetic assets. A restart preserves their histories. Use the same enabled configuration for a given asset. [Phase 2 verification](../docs/audits/database/README.md)

## Phase 1 · volatile mode

Use the verified Notebook 09 checkout with the original ignored model files, preprocessing artifacts and explanation references. The reference environment is Anaconda Python 3.13.5 on Windows. [Frozen environment](../reports/integrated_inference/v1/environment.json) and [backend requirements](requirements.txt) describe the two layers. The application never downloads models.

## Start from the repository root in PowerShell

The following installation adds only the three missing HTTP packages to the matching environment. Pydantic, settings, HTTPX and their dependencies are already installed there. For this workspace the local install is complete.

```powershell
$py = Join-Path $HOME 'anaconda3/python.exe'
& $py -B -m scripts.integration_verify
& $py -m pip install --target .venv/backend --no-deps fastapi==0.115.12 starlette==0.46.2 uvicorn==0.34.3
$env:PYTHONPATH = (Resolve-Path .venv/backend).Path
$env:MACHSENSE_SQL_ENABLED = 'false'
$env:MACHSENSE_ENABLED = '["Global","LR-B-F1-1h-B"]'
& $py -B -m api.main
```

The two IDs reproduce the synthetic smoke workload. No model selection is built in. Use the JSON array of registered IDs you intend to study. See [.env.example](../.env.example) for all settings. Environment variables override a local ignored .env file. Empty configuration leaves the process alive and unavailable for inference. Use one worker and no reload. Ctrl+C ends the session and clears all history.

Open [Swagger UI](http://127.0.0.1:8000/docs) or [OpenAPI](http://127.0.0.1:8000/openapi.json). Swagger assets load from an external CDN. The API itself runs on loopback. The [saved schema](../reports/backend/v1/openapi.json) is available offline.

## Exercise a fresh server

Run from the repository root in a second PowerShell terminal. The examples use synthetic asset A. Run once in order per fresh process.

```powershell
$base = 'http://127.0.0.1:8000'
Invoke-RestMethod "$base/health"
Invoke-RestMethod "$base/ready"
Invoke-RestMethod "$base/api/v1/models"
Invoke-RestMethod "$base/api/v1/models/Global"
$example = Get-Content -Raw reports/backend/v1/examples.json | ConvertFrom-Json -DateKind String
Invoke-RestMethod "$base/api/v1/inference" -Method Post -ContentType application/json -Body (ConvertTo-Json -InputObject $example.single)
Invoke-RestMethod "$base/api/v1/inference/batch?explain=true" -Method Post -ContentType application/json -Body (ConvertTo-Json -InputObject $example.batch)
```

Use PowerShell 7.5 or newer for DateKind String to preserve the original timestamp text. [Example requests and measured responses](../reports/backend/v1/examples.json) also work in Swagger. Duplicate or earlier timestamps return HTTP 409. Do not advance timestamps merely to retry a request.

## Verify

With the same Python and PYTHONPATH, run the following commands. The measurement command starts its own temporary loopback server and closes it afterward. These commands refresh only backend evidence.

```powershell
& $py -B -m scripts.backend_tests
& $py -B -m scripts.backend_measure
& $py -B -m scripts.backend_startup
& $py -B -m scripts.integration_verify
```

[Architecture and endpoints](../docs/reports/backend/README.md) · [Verification and limitations](../docs/audits/backend/README.md)

Use only synthetic telemetry. Outputs are advisory research results. There is no equipment control, calibrated probability, maintenance prescription or field validation.
