output "endpoint" { value = data.aws_iot_endpoint.ats.endpoint_address }
output "certificate_pem" {
  value     = aws_iot_certificate.sensor.certificate_pem
  sensitive = true
}
output "private_key" {
  value     = aws_iot_certificate.sensor.private_key
  sensitive = true
}
