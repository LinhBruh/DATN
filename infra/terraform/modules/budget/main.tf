# TODO (Lab 2): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - Budget COST theo tháng, giới hạn limit_usd

# - Thông báo ở 50%, 80% (ACTUAL) và 100% (FORECASTED): dùng dynamic block


locals {
  notifications = [
    { threshold = 50, type = "ACTUAL" },
    { threshold = 80, type = "ACTUAL" },
    { threshold = 100, type = "FORECASTED" },
  ]
}

resource "aws_budgets_budget" "budget" {
  name         = var.name_prefix
  budget_type  = "COST"
  limit_amount = var.limit_usd
  limit_unit   = "USD"
  time_unit    = "MONTHLY"

  dynamic "notification" {
    for_each = var.email == "" ? [] : local.notifications
    content {
      comparison_operator        = "GREATER_THAN"
      threshold                  = notification.value.threshold
      threshold_type             = "PERCENTAGE"
      notification_type          = notification.value.type
      subscriber_email_addresses = [var.email]
    }
  }
}

