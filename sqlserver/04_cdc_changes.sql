-- Run ONCE after initial full load and during CDC.
USE [MigrationLab];
GO
SET XACT_ABORT ON;
BEGIN TRANSACTION;
UPDATE miglab.orders SET status='PAID' WHERE order_id=1;
DELETE FROM miglab.orders WHERE order_id=2;
INSERT miglab.orders(customer_id,amount,status,created_at)
VALUES (1,42.25,'OPEN',CONVERT(datetime2(0),'2025-03-01'));
INSERT miglab.migration_marker(marker_id,label) VALUES (1,N'CDC_REHEARSAL_COMMITTED');
COMMIT;
GO
