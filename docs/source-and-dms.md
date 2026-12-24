# Prepare SQL Server and AWS DMS

## SQL Server source

This lab assumes self-managed SQL Server 2019 Standard or Enterprise with an operational SQL Server Agent. Express is not a supported DMS source. Confirm the exact edition, version, topology (standalone or Always On), transaction log format, and source prerequisites against AWS documentation.

Run the read-only prechecks in the disposable database. Use SSMS or sqlcmd with an approved authentication method and certificate validation. For log capture:

1. Have the DBA configure FULL recovery for this design (AWS also documents bulk-logged support); perform an actual full database backup before starting log backups. Validate the backup chain and restore procedure.
2. Set up recurring transaction log backups with retention sufficient for capture/recovery. Keep logs and backup files accessible according to the DMS supported capture configuration. Track disk consumption and log backup health.
3. For self-managed SQL Server, DMS uses MS transactional replication for tables with primary keys, and MS-CDC for tables without primary keys. Configure a distribution database, replication prerequisites, publications/permissions and SQL Server Agent jobs through the documented procedure. The three lab tables have primary keys. Enabling CDC alone is not a substitute for the documented setup.
4. Select the documented least-privilege endpoint-user setup, with an authorized DBA performing setup steps separately. Do not provide broad sysadmin privileges by default. Review SQL Agent, distribution health and the source permissions for the chosen DMS release.
5. Assess objects that cannot be replicated as-is (e.g. nonstandard data types, computed values, sparse/temporal/FILESTREAM features and tables without stable keys) individually. Check limitations for source edition and task type; do not assume all DDL is replicated.

Important: avoid changing the recovery model, disabling jobs, shrinking/truncating logs, reseeding identities, or modifying replication on shared/production systems without authorization. Full backups, distribution setup, and agent jobs are not automated here because they are DBA/environment-specific.

## DMS setup

- Build a private connectivity path (VPN/Direct Connect for on-premises); restrict the source listener's actual TCP port and target 5432 to approved DMS network ranges/security groups.
- Create a private DMS replication instance/subnet group and select a release supporting Aurora PostgreSQL 17. Consider Multi-AZ and sizing based on representative source workload, LOB profile, change generation and replication memory/disk need.
- Use SQL Server and Aurora PostgreSQL writer endpoints with least-privilege database credentials stored securely. Configure endpoint TLS/certificate validation using the documented supported modes and test both endpoints.
- Apply the reviewed target schema first; keep target app writers stopped. Make sure the three mapped tables exist and are empty. Use a dedicated DMS user granted only the documented permissions for the task and any control/validation objects.
- In console create a full-load-and-CDC task and supply `dms/table-mappings.json` and `dms/task-settings.json`, or use `terraform/` for task creation with existing endpoints/instance. Do not start automatically. Run premigration assessment where supported, review warnings and verify source log retention.
- The sample explicitly selects the three lowercase names, keeps precreated target tables (DO_NOTHING), retains PKs, uses four full-load subtasks, turns off LOB processing (none in the lab), enables validation and logging, and stops on configured data/apply errors. It must be adapted for production LOBs, concurrency and schema mappings.
- Start manually. Check table statistics, no errors, successful full load, ongoing CDC, and capture of the insert/update/delete/marker after running the rehearsal transaction.

## Monitoring and troubleshooting

| Signal | Investigate |
| --- | --- |
| CDCLatencySource rising | SQL Agent/distribution, long transactions, log backup chain/access, log capture or network |
| CDCLatencyTarget rising | Target locks, transaction apply rate, writer CPU/IO, indexes, large transactions |
| Source log growth | log_reuse_wait_desc, log backups, oldest unreplicated transaction, replication health |
| FreeStorageSpace / FreeableMemory falling | DMS cached changes, large transactions, excessive concurrent load segments |
| Missing rows / duplicate keys | Task selection, casing, CDC checkpoint, identity mapping, target writers, replay/reload errors |
| Data mismatch | Precision, collation, timestamps, text/Unicode, null flag, unsupported types or LOB mode |

Do not restart or reload blindly. Review task logs, table-level status, native LSN/recovery checkpoint and retention. Resume from known checkpoint where supported, and reload only the approved table/range with reconciliation after recovery. Low lag does not establish no data loss.

References: [SQL Server CDC preparation](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Source.SQLServer.CDC.html), [source limitations and permissions](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Source.SQLServer.html), [PostgreSQL endpoint](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Target.PostgreSQL.html), [DMS settings](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Tasks.CustomizingTasks.TaskSettings.html).
