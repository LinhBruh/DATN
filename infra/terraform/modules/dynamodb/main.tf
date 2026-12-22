# TODO (Lab 2): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - Bảng <name_prefix>-aq-latest, on-demand
# - Partition key location_id, sort key source (vì sao cần sort key?)
# - TTL trên expires_at
resource "aws_dynamodb_table" "latest" {
  name         = "${var.name_prefix}-aq-latest"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "location_id"
  range_key    = "source"

  attribute {
    name = "location_id"
    type = "S"
  }

  attribute {
    name = "source"
    type = "S"
  }
  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }
}