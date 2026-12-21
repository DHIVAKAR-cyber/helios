variable "vpc_id" {
  description = "VPC identifier for networking resources"
  type        = string
}

variable "name_prefix" {
  description = "Resource naming prefix"
  type        = string
}

variable "common_tags" {
  description = "Tags applied to network resources"
  type        = map(string)
}

variable "subnets" {
  description = "Subnet CIDR and availability zone configuration"

  type = map(object({
    cidr = string
    az   = string
  }))

  validation {
    condition     = contains(keys(var.subnets), "public_a")
    error_message = "The public_a subnet is required for the NAT gateway."
  }
}
