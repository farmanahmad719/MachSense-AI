# Phase 2 · SQL Server audit and benchmark

**RESEARCH_DATABASE_INTEGRATION_VERIFIED** for the local Windows development setup, registered synthetic assets and tested model pair.

[Architecture and setup](../../reports/database/README.md) · [Schema](../../reports/database/schema.md) · [Initial Git status](../../../reports/database/v1/preflight.txt) · [SSMS output](../../../reports/database/v1/verification.txt)

## Verification scope

The existing Phase 1 suite passed 14 tests before database changes. Notebook 09 verification passed with 45 sealed files and 45 historical comparisons. Earlier notebooks and archives stayed untouched. The root README remains pinned by the previous manifest. The [working API README](../../../api/README.md) provides Phase 2 startup commands. No dataset, retraining, recalibration, model selection, equipment control, commit or push was needed.

The initial sandbox could not enumerate ODBC drivers. Local inspection confirmed both 32-bit and 64-bit drivers 17 and 18. An initial pyodbc metadata probe could not decode a SQL variant. Explicit scalar casts and SQLCMD confirmed instance metadata. Both SQLEXPRESS and SQLEXPRESS01 were running version 17.0.1165.4 and accepted Windows integrated authentication. Only the requested SQLEXPRESS instance received the new MachSenseAI development database. No database was replaced. SQLAlchemy 2.0.39 emits an unrecognized server version warning on this build. Creation, Alembic upgrade, a second idempotent upgrade, reflection, reads and writes succeeded. This does not establish compatibility for untested dialect features.

Revision ms01 has eight domain tables, nine trusted foreign keys and five named operational indexes plus primary and unique keys. Registry initialization checked all 104 model references and the sensor unit contract. Global remains the anomaly reference. IF-C and PCA-C remain provisional challengers. No binaries are stored in SQL.

## Tests and recovery

[Counts](../../../reports/database/v1/tests.json) · [Test log](../../../reports/database/v1/tests.txt) · [Replay evidence](../../../reports/database/v1/replay.json)

| Suite | Passed | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|
| SQL integration | 6 | 0 | 0 | 0 |
| FastAPI | 14 | 0 | 0 | 0 |
| Integrated inference | 11 | 0 | 0 | 0 |
| Anomaly inference | 81 | 0 | 0 | 0 |
| Failure inference | 26 | 0 | 0 | 0 |
| Explainability | 31 | 0 | 0 | 0 |
| Total | 169 | 0 | 0 | 0 |

The two-asset replay used Global and LR-B-F1-1h-B and the deterministic Notebook 09 generator. Two ordering violations were separated from the valid sequence and submitted as conflicts after ingestion. The valid stream included drift, spikes, sustained abnormal values, a missing TP2, recovery, operating state transition, time gap and segment change. Three accepted batches covered 64, 24 and 40 observations.

- 128 observations produced 256 predictions and 256 linked explanation records. All 217 available persisted scores matched direct pipeline output with maximum absolute error 0. The other 39 scores remained SQL NULL. The replay compared every persisted alert snapshot and checked representative feature contributions for both assets.
- A newly initialized application resumed after observation 88 with an active Global episode. All subsequent 40 records were included in parity checks. Activation occurred at 430 event seconds, the last active observation at 460 and closure at 470 on non-exceedance.
- Concurrent submission of the same observation yielded one acceptance and three conflicts. An older timestamp, a duplicate and a partially valid batch did not create extra rows. The database rejected deliberate primary key, foreign key and duplicate observation violations inside test transactions.
- A test invalidated the live SQLAlchemy connection after writing the telemetry, outputs and checkpoint but before commit. The request failed with 503, the timeline remained empty and retry succeeded. A nanosecond-offset observation and arrival round-tripped exactly. The Windows service was never stopped.
- HTTP tests covered registration, parameterized handling of a quote-bearing asset lookup, pagination, bounds, lookups, readiness and explanation linkage. These are focused engineering checks and do not establish comprehensive security.

