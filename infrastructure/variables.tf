variable "environment" {
  description = "The environment for the application (e.g., dev, staging, prod)"
  type        = string
  default     = "dev"
}
variable "project_name" {
  description = "The project name for the application"
  type        = string
  default     = "oms"
}

