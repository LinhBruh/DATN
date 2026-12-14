# Lab 2: Terraform cơ bản

**Viết**: module `s3_lake`, `dynamodb`, `alerts`, `budget`, rồi ghép ở `envs/dev/main.tf` + `outputs.tf`.
**Mẫu**: `infra/terraform/bootstrap/main.tf`.

## Chuẩn bị
- Cài Terraform ≥ 1.10 và AWS CLI. Tạo IAM user/SSO riêng (không dùng root), `aws configure`, thử `aws sts get-caller-identity`.
- Chạy `make tf-bootstrap`, tạo `backend.hcl` và `terraform.tfvars` từ file `.example`.

## Nghĩ trước
1. State là gì? Mất file state thì chuyện gì xảy ra?
2. Vì sao bootstrap để state local còn `envs/dev` để state trên S3?

## Các bước
1. **budget** trước tiên, để có cảnh báo chi phí. Học `dynamic` block.
2. **s3_lake**: đọc `outputs.tf` để biết resource phải đặt tên gì.
3. **dynamodb**, **alerts** (học `count` có điều kiện).
4. Sau mỗi module: thêm vào `envs/dev/main.tf`, `terraform fmt -recursive`, `make tf-init` (khi có module mới), `make tf-plan`.
   **Đọc kỹ plan và đoán số resource trước khi apply.**

## Kiểm tra
- `aws s3 ls | grep airq`, `aws dynamodb describe-table --table-name airq-dev-aq-latest`
- Chạy `make tf-plan` lần nữa phải báo "No changes".
- Thí nghiệm: sửa tag bucket trên Console rồi plan lại. Đó là drift.
- `make tf-destroy` rồi apply lại từ đầu phải thành công.

## Câu hỏi bảo vệ
1. Vì sao bảng DynamoDB cần sort key `source`?
2. `count` và `for_each` khác nhau thế nào khi xoá một phần tử ở giữa?
3. `force_destroy = true` nguy hiểm ở đâu nếu là production?

Tra cứu: Terraform Registry, trang `aws_s3_bucket`, `aws_budgets_budget`, `aws_dynamodb_table`.