The retained database includes two successful SQL test runs, the initial smoke records and the benchmark. Final read-only SQL verification counted 11 synthetic assets, 492 observations, 984 predictions, 888 available scores, 96 abstentions, 984 explanation rows including 436 available attributions, two closed episodes and 11 checkpoints. There were zero missing explanation rows, inconsistent raw decisions, latest-time or generation discrepancies, and disabled or untrusted constraints. Future replay runs add assets and change these totals.

## Measured performance

[Raw timings, package versions and environment](../../../reports/database/v1/performance.json)

Windows 11, Intel64 family 6 model 191, Python 3.13.5, SQL Server Express 17.0.1165.4, SQLAlchemy 2.0.39, pyodbc 5.2.0, Alembic 1.16.5 and FastAPI 0.115.12. The in-process FastAPI TestClient used actual SQL Server, one sequential client, the same two models and explanations disabled. Each mode and size had seven warm-up observations and 24 timed calls. Throughput divides rows by summed request time.

| Mode | Rows/call | Median ms | P95 ms | Rows/s |
|---|---:|---:|---:|---:|
| Memory | 1 | 16.69 | 23.37 | 55.95 |
| SQL | 1 | 41.90 | 77.67 | 21.04 |
| Memory | 8 | 31.77 | 45.37 | 224.86 |
| SQL | 8 | 98.25 | 122.94 | 77.92 |

The observed median difference was 25.21 ms per single request and 66.48 ms per eight-row batch. It includes state restoration, database round trips, locking and commit. It is not an isolated measure of database CPU time.

| Measurement | Samples | Median ms | P95 ms |
|---|---:|---:|---:|
| Telemetry INSERT cursor execution including warm-up | 230 | 1.824 | 2.936 |
| Eight-row range read using uq_asset_time explicitly | 30 | 0.583 | 1.212 |
| Same time range via full API telemetry response | 30 | 4.730 | 6.650 |

The INSERT metric excludes final transaction commit. The indexed query selects only identifiers and times, uses an index hint and repeats a warm range. The API uses the optimizer's normal plan and returns all sensor fields. No network HTTP time is included. Small samples, accumulating assets and run order limit comparisons. No production throughput, crash durability or industrial reliability guarantee follows.

## Integrity, concurrency and security

SQL mode validates the database name, project marker, revision and registry. A transaction-scoped exclusive application lock per asset is acquired in sorted order, followed by an update lock on the registration. A registration lock protects the admission count. Values use bound parameters. Dynamic identifiers come from code-owned lists. Generation-checked checkpoint writes prevent a stale writer from silently replacing a newer checkpoint. Errors before commit roll back the batch. A lost response after commit remains ambiguous to the client. Retries yield conflicts, not cached success responses.

A request-local pipeline copy loads only the requested histories and shares frozen estimators. SQL supplies the authoritative previous state. A temporary JSON file feeds the existing Notebook 09 parser for each restoration and is removed at context exit. The parser checks digest, version, model and schema identity, history and alert timing. SQL checks latest observation, segment and open episodes. The checksum and payload share a database trust boundary. A malicious privileged database writer could alter both. Startup checks the full registry, while readiness checks target, revision and count. Avoid direct table edits.

Windows integrated authentication used NTLM locally. ODBC encryption is requested with TrustServerCertificate enabled for the local instance, so independent server certificate validation is absent. SQLAlchemy hides query parameters, pre-pings pooled connections, uses four pooled connections plus two overflow slots and defaults to ten seconds for login, statement and pool waits. Application lock acquisition has a separate five-second bound. Session commit or rollback and pool disposal occur on their respective lifecycle boundaries. Local credentials, certificate policy, least-privilege separation, off-host backups, restore drills, query-plan monitoring, retention, durable request identifiers and multi-process load testing remain operator work before wider use.

No human acknowledgement API or alert adjudication was implemented. A closed episode is not evidence of a mechanical false alarm. The stored outputs are advisory research observations only.
