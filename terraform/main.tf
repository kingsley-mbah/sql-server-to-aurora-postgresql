terraform {
  required_version = ">= 1.6, < 2.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "aws_dms_replication_task" "migration" {
  replication_task_id       = var.task_id
  migration_type            = "full-load-and-cdc"
  replication_instance_arn  = var.replication_instance_arn
  source_endpoint_arn       = var.source_endpoint_arn
  target_endpoint_arn       = var.target_endpoint_arn
  table_mappings            = file("${path.module}/../dms/table-mappings.json")
  replication_task_settings = file("${path.module}/../dms/task-settings.json")
  start_replication_task    = false

  tags = {
    Project     = "sql-server-to-aurora-postgresql"
    Environment = "sandbox"
  }

  lifecycle {
    ignore_changes = [start_replication_task]
  }
}

output "replication_task_arn" {
  value = aws_dms_replication_task.migration.replication_task_arn
}
