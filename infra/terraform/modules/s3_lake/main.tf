# TODO (Lab 2): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - Bucket tên <name_prefix>-lake-<account_id>, force_destroy theo biến
# - Mã hoá AES256, chặn toàn bộ public access
# - Lifecycle: athena-results/ xoá sau 7 ngày, errors/ sau 30 ngày, bronze/ chuyển STANDARD_IA sau 30 ngày
# - Tham khảo bootstrap/main.tf (gần giống)


data "aws_caller_identity" "me" {}

resource "aws_s3_bucket" "lake" {
  bucket        = "${var.name_prefix}-lake-${data.aws_caller_identity.me.account_id}"
  force_destroy = var.force_destroy
}

resource "aws_s3_bucket_server_side_encryption_configuration" "lake" {
  bucket = aws_s3_bucket.lake.id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
}

resource "aws_s3_bucket_public_access_block" "lake" {
  bucket                  = aws_s3_bucket.lake.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
resource "aws_s3_bucket_lifecycle_configuration" "lake" {
  bucket = aws_s3_bucket.lake.id
  rule {
    id     = "expire-athena-results"
    status = "Enabled"
    filter { prefix = "athena-results/" }
    expiration { days = 7 }
  }
  rule {
    id     = "expire-errors"
    status = "Enabled"
    filter { prefix = "errors/" }
    expiration { days = 30 }
  }
  rule {
    id     = "bronze-to-ia"
    status = "Enabled"
    filter { prefix = "bronze/" }
    transition {
      days          = 30
      storage_class = "STANDARD_IA"
    }
  }
}


