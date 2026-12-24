-- Read-only. Run with all source writers stopped.
USE [MigrationLab];
GO
SELECT IDENT_CURRENT('miglab.orders') AS current_identity,
       IDENT_INCR('miglab.orders') AS increment_value,
       MAX(order_id) AS max_order_id
FROM miglab.orders;
-- DBA verifies the safe next source identity including reserved values, gaps,
-- prior reseeds and application-assigned IDs before target synchronization.
