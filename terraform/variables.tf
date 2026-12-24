variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "task_id" {
  type    = string
  default = "sqlserver-aurora17-lab"
}

variable "replication_instance_arn" {
  type        = string
  description = "Existing approved DMS replication instance ARN."
}

variable "source_endpoint_arn" {
  type        = string
  description = "Existing tested SQL Server source endpoint ARN."
}

variable "target_endpoint_arn" {
  type        = string
  description = "Existing tested Aurora PostgreSQL target endpoint ARN."
}
