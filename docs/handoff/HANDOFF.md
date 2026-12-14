# HANDOFF – trạng thái hiện tại

> Cập nhật cuối mỗi phiên bằng `/handoff`. Phiên mới đọc file này đầu tiên.

- **Cập nhật lần cuối**: 2026-12-14 · máy: remote (linhbodoi-Aspire-A715-42G)
- **Trạng thái**: SẴN SÀNG · **chế độ gia sư** (xem CLAUDE.md): người dùng tự viết code, Claude hướng dẫn

## Tiến độ lab (docs/learning/)
- [ ] Lab 1 VN_AQI  ← đang ở đây
- [ ] Lab 2 Terraform cơ bản
- [ ] Lab 3 Ingestion
- [ ] Lab 4 Realtime + cảnh báo
- [ ] Lab 5 Data lake
- [ ] Lab 6 dbt
- [ ] Lab 7 Semantic layer
- [ ] Lab 8 RAG
- [ ] Lab 9 Agent + đánh giá

## Đã kiểm chứng
- Nhánh `solution`: `aqi.py` qua 8 test, `terraform validate` OK. Các phần khác CHƯA chạy thật.
- Nhánh `main`: 8 test đỏ (đúng ý đồ, chờ Lab 1), `terraform validate` OK với envs/dev rỗng.

## Việc tiếp theo
1. Cài `make`, `uv`, tạo `.venv` Python 3.12, chạy `make test` (xem lab-01).
2. Viết `category()` → `sub_index()` → `nowcast()` → `compute_aqi()`.
3. Đối chiếu breakpoint với QĐ 1459 và giới hạn PM2.5 24h trong QCVN 05:2023 (để ý mốc áp dụng từ 2026).

## Vướng mắc / câu hỏi mở
- Chưa tra được QCVN 05:2023 tự động (trang luật chặn), cần tải bản gốc.
- Máy remote chưa có make, pip, Terraform, AWS CLI.
