# Lab 9: AI agent và đánh giá

**Viết**: `get_air_forecast`, `query_air_metrics` trong `tools.py`; `SYSTEM_PROMPT`, `build_agent` trong `graph.py`; mở rộng `eval/questions.jsonl`.
**Mẫu**: `get_current_air_quality()`.

## Nghĩ trước
1. LLM không tự chạy hàm. Vậy "tool calling" thật ra diễn ra thế nào?
2. Docstring của tool dành cho ai đọc?

## Các bước
1. `get_air_forecast` trước (không cần AWS, không cần Cube), gọi thử riêng: `get_air_forecast.invoke({"location": "Cầu Giấy"})`.
2. `build_agent` với **một** tool, xem model có gọi đúng không, rồi mới thêm dần.
3. `query_air_metrics`: dựng query trên Cube Playground, copy JSON, rồi mới viết code sinh ra nó.
4. System prompt: bắt đầu ngắn, mỗi lần chỉ sửa một điều rồi đo lại.
5. `make up`, mở http://localhost:8080.

## Kiểm tra
- Tăng bộ câu hỏi từ 10 lên khoảng 50, `make eval` với `qwen2.5:3b` và `qwen3:4b`.
- Thí nghiệm chính của đồ án: cùng bộ câu hỏi, so **semantic layer** với **LLM tự viết SQL**.

## Câu hỏi bảo vệ
1. Làm sao bạn biết agent không bịa số?
2. `run_eval.py` chấm theo từ khoá. Trường hợp nào câu trả lời sai vẫn được tính là đúng? Bạn cải thiện thế nào?
