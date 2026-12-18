output "vpc_id" {
  description = "HELIOS VPC identifier"
  value       = aws_vpc.helios.id
}

output "vpc_cidr" {
  description = "HELIOS VPC IPv4 address range"
  value       = aws_vpc.helios.cidr_block
}

output "subnet_ids" {
  description = "HELIOS subnet identifiers"

  value = {
    for key, subnet in aws_subnet.helios :
    key => subnet.id
  }
}

