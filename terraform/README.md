# DMS task infrastructure as code

This Terraform example declares a DMS task using an existing private DMS instance and two *tested* endpoints, rather than handling database passwords or deploying costly network infrastructure. For the target cluster, see the separate Terraform Aurora repository. Existing endpoints should use approved TLS, IAM roles and Secrets Manager where supported. This module does not own them.

From this directory:
```bash
cp terraform.tfvars.example terraform.tfvars
# Replace placeholders with your authorized sandbox ARNs.
aws sts get-caller-identity
terraform fmt -check
terraform init
terraform validate
terraform plan -out=tfplan
terraform show tfplan
# Only after explicit plan review in sandbox:
terraform apply tfplan
```

Task is created stopped; start it manually only after checking target readiness, backups, and mappings. The lifecycle rule leaves start/stop control to operations after creation. Do not run Terraform changes on an active task without review: modifying the task may stop it. Do not reuse a task ID already in use. State and plans can contain identifiers; keep local files private, use approved encrypted remote state and locking for team use, and commit the generated provider lock file after successful init.

After completion, verify safe task stop and plan deletion in sandbox. The module removes only the managed DMS task; existing endpoints, replication instance, cluster and snapshots remain billable and need separate approved cleanup. Terraform provider initialization, validation and deployment were not executed during publication.

Reference: [AWS provider DMS replication task](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/dms_replication_task).
