# TODO: thêm output khi module tương ứng đã có.
# Lab 2: lake_bucket, latest_table, alerts_topic_arn
# Lab 3: stream_name
# Lab 4: iot_endpoint, iot_certificate_pem, iot_private_key (2 cái sau sensitive; Makefile dùng các tên này)
# Lab 5: athena_workgroup, glue_databases


output "lake_bucket" { value = module.lake.bucket_name }

output "latest_table" { value = module.latest.table_name }

output "alerts_topic_arn" { value = module.alerts.topic_arn }