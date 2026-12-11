resource "aws_glue_catalog_database" "bronze" {
  name = "${var.db_prefix}_bronze"
}

resource "aws_glue_catalog_database" "silver" {
  name = "${var.db_prefix}_silver"
}

resource "aws_glue_catalog_database" "gold" {
  name = "${var.db_prefix}_gold"
}

# Bảng bronze trên JSON gzip do Firehose ghi; dùng partition projection nên không cần crawler
resource "aws_glue_catalog_table" "observations" {
  name          = "observations"
  database_name = aws_glue_catalog_database.bronze.name
  table_type    = "EXTERNAL_TABLE"

  parameters = {
    "classification"               = "json"
    "projection.enabled"           = "true"
    "projection.event_type.type"   = "enum"
    "projection.event_type.values" = "air_quality,weather,sensor,fire_hotspot"
    "projection.dt.type"           = "date"
    "projection.dt.format"         = "yyyy-MM-dd"
    "projection.dt.range"          = "2026-01-01,NOW"
    "projection.hr.type"           = "integer"
    "projection.hr.range"          = "0,23"
    "projection.hr.digits"         = "2"
    "storage.location.template"    = "s3://${var.bucket_name}/bronze/event_type=$${event_type}/dt=$${dt}/hr=$${hr}/"
  }

  partition_keys {
    name = "event_type"
    type = "string"
  }
  partition_keys {
    name = "dt"
    type = "string"
  }
  partition_keys {
    name = "hr"
    type = "string"
  }

  storage_descriptor {
    location      = "s3://${var.bucket_name}/bronze/"
    input_format  = "org.apache.hadoop.mapred.TextInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat"

    ser_de_info {
      serialization_library = "org.openx.data.jsonserde.JsonSerDe"
      parameters            = { "ignore.malformed.json" = "true" }
    }

    dynamic "columns" {
      for_each = local.columns
      content {
        name = columns.key
        type = columns.value
      }
    }
  }
}

locals {
  columns = {
    event_id       = "string"
    source         = "string"
    location_id    = "string"
    lat            = "double"
    lon            = "double"
    observed_at    = "string"
    ingested_at    = "string"
    pm2_5          = "double"
    pm10           = "double"
    no2            = "double"
    so2            = "double"
    o3             = "double"
    co             = "double"
    temperature    = "double"
    humidity       = "double"
    wind_speed     = "double"
    wind_direction = "double"
    precipitation  = "double"
    pressure       = "double"
    frp            = "double"
    confidence     = "string"
    station_name   = "string"
  }
}

resource "aws_athena_workgroup" "this" {
  name          = var.workgroup_name
  force_destroy = true

  configuration {
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true
    bytes_scanned_cutoff_per_query     = var.bytes_scanned_cutoff # chặn query quét quá nhiều (tiết kiệm)

    result_configuration {
      output_location = "s3://${var.bucket_name}/athena-results/"
    }
  }
}
