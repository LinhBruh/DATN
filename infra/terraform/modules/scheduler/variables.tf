variable "name_prefix" { type = string }
variable "target_lambda_arn" { type = string }
variable "enabled" {
  type    = bool
  default = true
}
variable "schedules" {
  type = map(object({
    expression = string
    sources    = list(string)
  }))
}
