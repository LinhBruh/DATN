# Lab 8: RAG trên tài liệu quy chuẩn

**Viết**: `chunk`, `embed` trong `rag/ingest_docs.py`; `search_guidelines` trong `agent/app/tools.py`. Không cần AWS.

## Chuẩn bị
`docker compose up -d postgres ollama`, `make models`, `uv pip install -r rag/requirements.txt`, tải tài liệu theo `rag/data/docs/README.md`.
Nếu Ollama trong Docker không thấy GPU: cài `nvidia-container-toolkit`.

## Nghĩ trước
1. Embedding là gì? Vì sao "bụi mịn" và "PM2.5" có thể gần nhau dù không chung chữ nào?
2. Chunk quá to và quá nhỏ thì mỗi bên hỏng kiểu gì?

## Các bước
1. In ra text của một trang PDF trước. Bản scan sẽ không có chữ, phải tìm bản khác hoặc OCR.
2. `embed(["xin chào"])`: kiểm tra vector dài 1024, khớp `VECTOR(1024)` trong `db/init.sql`.
3. `chunk`, sau đó `make ingest-docs`.
4. Thử truy hồi bằng SQL hoặc Python **trước khi** đưa vào agent.

## Kiểm tra
- Viết 10 câu hỏi kèm trang chứa đáp án, đo hit@4 (đáp án có trong 4 đoạn đầu không).
- Đổi `CHUNK_CHARS` 500 / 1000 / 1500 rồi đo lại. Bảng kết quả này vào thẳng báo cáo.

## Câu hỏi bảo vệ
1. Vì sao câu hỏi và tài liệu phải dùng cùng model embedding?
2. HNSW là tìm gần đúng. Đánh đổi gì so với quét toàn bộ, và với vài trăm chunk thì có cần không?
