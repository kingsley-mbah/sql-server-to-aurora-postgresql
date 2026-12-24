# 10 TB migration design (reference scenario)

## Discovery and scope

Confirm that 10 TB means logical table payload, not SQL Server allocated data/log file size. Separate tables, LOB segments, indexes, free space and transaction log files; PostgreSQL storage and wire volume will differ. Inventory schemas, rows, partitions, PK/unique keys, LOB size distributions, XML, spatial data, FILESTREAM, computed columns, rowversion and temporal tables, user-defined types, invalid objects, linked servers, SQL Agent jobs and T-SQL dependencies. Record peak transaction log generation bytes/hour, transaction duration distribution, read/write TPS, latency, top SQL, network throughput, RPO/RTO and acceptable write outage. Identify application owners, dependencies, integration endpoints, retention and audit requirements.

## Architecture and capacity

| Layer | Initial design decision (not a measured configuration) |
| --- | --- |
| Source | SQL Server 2019 primary; full recovery and log backups; transactional replication/CDC preparation |
| Network | Private routed VPN or Direct Connect path; redundant links for critical workloads; measure real throughput and latency |
| DMS | Provisioned replication instance, Multi-AZ where justified, sized via representative pilot. Separate unrelated schema groups only where transaction dependencies permit |
| Target | Aurora PostgreSQL 17 provisioned writer + reader in separate AZs; select instance family and size based on workload benchmark |
| Storage | Model logical payload, indexes, staging/WAL/temporary work and backup retention; verify engine/region storage limits |
| Security | Private subnets, SG source scoping, TLS, KMS-managed encryption, Secrets Manager and least-privilege IAM/database roles |
| Monitoring | DMS CloudWatch metrics, logs and table statistics; SQL Server log/IO and Aurora CPU, connections, free memory, write latency and log metrics |

DMS replication compute/storage is not the full 10 TB data store. Size its disk for cached changes, spill, logs and outage recovery; Aurora storage holds the target tables. Measure rather than assuming a fixed instance class.

## Transfer window model

Illustrative **decimal** TB/MB, assuming the entire 10 TB is transferable payload, sustained end-to-end throughput, no other work:

| Sustained effective rate | Transfer-only time | With 25% planning overhead |
| --- | ---: | ---: |
| 50 MB/s | 55.6 h | 69.4 h |
| 100 MB/s | 27.8 h | 34.7 h |
| 200 MB/s | 13.9 h | 17.4 h |

1 Gbit/s is at most 125 MB/s before protocol overhead; 200 MB/s would require greater effective network capacity or a different measured path. Index rebuilds, validation, CDC catch-up and cutover are separate activities; the estimates are not a downtime promise.

Run `python scripts/estimate.py --tb 10 --mbps 100 --overhead 25`. For CDC, if the source generates 20 MB/s of change workload and the target applies 30 MB/s on a comparable basis, a 1 TB backlog drains in about 27.8 hours at a net 10 MB/s; if apply <= generation, it does not converge. Transaction log bytes and target applied bytes are not necessarily directly comparable; use an observed common unit/rate for this model.

## Migration waves

1. Pilot representative small, hot, large, partitioned and LOB-heavy tables. Test source pressure and target SQL semantics.
2. Freeze DDL; inventory immutable and frequently modified tables. Group related tables together so transaction dependencies aren't split across tasks. Use explicit non-overlapping mappings.
3. For large tables, test DMS parallel-load segmentation based on supported key ranges or source partitions where supported. Bound simultaneous segments and tasks based on source IO, replication memory and target write capacity.
4. Load reviewed target tables with primary keys and appropriate unique indexes for CDC; schedule expensive secondary indexes and foreign key validation outside the critical cutover path where rehearsed and safe.
5. Run full load plus CDC, monitor table state and latency, reconcile errors and tune incrementally. Avoid restarting from scratch merely to address a transient bottleneck.
6. Rehearse cutover and restore on a separate environment. Obtain approval for all gates. Pause scheduled jobs and external writers before final sync.
7. Switch traffic only once validated; monitor app SLOs, RDS metrics, locks and customer-visible errors. Keep the old SQL Server system fenced and retained per policy.

## Operational safeguards

- Transaction log and backup retention must cover the oldest needed LSN, longest open transaction, outages and recovery margin. Monitor log_reuse_wait_desc, distribution state, backup chain and disk growth. Never truncate or break the log backup chain to address space pressure without a verified recovery plan.
- Use explicit source LSN/checkpoints and DMS recovery checkpoints when restarting. Do not invent a restart timestamp.
- If target apply is slower than source generation, throttle the full-load concurrency, investigate long transactions, indexes, locks, source log capture health, network limits and target IO, then benchmark again.
- For LOB-heavy tables, profile sizes; choose supported full or limited LOB mode per task after verifying no truncation. The small lab has no LOB columns and disables LOB processing.
- Reconcile tables without stable keys separately. CDC updates/deletes and data validation depend on reliable row identity; fix keys or use a different approved method.
- No PHI or regulated customer information belongs in a public repository. Govern access, evidence, audit logs, retention, encryption keys and incident response under applicable controls.
