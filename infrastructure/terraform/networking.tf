resource "aws_subnet" "helios" {
  for_each = local.subnets

  vpc_id            = aws_vpc.helios.id
  cidr_block        = each.value.cidr
  availability_zone = each.value.az

  map_public_ip_on_launch = false

  tags = merge(
    local.common_tags,
    {
      Name = "${local.name_prefix}-${replace(each.key, "_", "-")}"
    }
  )
}
resource "aws_internet_gateway" "helios" {
  vpc_id = aws_vpc.helios.id

  tags = merge(local.common_tags, {
    Name = "${local.name_prefix}-igw"
  })
}
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.helios.id

  tags = merge(local.common_tags, {
    Name = "${local.name_prefix}-public-rt"
  })
}
resource "aws_route" "public_internet" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.helios.id
}

resource "aws_route_table_association" "public" {
  for_each = {
    for key, subnet in local.subnets :
    key => subnet
    if startswith(key, "public_")
  }

  subnet_id      = aws_subnet.helios[each.key].id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table" "private" {
  vpc_id = aws_vpc.helios.id

  tags = merge(local.common_tags, {
    Name = "${local.name_prefix}-private-rt"
  })
}

resource "aws_route_table_association" "private" {
  for_each = {
    for key, subnet in local.subnets :
    key => subnet
    if startswith(key, "private_")
  }

  subnet_id      = aws_subnet.helios[each.key].id
  route_table_id = aws_route_table.private.id
}
resource "aws_eip" "nat" {
  domain = "vpc"

  tags = merge(local.common_tags, {
    Name = "${local.name_prefix}-nat-eip"
  })
}
resource "aws_nat_gateway" "helios" {
  allocation_id     = aws_eip.nat.id
  subnet_id         = aws_subnet.helios["public_a"].id
  connectivity_type = "public"
  availability_mode = "zonal"

  tags = merge(local.common_tags, {
    Name = "${local.name_prefix}-nat"
  })

  depends_on = [aws_internet_gateway.helios]
}
resource "aws_route" "private_internet" {
  route_table_id         = aws_route_table.private.id
  destination_cidr_block = "0.0.0.0/0"
  nat_gateway_id         = aws_nat_gateway.helios.id
}
