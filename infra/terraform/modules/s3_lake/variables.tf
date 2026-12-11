variable "name_prefix" { type = string }
variable "force_destroy" {
  type        = bool
  default     = true
  description = "Cho phép terraform destroy xóa bucket còn dữ liệu (chỉ dùng cho môi trường lab)."
}
