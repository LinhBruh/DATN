locals {
  name_prefix = "${var.project}-${var.env}"
  repo_root   = abspath("${path.root}/../../../..")
}

# ---------------------------------------------------------------- Storage
module "lake" {
  source      = "../../modules/s3_lake"
  name_prefix = local.name_prefix
}

module "latest" {
  source      = "../../modules/dynamodb"
  name_prefix = local.name_prefix
}

module "analytics" {
  source         = "../../modules/analytics"
  db_prefix      = var.project
  bucket_name    = module.lake.bucket_name
  workgroup_name = local.name_prefix
}

# ---------------------------------------------------------------- Streaming
module "stream" {
  source      = "../../modules/kinesis"
  name_prefix = local.name_prefix
  shard_count = var.kinesis_shard_count
}

module "firehose" {
  source      = "../../modules/firehose"
  name_prefix = local.name_prefix
  stream_arn  = module.stream.stream_arn
  bucket_arn  = module.lake.bucket_arn
}

module "iot" {
  count       = var.enable_iot ? 1 : 0
  source      = "../../modules/iot_core"
  name_prefix = local.name_prefix
  stream_name = module.stream.stream_name
  stream_arn  = module.stream.stream_arn
}

module "alerts" {
  source      = "../../modules/alerts"
  name_prefix = local.name_prefix
  alert_email = var.alert_email
}

# ---------------------------------------------------------------- Lambda: poller
data "aws_iam_policy_document" "poller" {
  statement {
    actions   = ["kinesis:PutRecord", "kinesis:PutRecords"]
    resources = [module.stream.stream_arn]
  }
}

module "poller" {
  source        = "../../modules/lambda_fn"
  function_name = "${local.name_prefix}-poller"
  timeout       = 120
  policy_json   = data.aws_iam_policy_document.poller.json

  files = {
    "handler.py"     = "${local.repo_root}/ingestion/lambdas/poller/handler.py"
    "locations.json" = "${local.repo_root}/config/locations.json"
  }

  environment = {
    STREAM_NAME    = module.stream.stream_name
    OPENAQ_API_KEY = var.openaq_api_key
    FIRMS_MAP_KEY  = var.firms_map_key
  }
}

module "schedules" {
  source            = "../../modules/scheduler"
  name_prefix       = local.name_prefix
  target_lambda_arn = module.poller.function_arn
  enabled           = var.enable_schedules

  schedules = {
    open-meteo = { expression = "rate(30 minutes)", sources = ["open_meteo_air", "open_meteo_weather"] }
    openaq     = { expression = "rate(1 hour)", sources = ["openaq"] }
    firms      = { expression = "rate(3 hours)", sources = ["firms"] }
  }
}

# ---------------------------------------------------------------- Lambda: stream processor
data "aws_iam_policy_document" "processor" {
  statement {
    actions   = ["dynamodb:PutItem", "dynamodb:GetItem"]
    resources = [module.latest.table_arn]
  }
  statement {
    actions   = ["sns:Publish"]
    resources = [module.alerts.topic_arn]
  }
}

module "stream_processor" {
  source             = "../../modules/lambda_fn"
  function_name      = "${local.name_prefix}-stream-processor"
  timeout            = 60
  policy_json        = data.aws_iam_policy_document.processor.json
  kinesis_source_arn = module.stream.stream_arn

  files = {
    "handler.py" = "${local.repo_root}/ingestion/lambdas/stream_processor/handler.py"
    "aqi.py"     = "${local.repo_root}/ingestion/common/aqi.py"
  }

  environment = {
    DDB_TABLE          = module.latest.table_name
    SNS_TOPIC_ARN      = module.alerts.topic_arn
    ALERT_LEVEL        = tostring(var.alert_level)
    TELEGRAM_BOT_TOKEN = var.telegram_bot_token
    TELEGRAM_CHAT_ID   = var.telegram_chat_id
  }
}

# ---------------------------------------------------------------- Cost guard
module "budget" {
  source      = "../../modules/budget"
  name_prefix = local.name_prefix
  limit_usd   = var.budget_limit_usd
  email       = var.alert_email
}
