# Lab 4: Luồng realtime và cảnh báo

**Viết**: `_handle`, `lambda_handler` trong `stream_processor/handler.py`; phần event source mapping của `lambda_fn`; module `iot_core`.

## Nghĩ trước
1. AQI đứng ở 160 suốt 3 giờ, cảm biến gửi 5 giây một lần. Làm sao để không gửi hàng nghìn email?
2. Một record hỏng trong lô 100 record: thử lại cả lô gây ra chuyện gì?

## Các bước
1. `_handle`: `put_item` với `ReturnValues="ALL_OLD"` cho bạn mức AQI cũ để so sánh.
2. `lambda_handler`: dữ liệu Kinesis được mã hoá base64; trả về `batchItemFailures`.
3. Terraform: ESM (`function_response_types`, `bisect_batch_on_function_error`), IAM chỉ PutItem/GetItem + Publish.
   Nhớ đóng gói `aqi.py` cùng `handler.py` qua map `files`.
4. `iot_core`: thing → certificate → policy → topic rule. Sau đó `uv pip install paho-mqtt`, `make iot-certs`, `make simulate`.

## Kiểm tra
- `aws dynamodb scan --table-name airq-dev-aq-latest --max-items 3`
- Đặt tạm `alert_level = 2` để có email, kiểm tra chỉ nhận **một** email cho mỗi lần tăng mức, rồi đặt lại 4.
- Đo độ trễ: so `observed_at` với `updated_at`. Ghi con số này lại cho báo cáo và CV.

## Câu hỏi bảo vệ
1. Lambda đọc Kinesis là at-least-once. Code của bạn có an toàn khi một record được xử lý 2 lần không?
2. Event cũ đến muộn có ghi đè giá trị mới hơn không? Sửa thế nào? (gợi ý: ConditionExpression; lời giải tham khảo chưa xử lý)
3. Vì sao DynamoDB không nhận `float`?
