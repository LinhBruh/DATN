# Lab 3: Thu thập dữ liệu

**Viết**: 4 hàm trong `ingestion/lambdas/poller/handler.py`; module `kinesis`, `lambda_fn`, `scheduler`; ghép ở `envs/dev`.
**Mẫu**: `fetch_firms()`, `make_event()`.

## Nghĩ trước
1. Vì sao cần Kinesis ở giữa, sao Lambda không ghi thẳng S3 và DynamoDB?
2. `event_id` của Open-Meteo ghép từ nguồn + vị trí + giờ đo. Gọi API 2 lần trong cùng một giờ thì có lợi gì?

## Các bước
1. Mở URL Open-Meteo bằng trình duyệt hoặc `curl` để xem JSON thật trước khi code.
2. Viết 2 hàm fetch, thử trên máy, chưa cần deploy:
   ```bash
   uv pip install boto3
   mkdir -p /tmp/poller && cp ingestion/lambdas/poller/handler.py config/locations.json /tmp/poller/
   (cd /tmp/poller && STREAM_NAME=x AWS_DEFAULT_REGION=ap-southeast-2 \
     python -c "import handler; e = handler.fetch_open_meteo_air(); print(len(e), e[0])")   # 12 event
   ```
3. `put_events`: chia lô 500, xử lý `FailedRecordCount`.
4. Terraform theo thứ tự kinesis → lambda_fn → IAM policy (chỉ PutRecord(s) vào đúng stream) → scheduler.
   Tên function phải là `airq-dev-poller` (Makefile dùng tên này).

## Kiểm tra
- `make poll-now` trả về `{"open_meteo_air": {"sent": 12, "failed": 0}, ...}`
- Xem log trong CloudWatch; đọc thử record bằng `aws kinesis get-shard-iterator` + `get-records`.
- **Xong buổi lab: `make tf-destroy`.** Shard tính tiền theo giờ kể cả khi không có dữ liệu.

## Câu hỏi bảo vệ
1. Một shard chịu được bao nhiêu MB/s và record/s? Hệ thống của bạn dùng bao nhiêu phần trăm?
2. Vì sao PartitionKey là `location_id`? Nếu dùng một hằng số thì sao?
3. `put_records` có thể thất bại một phần mà không ném lỗi. Hậu quả nếu bỏ qua?
