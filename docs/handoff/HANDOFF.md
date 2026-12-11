# HANDOFF – trạng thái hiện tại

> Cập nhật cuối mỗi phiên bằng `/handoff`. Phiên mới đọc file này đầu tiên.

- **Cập nhật lần cuối**: 2026-12-11 · máy: remote (linhbodoi-Aspire-A715-42G)
- **Trạng thái**: SẴN SÀNG (không có việc làm dở)

## Đã xong
- Chốt đề tài: giám sát chất lượng không khí + semantic layer + RAG + AI agent LLM local.
- Dựng khung dự án đầy đủ (Terraform, ingestion, dbt, Cube, RAG, agent, UI, eval, Grafana, CI).
- Sơ đồ: `docs/images/*.svg|png`, trang tổng quan `docs/index.html`.
- Cơ chế làm việc nhiều máy: CLAUDE.md, thư mục `docs/handoff/`, hook SessionStart, lệnh `/sync-start`, `/handoff`.

## Đã kiểm chứng
- `terraform validate` OK (bootstrap + envs/dev) – chạy qua Docker image hashicorp/terraform:1.10.
- 5 unit test VN_AQI pass (`tests/test_aqi.py`).
- Simulator chạy `--mode stdout` OK; `docker compose config` OK.

## Chưa kiểm chứng (mới viết code)
- `terraform apply` thật trên AWS.
- dbt trên Athena, sync, Cube model, agent LangGraph (API `langchain.agents.create_agent`), RAG ingest, Chainlit UI.

## Việc tiếp theo (ưu tiên từ trên xuống)
1. Đẩy repo lên GitHub (private) để máy ở nhà clone về.
2. Trên máy có GPU: `cp .env.example .env`, `make up`, `make models`, thử chatbot (tool hiện tại/dự báo chạy không cần AWS).
3. Tải tài liệu QCVN 05:2023, QĐ 1459, WHO 2021 vào `rag/data/docs/`, chạy `make ingest-docs`.
4. Đối chiếu breakpoint VN_AQI với văn bản gốc.
5. Tạo tài khoản/cấu hình AWS, `make tf-bootstrap`, `make tf-apply`, kiểm tra dữ liệu vào S3/DynamoDB.

## Vướng mắc / câu hỏi mở
- Máy remote chưa có pip/Terraform cài sẵn (đang dùng Docker để chạy Terraform).
