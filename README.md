# AirQ – Giám sát chất lượng không khí realtime với Semantic Layer & AI Agent

Đồ án tốt nghiệp: hệ thống thu thập dữ liệu chất lượng không khí và thời tiết gần realtime trên **AWS**
(dựng hoàn toàn bằng **Terraform**), biến đổi theo mô hình lakehouse bằng **dbt**, định nghĩa metric
trong **semantic layer (Cube)**, và một **AI agent chạy LLM local** (Ollama + Qwen 3–4B trên GTX 1650 4GB)
trả lời câu hỏi tiếng Việt, kết hợp số liệu realtime, lịch sử, dự báo và RAG trên quy chuẩn QCVN/WHO.

> **Đang ở chế độ học**: phần lõi trên `main` là bài tập, làm theo [docs/learning](docs/learning/README.md).
> Sơ đồ và hướng dẫn chạy bên dưới mô tả hệ thống khi hoàn thành. Bản tham khảo: nhánh `solution`.

![Kiến trúc](docs/images/architecture.png)

## Ba luồng xử lý

![Luồng xử lý](docs/images/dataflow.png)

| Luồng | Mục đích | Công nghệ | Độ trễ |
|---|---|---|---|
| A. Realtime (hot path) | AQI hiện tại, cảnh báo | Lambda poller / IoT Core → Kinesis → Lambda → DynamoDB, SNS | vài giây |
| B. Batch (cold path) | Lịch sử, NowCast, VN_AQI chuẩn, metric | Firehose → S3 (bronze) → dbt/Athena (Iceberg silver/gold) → Postgres → Cube | ~1 giờ |
| C. Hỏi đáp AI | Chatbot tiếng Việt | Chainlit → LangGraph + Qwen (Ollama) → 4 tool | 5–30 giây |

## Tech stack

![Tech stack](docs/images/techstack.png)

## Cấu trúc thư mục

![Cấu trúc](docs/images/project-structure.png)

## Chạy thử

### 0. Chuẩn bị
- Docker + Docker Compose, Python 3.12, Terraform ≥ 1.10, AWS CLI (đã `aws configure`)
- GPU NVIDIA: cài `nvidia-container-toolkit` để Ollama trong Docker dùng được GPU
  (hoặc cài Ollama trực tiếp trên máy và đặt `OLLAMA_BASE_URL_IN_DOCKER=http://host.docker.internal:11434`)
- `cp .env.example .env` rồi điền giá trị

### 1. Stack local (chạy được ngay, chưa cần AWS)
```bash
make up                 # Postgres+pgvector, Ollama, Cube, Grafana, Agent API, UI
make models             # tải qwen2.5:3b + bge-m3
make ingest-docs        # sau khi chép PDF quy chuẩn vào rag/data/docs/
```
- Chatbot: http://localhost:8080 · Agent API: http://localhost:8000/docs
- Cube Playground: http://localhost:4000 · Grafana: http://localhost:3000

Khi chưa có dữ liệu trên AWS, tool "hiện tại" và "dự báo" tự gọi thẳng Open-Meteo,
nên chatbot vẫn demo được.

### 2. Hạ tầng AWS
```bash
make tf-bootstrap                                   # tạo bucket lưu state (1 lần)
cp infra/terraform/envs/dev/backend.hcl.example infra/terraform/envs/dev/backend.hcl
cp infra/terraform/envs/dev/terraform.tfvars.example infra/terraform/envs/dev/terraform.tfvars
make tf-init && make tf-plan && make tf-apply
make poll-now           # gọi poller ngay
make iot-certs && make simulate   # cảm biến giả lập qua IoT Core
```

### 3. Batch + semantic layer
```bash
pip install -r transform/dbt_air/requirements.txt -r sync/requirements.txt
cp transform/dbt_air/profiles.yml.example transform/dbt_air/profiles.yml
make dbt-build          # bronze → silver → gold trên Athena
make sync               # gold → Postgres (Cube + Grafana đọc)
```

### 4. Đánh giá
```bash
make test               # unit test VN_AQI
make eval               # bộ câu hỏi → tool accuracy, keyword match, latency
LLM_MODEL=qwen3:4b make eval      # so sánh model
```

### 5. Dọn dẹp (quan trọng để tiết kiệm)
```bash
make tf-destroy
```

## Chi phí AWS ước tính (ap-southeast-1)

| Dịch vụ | Cách dùng | Ước tính/tháng nếu bật 24/7 |
|---|---|---|
| Kinesis Data Streams | 1 shard provisioned | khoảng 11–13 USD (khoản lớn nhất) |
| Firehose + dynamic partitioning | vài trăm MB | < 1 USD |
| Lambda, EventBridge Scheduler | vài nghìn lần gọi | gần như 0 (free tier) |
| DynamoDB on-demand, SNS, IoT Core | lưu lượng nhỏ | < 1 USD |
| S3 + Athena | vài GB, query có giới hạn 1GB | < 1 USD |

Con số chỉ là ước tính, hãy kiểm tra bằng AWS Pricing Calculator. Đặt `budget_limit_usd` và `alert_email`
để nhận cảnh báo; `enable_schedules=false` để tạm dừng thu thập; `make tf-destroy` sau mỗi buổi lab.

## Nguồn dữ liệu
- **Open-Meteo** Air Quality & Weather API (dữ liệu mô hình CAMS, miễn phí, phi thương mại)
- **OpenAQ v3** (trạm đo thực tế, cần API key miễn phí)
- **NASA FIRMS** (điểm cháy VIIRS, cần MAP_KEY miễn phí)
- Cảm biến giả lập (`ingestion/simulator`)
- Tài liệu RAG: xem `rag/data/docs/README.md`

## Lộ trình
- [ ] Tuần 1–2: tài khoản AWS, Budget, `terraform apply` các module lưu trữ + streaming
- [ ] Tuần 3–5: poller, IoT simulator, stream processor, cảnh báo
- [ ] Tuần 6–7: dbt models + test, sync, Cube model
- [ ] Tuần 8–9: RAG (tài liệu QCVN, QĐ 1459, WHO), đánh giá truy hồi
- [ ] Tuần 10–11: agent + UI, Grafana dashboard
- [ ] Tuần 12–14: đánh giá (local vs cloud, có/không semantic layer), viết báo cáo

## Ghi chú
- Bảng breakpoint VN_AQI (`ingestion/common/aqi.py`, `transform/dbt_air/dbt_project.yml`) và ngưỡng
  QCVN cần đối chiếu lại với văn bản gốc trước khi đưa vào báo cáo.
- Sơ đồ sinh từ `docs/diagrams/build_diagrams.py`; sửa xong chạy lại để cập nhật `docs/images/*.svg`.
