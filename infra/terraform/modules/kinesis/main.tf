resource "aws_kinesis_stream" "this" {
  name             = "${var.name_prefix}-events"
  shard_count      = var.shard_count
  retention_period = 24

  stream_mode_details {
    stream_mode = "PROVISIONED" # rẻ hơn ON_DEMAND với lưu lượng nhỏ
  }
}
