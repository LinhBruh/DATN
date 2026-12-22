# TODO (Lab 2): tự viết module này. Đầu vào: variables.tf, đầu ra cần có: outputs.tf.
# Tên resource phải khớp với outputs.tf.
#
# - Budget COST theo tháng, giới hạn limit_usd
# - Thông báo ở 50%, 80% (ACTUAL) và 100% (FORECASTED): dùng dynamic block

resource "aws_budgets_budget" "budget" {
  name         = var.name_prefix
  budget_type  = "COST"
  limit_amount = var.limit_usd
  limit_unit   = "USD"
  time_unit    = "MONTHLY"
}