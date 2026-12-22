# Học qua dự án: lộ trình 9 lab

Trên `main`, phần lõi đã được xoá và thay bằng `TODO (Lab N)`. Bạn tự gõ lại, Claude đóng vai gia sư:
hướng dẫn từng bước, từng dòng và giải thích vì sao, làm hoàn toàn trong terminal (`nano`).

Tìm việc cần làm: `grep -rn "TODO (Lab 1)" --include="*" .`

| Lab | Bạn tự viết | Học được gì | Cần AWS? |
|---|---|---|---|
| [1](lab-01-vn-aqi.md) | `ingestion/common/aqi.py` | Nghiệp vụ VN_AQI, NowCast, làm theo unit test | Không |
| [2](lab-02-terraform-co-ban.md) | module s3_lake, dynamodb, alerts, budget | Terraform: state, module, count, dynamic | Có (gần như miễn phí) |
| [3](lab-03-ingestion.md) | poller, module kinesis, lambda_fn, scheduler | Lambda, Kinesis, IAM tối thiểu | Có (Kinesis tính theo giờ) |
| [4](lab-04-realtime.md) | stream_processor, module iot_core | Event source mapping, lỗi từng phần, MQTT | Có |
| [5](lab-05-data-lake.md) | module firehose, analytics | Partition, Glue, Athena, partition projection | Có |
| [6](lab-06-dbt.md) | 4 model dbt + macro | Medallion, incremental, Iceberg, window 12h | Có |
| [7](lab-07-semantic-layer.md) | sync, cubes, views | Nạp idempotent, định nghĩa metric | Có (sync) |
| [8](lab-08-rag.md) | chunk, embed, search_guidelines | Embedding, pgvector, trích nguồn | Không |
| [9](lab-09-agent.md) | 2 tool, system prompt, build_agent, bộ eval | Tool calling, đánh giá LLM | Không bắt buộc |

Làm lần lượt 1 → 7. Lab 8 không phụ thuộc AWS, có thể làm bất cứ lúc nào.

## Phần giữ nguyên (đọc để hiểu, không cần viết lại)
Docker Compose, Dockerfile, `db/init.sql`, Grafana, UI Chainlit, FastAPI `main.py`, simulator, CI, seed, script vẽ sơ đồ.
Một số phần giữ lại làm **mẫu**: `bootstrap/main.tf`, `fetch_firms()`, `dim_location.sql`, `cubes/locations.yml`, `get_current_air_quality()`.

## Vòng lặp cho mỗi lab
1. Đọc file lab, tự trả lời phần "Nghĩ trước".
2. Nhờ Claude hướng dẫn từng bước ("hướng dẫn tôi viết module s3_lake"), tự gõ từng dòng vào file.
   Gặp lỗi thì dán nguyên thông báo lỗi. Muốn tự thử trước thì nói "chỉ gợi ý thôi".
3. Chạy phần "Kiểm tra".
4. Nhờ Claude review: "review lab 1 giúp tôi".
5. Trả lời "Câu hỏi bảo vệ" bằng lời của bạn, ghi vào `docs/learning/ghi-chu.md` (dùng lại khi viết báo cáo).
6. Commit: `[remote] Lab 1: ...`

## Xem lời giải tham khảo
Chỉ nên xem sau khi bài của bạn đã chạy, hoặc khi thật sự bí:
```bash
git show solution:ingestion/common/aqi.py
git diff main solution -- infra/terraform/modules/kinesis
```
Lời giải không phải đáp án chuẩn: phần Python của Lab 1 đã qua test và Terraform đã qua `validate`,
còn lại **chưa từng chạy thật**, có thể có lỗi.

## Trạng thái bình thường khi đang học
- CI (pytest) đỏ cho đến khi xong Lab 1.
- `make up` sẽ lỗi ở `agent-api` cho đến khi xong Lab 9. Trước đó dùng `make up-core`.
