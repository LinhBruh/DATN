# Nơi ghép các module. Viết dần theo từng lab, plan/apply sau mỗi lab.
locals {
  name_prefix = "${var.project}-${var.env}"
  repo_root   = abspath("${path.root}/../../../..")
}


# TODO (Lab 2): module lake, latest (dynamodb), alerts, budget
module "budget" {
  source      = "../../modules/budget"
  name_prefix = local.name_prefix
  limit_usd   = var.budget_limit_usd
  email       = var.alert_email
}

module "lake" {
  source      = "../../modules/s3_lake"
  name_prefix = local.name_prefix

}

module "latest" {
  source      = "../../modules/dynamodb"
  name_prefix = local.name_prefix
}

module "alerts" {
  source      = "../../modules/alerts"
  name_prefix = local.name_prefix
  alert_email = var.alert_email
}
# TODO (Lab 3): module stream (kinesis), poller (lambda_fn + IAM policy), schedules
# TODO (Lab 4): module stream_processor (lambda_fn), iot (có điều kiện theo enable_iot)
# TODO (Lab 5): module firehose, analytics
