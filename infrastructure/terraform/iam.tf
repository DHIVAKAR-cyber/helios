resource "aws_iam_role" "helios" {
  name = "${local.name_prefix}-app-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Effect = "Allow"

      Principal = {
        Service = "ec2.amazonaws.com"
      }

      Action = "sts:AssumeRole"
    }]
  })

  tags = local.common_tags
}

resource "aws_iam_role_policy" "backups" {
  name = "${local.name_prefix}-backup-policy"
  role = aws_iam_role.helios.id

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Effect = "Allow"
      Action = ["s3:PutObject"]

      Resource = "${aws_s3_bucket.backups.arn}/backups/*"
    }]
  })
}

resource "aws_iam_instance_profile" "helios" {
  name = "${local.name_prefix}-app-profile"
  role = aws_iam_role.helios.name
}
