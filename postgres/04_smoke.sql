\set ON_ERROR_STOP on
SELECT count(*) AS customers FROM miglab.customers;
SELECT count(*) AS orders, sum(amount) AS order_total FROM miglab.orders;
SELECT * FROM miglab.migration_marker ORDER BY marker_id;
SELECT order_id, status FROM miglab.orders WHERE order_id IN (1,2,10001);
SELECT count(*) AS orphan_orders FROM miglab.orders o
LEFT JOIN miglab.customers c ON c.customer_id=o.customer_id WHERE c.customer_id IS NULL;
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, amount FROM miglab.orders WHERE customer_id = 42;

SELECT count(*) FILTER (WHERE notes IS NULL) AS null_notes,
       count(*) FILTER (WHERE notes='') AS empty_notes FROM miglab.customers;
