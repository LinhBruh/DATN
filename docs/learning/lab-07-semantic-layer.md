# Lab 7: Đồng bộ và semantic layer

**Viết**: `replace_window`, `main` trong `sync/athena_to_postgres.py`; 2 cube và 2 view trong `semantic/cube/model/`.
**Mẫu**: `cubes/locations.yml`.

## Nghĩ trước
1. "Bao nhiêu giờ ô nhiễm ở Hà Nội?" Ba người viết ba câu SQL có thể ra ba số. Semantic layer giải quyết thế nào?
2. Vì sao LLM 3B chọn metric có sẵn thì đáng tin hơn tự viết SQL?

## Các bước
1. `cp .env.example .env`, `make up-core`, `uv pip install -r sync/requirements.txt`.
2. Viết sync. Xoá + nạp phải cùng một transaction.
3. Viết cube từng measure một, thử ngay trên Playground http://localhost:4000.
4. Viết view. Tên metric phải khớp `Metric` trong `agent/app/tools.py`.
5. Cuối cùng mới thêm pre-aggregation.

## Kiểm tra
- Chạy `make sync` 2 lần: số dòng không đổi.
- Mỗi metric trên Playground phải khớp câu SQL bạn tự viết trên Postgres.

## Câu hỏi bảo vệ
1. Vì sao không lấy trung bình của các tỷ lệ % theo ngày để ra tỷ lệ % của tháng?
2. Cửa sổ xoá lệch với cửa sổ đọc thì mất dữ liệu hay trùng dữ liệu?
