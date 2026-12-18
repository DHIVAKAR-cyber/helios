variable "aws_region" {
  description = "AWS region for HELIOS infrastructure"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Project identifier"
  type        = string
  default     = "helios"
}

variable "environment" {
  description = "Infrastructure environment"
  type        = string
  default     = "dev"
}

variable "vpc_cidr" {
  description = "IPv4 CIDR block for the HELIOS VPC"
  type        = string
  default     = "10.0.0.0/16"
}
