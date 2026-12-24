# WORKLOG – nhật ký các phiên

> Chỉ thêm mục mới ở CUỐI file. Mẫu:
>
> ## YYYY-MM-DD · máy: <remote|nha> · <tiêu đề ngắn>
> - Đã làm: ...
> - Kết quả kiểm tra: ...
> - Để lại cho phiên sau: ...

## 2026-12-11 · máy: remote · Khởi tạo dự án
- Đã làm: tư vấn chọn đề tài (so sánh fintech vs không khí → chọn không khí), dựng toàn bộ khung dự án,
  vẽ 4 sơ đồ, tạo cơ chế handoff giữa các máy.
- Kết quả kiểm tra: terraform validate OK, unit test VN_AQI pass, docker compose config OK.
- Để lại cho phiên sau: xem "Việc tiếp theo" trong HANDOFF.md.

## 2026-12-14 · máy: remote · Chuyển sang chế độ học
- Đã làm: lưu bản đầy đủ vào nhánh `solution`; thay phần lõi trên `main` bằng khung TODO; viết 9 lab trong `docs/learning/`;
  thêm 3 test cho aqi; thêm `make up-core`; ghi chế độ gia sư vào CLAUDE.md.
- Kết quả kiểm tra: lời giải aqi qua 8/8 test, bản bài tập đỏ 8/8 (đúng ý đồ); terraform fmt + validate OK.
- Để lại cho phiên sau: người dùng bắt đầu Lab 1.

## 2026-12-21 · máy: remote · Gỡ lỗi tài khoản AWS, bootstrap Terraform
- Đã làm: chẩn đoán lỗi `s3:CreateBucket` explicit deny → do SCP của Free plan (chỉ cho ap-southeast-2); đổi region toàn dự án;
  `make tf-bootstrap` thành công; người dùng hoàn thành 2 nhiệm vụ credit (Budgets, Lambda).
- Kết quả kiểm tra: bucket state tồn tại ở ap-southeast-2; IAM simulator: S3/DynamoDB/Lambda/IoT/Glue/Athena/SNS/SQS được phép,
  Kinesis/Firehose bị chặn.
- Để lại cho phiên sau: Lab 2 – viết 4 module; quyết định Paid plan trước Lab 3.

## 2026-12-22 · máy: remote · Lab 2: bắt đầu module budget
- Đã làm: người dùng tạo `backend.hcl` + `terraform.tfvars`, init `envs/dev` với backend S3, viết phần khung module `budget`
  (đổi tên resource thành `budget`, sửa `outputs.tf` cho khớp).
- Kết quả kiểm tra: `terraform fmt` + `validate` OK cho riêng module budget; chưa plan/apply.
- Để lại cho phiên sau: thêm thông báo 50/80/100% bằng dynamic block, ghép budget vào `envs/dev`, rồi làm s3_lake.
- Bổ sung cùng ngày: đổi cách gia sư sang hướng dẫn từng bước, từng dòng kèm giải thích, làm trong terminal (CLAUDE.md, DECISIONS #12).
- Bổ sung cùng ngày: người dùng viết xong `budget` (dynamic block), ghép vào `envs/dev`, báo đã apply; bắt đầu `s3_lake`.
- Bổ sung cùng ngày: người dùng viết xong `s3_lake`, ghép vào `envs/dev` kèm output `lake_bucket`, báo đã apply.
- Bổ sung cùng ngày: kiểm tra lại `budget` + `s3_lake` với AWS thật: plan "No changes", budget và bucket đều tồn tại. Đang viết `dynamodb`.
- Bổ sung cùng ngày: người dùng viết xong `dynamodb`, ghép vào `envs/dev` kèm output `latest_table`, đã apply; plan "No changes",
  nhiệm vụ credit DynamoDB hoàn thành. Tiếp theo: `alerts`.
- Bổ sung cùng ngày: vẽ lại 4 sơ đồ trong `docs/images` theo kiểu AWS reference architecture (icon + tên, đánh số bước), icon ở
  `docs/diagrams/icons/`; script tự xuất cả PNG bằng Chrome. Sửa luồng Telegram cho đúng code (Lambda gọi trực tiếp, không qua SNS).

## 2026-12-23 · máy: remote · Lab 2: hoàn thành module alerts
- Đã làm: người dùng viết `alerts` (SNS topic + email subscription có `count`), ghép vào `envs/dev` kèm output `alerts_topic_arn`, đã apply.
- Kết quả kiểm tra: plan "No changes", state 8 resource, email đã xác nhận đăng ký SNS; credit tăng lên ~160 USD.
- Để lại cho phiên sau: kiểm tra cuối Lab 2 (drift, destroy/apply lại, câu hỏi bảo vệ); quyết định Paid plan trước Lab 3.
- Bổ sung cùng ngày: hoàn thành kiểm tra cuối Lab 2. Drift được phát hiện và sửa bằng apply; destroy rồi dựng lại đủ 8 resource, plan "No changes".
  Còn chờ xác nhận lại email SNS. Tiếp theo: Lab 3.

## 2026-12-24 · máy: remote · Lab 3: xong hai hàm fetch Open-Meteo
- Đã làm: người dùng viết `fetch_open_meteo_air` và `fetch_open_meteo_weather` (commit c35abda, 2026-12-23); cập nhật tiến độ.
- Kết quả kiểm tra: chạy với API thật ra 12/12 event mỗi hàm, không thiếu giá trị; unit test 8/8.
- Để lại cho phiên sau: viết `put_events` (chia lô 500, gửi lại record lỗi), `lambda_handler`, rồi Terraform kinesis.
