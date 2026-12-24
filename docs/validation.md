# Independent validation

DMS data validation is enabled for the sample task. Review task and table statistics, supported validation coverage, errors and pending changes. Compare business counts/totals, primary-key coverage, precision, Unicode, null/empty text, timestamps, and referential integrity separately.

## Lab expected results (not measured)

After the initial load: 1,000 customers, 10,000 orders, no marker rows. The rehearsal transaction updates order 1 to PAID, deletes order 2, inserts order 10001 under normal identity progression, and adds marker 1. The order count stays 10,000 and total amount increases by 42.23. Customer notes contain 100 NULLs and 100 empty strings. Check actual results rather than relying on these assumptions if identity gaps occur.

## Export and compare

Freeze source application writes, drain transactions, ensure target writers are blocked, obtain final commit boundary/marker and wait for DMS to apply all changes. Run these exports from approved private clients using synthetic lab data only.

```bash
# Install an approved pyodbc package and SQL Server ODBC driver in your sandbox.
# Configure a secure DSN pointing to MigrationLab (TLS and certificate validation).
mkdir -p exports/postgres
python scripts/export_sqlserver.py --dsn MigrationLab --output exports/sqlserver
# In psql connected to the target lab database: \i postgres/05_export.sql
python scripts/reconcile.py --source exports/sqlserver --target exports/postgres
```

The validator compares sorted numeric primary keys and canonical row values, preserving NULL vs empty strings using an explicit null flag for notes. It returns nonzero for changed/missing/extra records or malformed input. It prints counts, not row values. Keep exports private (ignored by Git). Never use a source DSN holding production data for this demo.

For 10 TB use staged range/partition reconciliation across agreed consistent checkpoints, canonical hashes with independent samples and business aggregates. Do not export or hash the entire estate during cutover. Recheck changed ranges and all critical controls after final CDC. Resolve every discrepancy, including data that DMS validation cannot cover, before application approval.

PostgreSQL query verification: run `postgres/04_smoke.sql` in the sandbox. Record execution plans, buffer usage, p95 latency and workload concurrency. Analyze after loading. Review index selection, statistics, locks, connection pooling, autovacuum and SQL translation. EXPLAIN ANALYZE executes the statement, so use it carefully.
