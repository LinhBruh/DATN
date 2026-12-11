variable "function_name" { type = string }
variable "handler" {
  type    = string
  default = "handler.lambda_handler"
}
variable "files" {
  type        = map(string)
  description = "Map: tên file trong zip => đường dẫn file nguồn."
}
variable "environment" {
  type    = map(string)
  default = {}
}
variable "policy_json" {
  type    = string
  default = null
}
variable "timeout" {
  type    = number
  default = 60
}
variable "memory_size" {
  type    = number
  default = 256
}
variable "log_retention_days" {
  type    = number
  default = 7
}
variable "kinesis_source_arn" {
  type    = string
  default = null
}
