variable "aws_region" {
  type    = string
  default = "ap-southeast-1"
}

variable "project" {
  type    = string
  default = "airq"
}

variable "env" {
  type    = string
  default = "dev"
}

variable "alert_email" {
  type        = string
  default     = ""
  description = "Email nhận cảnh báo AQI và cảnh báo chi phí."
}

variable "budget_limit_usd" {
  type    = number
  default = 15
}

variable "kinesis_shard_count" {
  type    = number
  default = 1
}

variable "enable_schedules" {
  type        = bool
  default     = true
  description = "Tắt để dừng thu thập mà không phải destroy."
}

variable "enable_iot" {
  type    = bool
  default = true
}

variable "alert_level" {
  type        = number
  default     = 4
  description = "Mức VN_AQI bắt đầu cảnh báo (4 = Xấu, AQI >= 151)."
}

variable "openaq_api_key" {
  type      = string
  default   = ""
  sensitive = true
}

variable "firms_map_key" {
  type      = string
  default   = ""
  sensitive = true
}

variable "telegram_bot_token" {
  type      = string
  default   = ""
  sensitive = true
}

variable "telegram_chat_id" {
  type    = string
  default = ""
}
