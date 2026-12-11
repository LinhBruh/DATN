variable "name_prefix" { type = string }
variable "stream_arn" { type = string }
variable "bucket_arn" { type = string }
variable "buffering_interval" {
  type    = number
  default = 300
}
