\set ON_ERROR_STOP on
\copy (SELECT customer_id, customer_name, CASE WHEN notes IS NULL THEN 1 ELSE 0 END AS notes_is_null, COALESCE(notes,'') AS notes, to_char(created_at,'YYYY-MM-DD HH24:MI:SS') AS created_at FROM miglab.customers ORDER BY customer_id) TO 'exports/postgres/customers.csv' WITH (FORMAT csv, HEADER true)
\copy (SELECT order_id, customer_id, to_char(amount,'FM9999999990.00') AS amount, status, to_char(created_at,'YYYY-MM-DD HH24:MI:SS') AS created_at FROM miglab.orders ORDER BY order_id) TO 'exports/postgres/orders.csv' WITH (FORMAT csv, HEADER true)
\copy (SELECT marker_id, label FROM miglab.migration_marker ORDER BY marker_id) TO 'exports/postgres/migration_marker.csv' WITH (FORMAT csv, HEADER true)
