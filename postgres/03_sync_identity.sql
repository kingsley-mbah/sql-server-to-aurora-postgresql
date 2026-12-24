-- psql -v source_next_safe=10002 -f postgres/03_sync_identity.sql
-- Example only. Replace the value using the verified source identity state.
-- Execute after DMS and all writers on both systems are stopped.
\set ON_ERROR_STOP on
SELECT setval(pg_get_serial_sequence('miglab.orders','order_id')::regclass,
    GREATEST(COALESCE((SELECT max(order_id)+1 FROM miglab.orders),1),
             :'source_next_safe'::bigint), false);
-- The next generated identity will equal the value above.
