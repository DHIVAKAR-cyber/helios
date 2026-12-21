output "subnet_ids" {
  description = "Subnet identifiers indexed by subnet name"

  value = {
    for key, subnet in aws_subnet.helios :
    key => subnet.id
  }
}
