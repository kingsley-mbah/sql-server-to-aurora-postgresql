USE [MigrationLab];
GO
SET XACT_ABORT ON;
BEGIN TRANSACTION;
;WITH n AS (
    SELECT 1 AS id UNION ALL SELECT id + 1 FROM n WHERE id < 1000
)
INSERT miglab.customers(customer_id,customer_name,notes,created_at)
SELECT id, CONCAT(N'Customer ',id),
       CASE WHEN id % 10 = 0 THEN NULL WHEN id % 10 = 1 THEN N'' ELSE N'Synthetic' END,
       DATEADD(day,id % 30,CONVERT(datetime2(0),'2025-01-01'))
FROM n OPTION (MAXRECURSION 0);

-- Explicit test identities establish deterministic record keys.
SET IDENTITY_INSERT miglab.orders ON;
;WITH n AS (
    SELECT 1 AS id UNION ALL SELECT id + 1 FROM n WHERE id < 10000
)
INSERT miglab.orders(order_id,customer_id,amount,status,created_at)
SELECT id, (id-1)%1000+1, CAST((id%10000)/100.0 AS decimal(12,2)), 'OPEN',
       DATEADD(day,id%28,CONVERT(datetime2(0),'2025-02-01'))
FROM n OPTION (MAXRECURSION 0);
SET IDENTITY_INSERT miglab.orders OFF;
COMMIT;
GO
