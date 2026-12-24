# Cutover and rollback runbook

All timing and acceptance thresholds in this reference plan must be approved by the application owner. The lab demonstrates the sequence, not measured downtime.

## Before the window

- Rehearse end-to-end with representative volume and peak log generation. Agree on RPO/RTO, freeze window, owners, communication channel and go/no-go gates.
- Confirm verified recoverable backups/restore tests for SQL Server and Aurora, database roles, schema/index readiness, network, monitoring, endpoint DNS, application feature flags and pool refresh behavior.
- Prepare backout routing, old SQL Server credentials (securely retained), application deployment artifacts and a decision deadline.
- Establish a strategy for target writes: if rolling back after writes on PostgreSQL is required, explicitly design, test and approve reverse replication or a durable write capture/replay and reconciliation method. Forward DMS does not automatically synchronize changes back to SQL Server.

## Execution checklist

| Step | Gate |
| --- | --- |
| Freeze DDL and pause jobs/integrations | No unplanned source changes |
| Put applications into maintenance/read-only mode, disable all source writers | Drain in-flight transactions; verify with DBA and app owners |
| Commit a final marker from an authorized source process, then prohibit further writes | Capture source LSN/commit boundary and task checkpoint |
| Wait for CDC | Marker visible, lag within agreed threshold, all tasks healthy, no failed/pending validation where required; reconcile independently |
| Stop DMS and record checkpoint | Confirm all target changes through final boundary; source remains fenced |
| Apply remaining constraints/indexes, ANALYZE and synchronize sequences | Validate constraints, safe next values and role access; rehearse expensive builds ahead of time |
| Route test traffic to Aurora writer | Run smoke and read-only transactions while writes still fenced |
| Obtain owner go/no-go approval | Confirm business totals, error budgets, monitoring, backups, rollback readiness |
| Open target writes, gradually ramp traffic | Refresh connection pools, monitor read/write routes, latency, errors, locks and database health |

For the sample sequence, SQL Server uses IDENTITY(1,1); after fencing, inspect IDENT_CURRENT, IDENT_INCR and MAX(order_id). Account for reseeds, caching, reserved values and application-assigned IDs; pass a verified safe next bound to the PostgreSQL identity sequence script. Do not assume MAX(id) alone is adequate.

## Rollback decision tree

- **Before Aurora writes are allowed:** keep target fenced, stop forward replication if necessary, route back to the unchanged SQL Server primary, verify app pools, resume SQL Server writers and jobs with approval. Confirm no target-only writes occurred.
- **After Aurora writes are allowed:** do not simply switch back. Freeze both sides, preserve logs/checkpoints, quantify target-only changes, and execute the tested failback/replay strategy with conflict resolution and reconciliation. If there is no tested recovery path, prefer forward remediation or a business-approved recovery plan. Never promise zero loss.
- Retain source read-only, target snapshots, change records and audit evidence until sign-off and retention requirements are met. Decommission only under approved change controls.
