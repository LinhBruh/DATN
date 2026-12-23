# TODO (Lab 2): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - SNS topic <name_prefix>-aq-alerts
# - Subscription email, chỉ tạo khi alert_email khác rỗng (count)
resource "aws_sns_topic" "alerts" {
  name = "${var.name_prefix}-aq-alerts"
}

resource "aws_sns_topic_subscription" "email" {
  count     = var.alert_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

