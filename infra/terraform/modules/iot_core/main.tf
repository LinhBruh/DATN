data "aws_region" "current" {}
data "aws_caller_identity" "me" {}

data "aws_iot_endpoint" "ats" {
  endpoint_type = "iot:Data-ATS"
}

resource "aws_iot_thing" "sensor" {
  name = "${var.name_prefix}-sim-sensor"
}

resource "aws_iot_certificate" "sensor" {
  active = true
}

resource "aws_iot_policy" "sensor" {
  name = "${var.name_prefix}-sensor-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = "iot:Connect"
        Resource = "arn:aws:iot:${data.aws_region.current.region}:${data.aws_caller_identity.me.account_id}:client/airq-sim*"
      },
      {
        Effect   = "Allow"
        Action   = "iot:Publish"
        Resource = "arn:aws:iot:${data.aws_region.current.region}:${data.aws_caller_identity.me.account_id}:topic/airq/sensors/*"
      },
    ]
  })
}

resource "aws_iot_policy_attachment" "sensor" {
  policy = aws_iot_policy.sensor.name
  target = aws_iot_certificate.sensor.arn
}

resource "aws_iot_thing_principal_attachment" "sensor" {
  thing     = aws_iot_thing.sensor.name
  principal = aws_iot_certificate.sensor.arn
}

# IoT Rule: chuyển mọi bản tin airq/sensors/<location_id> sang Kinesis
data "aws_iam_policy_document" "assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["iot.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "rule" {
  name               = "${var.name_prefix}-iot-to-kinesis"
  assume_role_policy = data.aws_iam_policy_document.assume.json
}

resource "aws_iam_role_policy" "rule" {
  role = aws_iam_role.rule.id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "kinesis:PutRecord", Resource = var.stream_arn }]
  })
}

resource "aws_iot_topic_rule" "to_kinesis" {
  name        = replace("${var.name_prefix}_sensors_to_kinesis", "-", "_")
  enabled     = true
  sql         = "SELECT * FROM 'airq/sensors/+'"
  sql_version = "2016-03-23"

  kinesis {
    role_arn      = aws_iam_role.rule.arn
    stream_name   = var.stream_name
    partition_key = "$${topic(3)}"
  }
}
