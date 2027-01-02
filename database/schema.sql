-- Immutable Alembic revision ms01. Execute through scripts.database_setup.
IF DB_NAME() <> N'MachSenseAI' OR NOT EXISTS (
 SELECT 1 FROM sys.extended_properties WHERE class=0 AND name=N'MachSenseOwner'
 AND CONVERT(nvarchar(50),value)=N'Phase2-development')
 THROW 51001, 'Unexpected database', 1;

CREATE TABLE dbo.assets (
 asset_id nvarchar(256) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY,
 asset_name nvarchar(200) NOT NULL, machine_type nvarchar(200) NOT NULL,
 registered_at datetime2(7) NOT NULL DEFAULT SYSUTCDATETIME(),
 operational_status nvarchar(64) NOT NULL DEFAULT N'unknown',
 metadata_json nvarchar(max) NOT NULL CHECK(ISJSON(metadata_json)=1),
 active bit NOT NULL, synthetic bit NOT NULL CHECK (synthetic=1)
);
CREATE TABLE dbo.contracts (
 version int NOT NULL PRIMARY KEY,
 units_json nvarchar(max) NOT NULL CHECK(ISJSON(units_json)=1)
);
CREATE TABLE dbo.models (
 model_id varchar(80) NOT NULL PRIMARY KEY,
 model_version varchar(100) NOT NULL, family varchar(32) NOT NULL, research_role varchar(80) NOT NULL,
 artifacts_json nvarchar(max) NOT NULL CHECK(ISJSON(artifacts_json)=1),
 schema_digest char(64) NOT NULL, horizon_hours int NULL CHECK(horizon_hours IN (1,6,12,24)),
 features_json nvarchar(max) NOT NULL CHECK(ISJSON(features_json)=1),
 feature_set varchar(80) NOT NULL, score_type varchar(150) NOT NULL,
 threshold float(53) NOT NULL, threshold_role varchar(32) NOT NULL, diagnostic_threshold float(53) NULL,
 method varchar(120) NOT NULL, UNIQUE(model_id,model_version)
);
CREATE TABLE dbo.telemetry (
 observation_id bigint IDENTITY PRIMARY KEY,
 asset_id nvarchar(256) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.assets,
 observed_ns bigint NOT NULL, arrival_ns bigint NULL, segment_id bigint NOT NULL,
 version int NOT NULL REFERENCES dbo.contracts,
 TP2 float(53), H1 float(53), DV_pressure float(53), Reservoirs float(53), Oil_temperature float(53), Motor_current float(53),
 COMP tinyint CHECK(COMP IN(0,1)), DV_eletric tinyint CHECK(DV_eletric IN(0,1)), Towers tinyint CHECK(Towers IN(0,1)),
 MPG tinyint CHECK(MPG IN(0,1)), LPS tinyint CHECK(LPS IN(0,1)), Pressure_switch tinyint CHECK(Pressure_switch IN(0,1)),
 quality varchar(20) NOT NULL, missing_json nvarchar(max) NOT NULL CHECK(ISJSON(missing_json)=1),
 accepted_at datetime2(7) NOT NULL DEFAULT SYSUTCDATETIME(),
 CONSTRAINT uq_asset_time UNIQUE(asset_id,observed_ns)
);
CREATE TABLE dbo.predictions (
 prediction_id bigint IDENTITY PRIMARY KEY,
 observation_id bigint NOT NULL REFERENCES dbo.telemetry,
 model_id varchar(80) NOT NULL, model_version varchar(100) NOT NULL,
 FOREIGN KEY(model_id,model_version) REFERENCES dbo.models(model_id,model_version),
 category varchar(10) NOT NULL CHECK(category IN ('anomaly','ranking')),
 score float(53), margin float(53), raw_decision bit, available bit NOT NULL,
 reason varchar(120), inferred_at datetime2(7) NOT NULL DEFAULT SYSUTCDATETIME(),
 batch_ms float(53) NOT NULL CHECK(batch_ms>=0),
 alert_json nvarchar(max) NOT NULL CHECK(ISJSON(alert_json)=1),
 fallback_json nvarchar(max) NULL CHECK(ISJSON(fallback_json)=1),
 CHECK((available=0 AND score IS NULL AND margin IS NULL AND raw_decision IS NULL AND reason IS NOT NULL)
 OR (available=1 AND score IS NOT NULL AND margin IS NOT NULL AND raw_decision IS NOT NULL AND reason IS NULL)),
 CONSTRAINT uq_prediction UNIQUE(observation_id,model_id)
);
CREATE INDEX ix_prediction_model ON dbo.predictions(model_id,observation_id);
CREATE TABLE dbo.explanations (
 prediction_id bigint PRIMARY KEY REFERENCES dbo.predictions,
 method varchar(120) NOT NULL, available bit NOT NULL, reason nvarchar(160),
 dominant_sensor nvarchar(100), fidelity_error float(53),
 detail_json nvarchar(max) NOT NULL CHECK(ISJSON(detail_json)=1)
);
CREATE TABLE dbo.episodes (
 episode_id bigint IDENTITY PRIMARY KEY,
 asset_id nvarchar(256) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.assets,
 model_id varchar(80) NOT NULL, model_version varchar(100) NOT NULL,
 FOREIGN KEY(model_id,model_version) REFERENCES dbo.models(model_id,model_version),
 sequence_no bigint NOT NULL CHECK(sequence_no>0),
 activation_ns bigint NOT NULL, last_active_ns bigint NOT NULL, closure_ns bigint,
 status varchar(12) NOT NULL, closure_reason varchar(80),
 quality_json nvarchar(max) NOT NULL CHECK(ISJSON(quality_json)=1),
 acknowledged_at datetime2(7) NULL, acknowledged_by nvarchar(128) NULL,
 CHECK(last_active_ns>=activation_ns AND ((status='active' AND closure_ns IS NULL AND closure_reason IS NULL)
 OR (status='closed' AND closure_ns IS NOT NULL AND closure_ns>last_active_ns AND closure_reason IS NOT NULL))),
 UNIQUE(asset_id,model_id,sequence_no)
);
CREATE UNIQUE INDEX uq_open_episode ON dbo.episodes(asset_id,model_id) WHERE status='active';
CREATE INDEX ix_episode_time ON dbo.episodes(asset_id,activation_ns,episode_id);
CREATE TABLE dbo.checkpoints (
 asset_id nvarchar(256) COLLATE Latin1_General_100_BIN2 PRIMARY KEY REFERENCES dbo.assets,
 version int NOT NULL CHECK(version=1), generation bigint NOT NULL CHECK(generation>0),
 last_ns bigint NOT NULL, segment_id bigint NOT NULL,
 pipeline_digest char(64) NOT NULL, payload_digest char(64) NOT NULL,
 payload_json nvarchar(max) NOT NULL CHECK(ISJSON(payload_json)=1),
 FOREIGN KEY(asset_id,last_ns) REFERENCES dbo.telemetry(asset_id,observed_ns)
);
