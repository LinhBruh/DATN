output "lake_bucket" { value = module.lake.bucket_name }
output "stream_name" { value = module.stream.stream_name }
output "latest_table" { value = module.latest.table_name }
output "athena_workgroup" { value = module.analytics.workgroup }
output "glue_databases" {
  value = {
    bronze = module.analytics.bronze_database
    silver = module.analytics.silver_database
    gold   = module.analytics.gold_database
  }
}
output "alerts_topic_arn" { value = module.alerts.topic_arn }
output "iot_endpoint" { value = var.enable_iot ? module.iot[0].endpoint : null }
output "iot_certificate_pem" {
  value     = var.enable_iot ? module.iot[0].certificate_pem : null
  sensitive = true
}
output "iot_private_key" {
  value     = var.enable_iot ? module.iot[0].private_key : null
  sensitive = true
}
