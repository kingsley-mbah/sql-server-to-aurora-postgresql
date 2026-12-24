# SQL Server to Aurora PostgreSQL — 10 TB migration reference architecture

A hands-on database modernization lab using self-managed SQL Server 2019 (Standard or Enterprise), AWS Schema Conversion Tool (SCT), AWS Database Migration Service (DMS), Aurora PostgreSQL 17, Terraform, and Python. The 10 TB scenario is a planning model; the runnable lab has synthetic records only. No client code, customer data, or measured 10 TB migration results are included.

## Architecture

```mermaid
flowchart LR
    SQL["On-prem SQL Server 2019"] -->|"TLS / private connectivity"| DMS["DMS replication instance"]
    SQL -. "Metadata assessment" .-> SCT["AWS SCT"]
    SCT -. "Reviewed schema" .-> PG["Aurora PostgreSQL 17 writer"]
    DMS -->|"Full load + log-based CDC"| PG
    PG --> RR["Optional reader / failover"]
    DMS --> CW["CloudWatch"]
    PG --> BK["Encrypted backups"]
    TF["Terraform"] -. "Task definition only" .-> DMS
    VAL["Python reconciliation"] -.-> SQL
    VAL -.-> PG
```

## Getting started

1. Read [10 TB design](docs/10tb-design.md) and [SQL Server prerequisites](docs/source-and-dms.md). Use a licensed or permitted evaluation/development sandbox with a DMS-supported SQL Server edition. SQL Server Express is not a supported DMS source; this is not an Express lab.
2. Create a disposable SQL Server database named `MigrationLab`, then run `sqlserver/01_schema.sql` and `sqlserver/02_seed.sql` in order using SSMS or sqlcmd. The source schema is `miglab`.
3. Have an authorized DBA review `sqlserver/03_cdc_precheck.sql` and prepare the source for DMS log-based CDC, including FULL recovery, backups, replication/distribution and required permissions.
4. Assess/convert the schema using AWS SCT. The [conversion notes](docs/sct-conversion.md) explain manual changes; the target sample is hand-written, not actual SCT output.
5. Provision the target in private subnets (see [Terraform Aurora example](https://github.com/kingsley-mbah/terraform-aws-database-deployment)) and apply `postgres/01_schema.sql` to an empty database. Do not also apply generated SCT objects with the same names.
6. Create and test DMS endpoints and a replication instance. Either configure a full-load-and-CDC task manually from `dms/` or use the [Terraform task template](terraform/README.md). Review settings before starting. It does not deploy an AWS instance or store database passwords.
7. After initial full load completes and CDC is running, execute `sqlserver/04_cdc_changes.sql` once. Wait until the marker arrives, verify capture/apply status, and perform the [validation procedure](docs/validation.md).
8. Rehearse [cutover and rollback](docs/cutover-rollback.md), add deferred constraints and indexes, and synchronize the identity sequence with both systems fenced. Record actual results in [test journal](docs/test-journal.md).

## Project layout

| Folder | Purpose |
| --- | --- |
| sqlserver/ | Source schema, synthetic data, replication prechecks and CDC transaction |
| postgres/ | Target schema, post-load constraints, identity synchronization and query validation |
| dms/ | Explicit table mappings and strict task settings |
| terraform/ | DMS task using pre-existing endpoints and replication instance |
| scripts/ | SQL Server CSV export, row reconciliation and throughput estimator |
| docs/ | Architecture, conversion, deployment, cutover, rollback, validation and journal |
| tests/ | Offline Python tests |

### Offline checks

```bash
python -m unittest discover -s tests -v
python scripts/estimate.py --tb 10 --mbps 100 --overhead 25
```

No AWS credentials are required for offline tests. GitHub Actions runs these checks only. Terraform is a separate manual deployment template, not part of an automatic apply pipeline. Live validation requires real authorized database access and a paid AWS sandbox.

## References

- [SQL Server source for AWS DMS](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Source.SQLServer.html)
- [SQL Server CDC prerequisites](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Source.SQLServer.CDC.html)
- [PostgreSQL target for AWS DMS](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Target.PostgreSQL.html)
- [AWS SCT](https://docs.aws.amazon.com/SchemaConversionTool/latest/userguide/CHAP_Welcome.html)
- [DMS version support](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Introduction.Targets.html)

DMS 3.5.4 or newer is required for PostgreSQL 17 targets according to the AWS version matrix. Verify the exact release, source/target support and region availability before deploying.

## Status

This is a reference implementation, with eight locally passing offline unit tests and illustrative sizing. SCT/DMS/Aurora execution, SQL deployment, Terraform provider validation/apply, actual failover and 10 TB results remain to be measured. Use only synthetic data and remove billable sandbox resources after the lab.
