# HANDOFF – trạng thái hiện tại

> Cập nhật cuối mỗi phiên bằng `/handoff`. Phiên mới đọc file này đầu tiên.

- **Cập nhật lần cuối**: 2026-12-22 · máy: remote (linhbodoi-Aspire-A715-42G)
- **Trạng thái**: ĐANG LÀM DỞ Lab 2, tiếp theo là module `dynamodb` · **chế độ gia sư** (xem CLAUDE.md): người dùng tự gõ code trong terminal (nano),
  Claude hướng dẫn từng bước, từng dòng kèm giải thích vì sao

## Tiến độ lab (docs/learning/)
- [x] Lab 1 VN_AQI (Claude viết theo yêu cầu người dùng; còn đối chiếu BP với QĐ 1459)
- [ ] Lab 2 Terraform cơ bản  ← đang ở đây (bootstrap + init backend S3 xong)
  - [x] `budget`: xong, đã ghép vào `envs/dev`, người dùng báo đã apply (2026-12-22)
  - [x] `s3_lake`: xong, đã ghép vào `envs/dev`, người dùng báo đã apply (2026-12-22)
  - [ ] `dynamodb`, `alerts`: chưa viết
- [ ] Lab 3 Ingestion
- [ ] Lab 4 Realtime + cảnh báo
- [ ] Lab 5 Data lake
- [ ] Lab 6 dbt
- [ ] Lab 7 Semantic layer
- [ ] Lab 8 RAG
- [ ] Lab 9 Agent + đánh giá

## Đã kiểm chứng
- Nhánh `solution`: `aqi.py` qua 8 test, `terraform validate` OK. Các phần khác CHƯA chạy thật.
- Nhánh `main`: 8/8 test xanh sau Lab 1, `terraform validate` OK với envs/dev rỗng.
- Module `budget`: plan ra 1 resource với 3 thông báo; người dùng báo apply xong. Chưa xem lại kết quả plan "No changes".
- Module `s3_lake`: `validate` + plan giả lập (mock provider) ra 4 resource; người dùng báo apply xong, chưa xem lại plan.

## Tài khoản AWS (kiểm tra 2026-12-21)
- Account `625250728847`, **Free plan**, credit còn ~140 USD (hết hạn 2027-06-17). Đăng nhập Console qua Google (multi-session URL).
- Free plan khoá bằng SCP: **chỉ vùng `ap-southeast-2`** được dùng; **Kinesis và Firehose bị chặn** kể cả ở Sydney.
- Đã có: bucket state `airq-tfstate-625250728847` (bootstrap, state local), budget Console "My Zero-Spend Budget" (1 USD),
  Lambda `funcTest` + bucket `lambdaweb-...` (từ nhiệm vụ nhận credit; xoá được nếu không dùng).
- Nhiệm vụ credit: Budgets ✅, Lambda web app ✅; còn DynamoDB, Bedrock, EC2 (+20 USD mỗi cái, tối đa 100 USD thưởng).

## Việc tiếp theo
1. Lab 2: viết dynamodb → alerts, mỗi module ghép vào `envs/dev` rồi `make tf-init` + `make tf-plan` + apply. (`backend.hcl`, `terraform.tfvars` đã tạo trên máy remote;
   hai file này không nằm trong git, máy khác phải tạo lại từ `.example`.)
2. Trước Lab 3: quyết định nâng Paid plan (`aws freetier upgrade-account-plan --account-plan-type PAID --region us-east-1`,
   không quay lại được) hay sửa kiến trúc bỏ Kinesis/Firehose. Làm các nhiệm vụ credit còn lại trước khi nâng.
3. Đối chiếu breakpoint với QĐ 1459 và giới hạn PM2.5 24h trong QCVN 05:2023 (để ý mốc áp dụng từ 2026).

## Vướng mắc / câu hỏi mở
- `terraform apply` báo "Apply cancelled" dù gõ `yes`: nghi do bộ gõ tiếng Việt (fcitx5 Lotus); tắt bộ gõ hoặc dùng `plan -out`.
- Chưa tra được QCVN 05:2023 tự động (trang luật chặn), cần tải bản gốc.
- Máy remote: đã có make, uv (.venv 3.12), AWS CLI 2.43, Terraform 1.17; credentials AWS (IAM user `Admin`, vùng ap-southeast-2).
  Push GitHub từ máy này đã chạy được (2026-12-22, phiên chạy bằng root). User root chưa cấu hình `git user.name/email`.
