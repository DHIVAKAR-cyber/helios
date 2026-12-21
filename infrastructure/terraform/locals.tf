locals {
  name_prefix = "${var.project_name}-${var.environment}"

  common_tags = {
    Project     = upper(var.project_name)
    Environment = var.environment
    ManagedBy   = "Terraform"
  }

  subnets = {
    public_a = {
      cidr = cidrsubnet(var.vpc_cidr, 8, 1)
      az   = "ap-south-1a"
    }

    public_b = {
      cidr = cidrsubnet(var.vpc_cidr, 8, 2)
      az   = "ap-south-1b"
    }

    private_a = {
      cidr = cidrsubnet(var.vpc_cidr, 8, 11)
      az   = "ap-south-1a"
    }

    private_b = {
      cidr = cidrsubnet(var.vpc_cidr, 8, 12)
      az   = "ap-south-1b"
    }
  }
}

