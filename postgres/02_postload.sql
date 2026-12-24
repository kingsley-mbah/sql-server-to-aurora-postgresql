\set ON_ERROR_STOP on
-- Rehearse before cutover; run only with DMS stopped and app writers fenced.
BEGIN;
ALTER TABLE miglab.orders ADD CONSTRAINT orders_customer_fk
    FOREIGN KEY(customer_id) REFERENCES miglab.customers(customer_id) NOT VALID;
ALTER TABLE miglab.orders VALIDATE CONSTRAINT orders_customer_fk;
CREATE INDEX orders_customer_id_idx ON miglab.orders(customer_id);
COMMIT;
ANALYZE miglab.customers;
ANALYZE miglab.orders;
