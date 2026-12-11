# Bảng "giá trị mới nhất" cho mỗi (location_id, source) – phục vụ câu hỏi "bây giờ"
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
