-- Read-only SSMS verification. Connect to .\SQLEXPRESS with Windows authentication.
USE [MachSenseAI];
GO
SET NOCOUNT ON;
IF DB_NAME() <> N'MachSenseAI' OR NOT EXISTS (
 SELECT 1 FROM sys.extended_properties WHERE class=0 AND name=N'MachSenseOwner'
 AND CONVERT(nvarchar(50),value)=N'Phase2-development')
 THROW 51001, 'Unexpected database', 1;

SELECT version_num FROM dbo.alembic_version;
SELECT family, research_role, COUNT(*) AS configurations
FROM dbo.models GROUP BY family, research_role ORDER BY family;
SELECT COUNT(*) assets, SUM(CONVERT(int, synthetic)) synthetic_assets FROM dbo.assets;
SELECT COUNT(*) observations FROM dbo.telemetry;
SELECT COUNT(*) predictions, COUNT(score) scored, COUNT(*)-COUNT(score) abstentions FROM dbo.predictions;
SELECT COUNT(*) explanations, SUM(CONVERT(int, available)) available FROM dbo.explanations;
SELECT status, COUNT(*) episodes FROM dbo.episodes GROUP BY status;
SELECT COUNT(*) checkpoints FROM dbo.checkpoints;
SELECT COUNT(*) AS missing_explanations FROM dbo.predictions p
LEFT JOIN dbo.explanations e ON p.prediction_id=e.prediction_id WHERE e.prediction_id IS NULL;
SELECT COUNT(*) AS inconsistent_predictions FROM dbo.predictions p JOIN dbo.models m
 ON p.model_id=m.model_id AND p.model_version=m.model_version
 WHERE (p.available=1 AND p.raw_decision<>CASE WHEN p.score>m.threshold THEN 1 ELSE 0 END)
 OR (p.available=0 AND p.score IS NOT NULL);
SELECT COUNT(*) AS checkpoint_discrepancies FROM
 (SELECT asset_id,MAX(observed_ns) AS latest,COUNT_BIG(*) AS accepted FROM dbo.telemetry GROUP BY asset_id) t
 LEFT JOIN dbo.checkpoints c ON c.asset_id=t.asset_id
 WHERE c.asset_id IS NULL OR c.last_ns<>t.latest OR c.generation<>t.accepted;
SELECT OBJECT_NAME(object_id) AS table_name,name,is_unique,is_disabled FROM sys.indexes
 WHERE name IN ('uq_asset_time','uq_prediction','ix_prediction_model','ix_episode_time','uq_open_episode');
SELECT COUNT(*) AS untrusted_constraints FROM (
 SELECT is_disabled,is_not_trusted FROM sys.foreign_keys
 UNION ALL SELECT is_disabled,is_not_trusted FROM sys.check_constraints
) checks WHERE is_disabled=1 OR is_not_trusted=1;
GO
