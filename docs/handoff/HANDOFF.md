# HANDOFF – trạng thái hiện tại

> Cập nhật cuối mỗi phiên bằng `/handoff`. Phiên mới đọc file này đầu tiên.

- **Cập nhật lần cuối**: 2026-12-24 · máy: remote (linhbodoi-Aspire-A715-42G)
- **Trạng thái**: ĐANG LÀM DỞ Lab 3, phần 1 (còn `put_events`, `lambda_handler`) · **chế độ gia sư** (xem CLAUDE.md): người dùng tự gõ code trong terminal (nano),
  Claude hướng dẫn từng bước, từng dòng kèm giải thích vì sao

## Tiến độ lab (docs/learning/)
- [x] Lab 1 VN_AQI (Claude viết theo yêu cầu người dùng; còn đối chiếu BP với QĐ 1459)
- [x] Lab 2 Terraform cơ bản (2026-12-23)
  - [x] `budget`: xong, đã apply và kiểm tra trên AWS (budget `airq-dev`, 15 USD)
  - [x] `s3_lake`: xong, đã apply và kiểm tra trên AWS (bucket `airq-dev-lake-625250728847`)
  - [x] `dynamodb`: xong, đã apply và kiểm tra trên AWS (bảng `airq-dev-aq-latest`, TTL bật)
  - [x] `alerts`: xong, đã apply (topic `airq-dev-aq-alerts`); sau khi dựng lại, email đang `PendingConfirmation`, cần bấm xác nhận lại
  - [x] Kiểm tra cuối lab: drift, destroy rồi apply lại đều đạt; 3 câu hỏi bảo vệ Claude đã giải thích, nên hỏi lại khi ôn
- [ ] Lab 3 Ingestion  ← đang ở đây (`fetch_openaq`, `fetch_firms` có sẵn)
  - [x] `fetch_open_meteo_air`, `fetch_open_meteo_weather`: xong, chạy thử với API thật
  - [ ] `put_events`, `lambda_handler`: chưa viết
  - [ ] Terraform `kinesis`, `lambda_fn`, `scheduler`: chưa viết
- [ ] Lab 4 Realtime + cảnh báo
- [ ] Lab 5 Data lake
- [ ] Lab 6 dbt
- [ ] Lab 7 Semantic layer
- [ ] Lab 8 RAG
- [ ] Lab 9 Agent + đánh giá

## Đã kiểm chứng
- Nhánh `solution`: `aqi.py` qua 8 test, `terraform validate` OK. Các phần khác CHƯA chạy thật.
- Nhánh `main`: 8/8 test xanh sau Lab 1, `terraform validate` OK với envs/dev rỗng.
- `envs/dev` với đủ 4 module Lab 2 (2026-12-23): fmt + validate OK, state có 8 resource, `terraform plan` báo "No changes"; destroy sạch rồi dựng lại từ code thành công.
- Poller (2026-12-24, chạy trên máy, API thật): hai hàm fetch Open-Meteo trả đủ 12/12 event, không thiếu giá trị. Chưa gửi vào Kinesis.

## Tài khoản AWS (kiểm tra 2026-12-23)
- Account `625250728847`, **Paid plan** (nâng 2026-12-23), credit còn ~160 USD. ⚠️ Hết credit là tính vào thẻ: destroy sau mỗi buổi lab. Đăng nhập Console qua Google (multi-session URL).
- Sau khi nâng: Kinesis, Firehose, Lambda, Scheduler đều được phép ở `ap-southeast-2` (IAM simulator).
- Đã có: bucket state `airq-tfstate-625250728847` (bootstrap, state local), budget Console "My Zero-Spend Budget" (1 USD),
  Lambda `funcTest` + bucket `lambdaweb-...` (từ nhiệm vụ nhận credit; xoá được nếu không dùng).
- Nhiệm vụ credit: Budgets ✅, Lambda web app ✅, DynamoDB ✅ (tính cả khi tạo bằng Terraform); còn Bedrock, EC2 (+20 USD mỗi cái, tối đa 100 USD thưởng).

## Việc tiếp theo
1. Lab 3, phần chạy trên máy (chưa cần Kinesis): viết `put_events` rồi `lambda_handler` trong `ingestion/lambdas/poller/handler.py`.
   (`backend.hcl`, `terraform.tfvars` không nằm trong git, máy khác phải tạo lại từ `.example`.)
2. Lab 3, phần 2: Terraform kinesis → lambda_fn → IAM policy → scheduler.
3. Đối chiếu breakpoint với QĐ 1459 và giới hạn PM2.5 24h trong QCVN 05:2023 (để ý mốc áp dụng từ 2026).

## Vướng mắc / câu hỏi mở
- `terraform apply` báo "Apply cancelled" dù gõ `yes`: nghi do bộ gõ tiếng Việt (fcitx5 Lotus); tắt bộ gõ hoặc dùng `plan -out`.
- Chưa tra được QCVN 05:2023 tự động (trang luật chặn), cần tải bản gốc.
- Máy remote: đã có make, uv (.venv 3.12), AWS CLI 2.43, Terraform 1.17; credentials AWS (IAM user `Admin`, vùng ap-southeast-2).
  Push GitHub từ máy này đã chạy được (2026-12-22, phiên chạy bằng root). User root chưa cấu hình `git user.name/email`.
