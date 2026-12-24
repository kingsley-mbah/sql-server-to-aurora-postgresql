-- Read-only diagnostics; DBA runs with appropriate catalog permissions.
USE [MigrationLab];
GO
SELECT name, recovery_model_desc, is_cdc_enabled, log_reuse_wait_desc
FROM sys.databases WHERE database_id=DB_ID();
SELECT SERVERPROPERTY('Edition') AS edition, SERVERPROPERTY('ProductVersion') AS version;
SELECT name, is_distributor, is_publisher FROM sys.servers WHERE server_id=0;
SELECT s.name AS schema_name, t.name AS table_name, t.is_tracked_by_cdc, t.is_replicated,
       CASE WHEN EXISTS(SELECT 1 FROM sys.indexes i
           WHERE i.object_id=t.object_id AND i.is_primary_key=1) THEN 1 ELSE 0 END AS has_pk
FROM sys.tables t JOIN sys.schemas s ON t.schema_id=s.schema_id
WHERE s.name=N'miglab';
SELECT TOP (20) type, backup_start_date, backup_finish_date, first_lsn, last_lsn
FROM msdb.dbo.backupset WHERE database_name=DB_NAME() ORDER BY backup_finish_date DESC;
SELECT total_log_size_in_bytes, used_log_space_in_bytes, used_log_space_in_percent
FROM sys.dm_db_log_space_usage;
-- No configuration changes are performed here. Use the AWS SQL Server CDC
-- guide for distribution/publication setup, agent jobs and grants.
-- FULL recovery and actual full backup/log backup lifecycle are required for this design.
