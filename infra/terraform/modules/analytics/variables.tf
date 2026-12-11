variable "db_prefix" { type = string }
variable "bucket_name" { type = string }
variable "workgroup_name" { type = string }
variable "bytes_scanned_cutoff" {
  type    = number
  default = 1073741824 # 1 GB
}
