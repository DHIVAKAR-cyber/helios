resource "aws_vpc" "helios" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = merge(
    local.common_tags,
    {
      Name = "${local.name_prefix}-vpc"
    }
  )
}
module "network" {
  source = "./modules/network"

  vpc_id      = aws_vpc.helios.id
  name_prefix = local.name_prefix
  common_tags = local.common_tags
  subnets     = local.subnets
}
