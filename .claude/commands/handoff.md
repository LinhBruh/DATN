---
description: Kết thúc phiên - cập nhật HANDOFF/WORKLOG, commit và push để máy khác tiếp tục
---
Kết thúc phiên làm việc để một phiên Claude Code khác (máy khác) có thể tiếp tục ngay:

1. Xem lại những gì đã làm trong phiên này (`git status`, `git diff --stat`, và nội dung hội thoại).
2. Cập nhật `docs/handoff/HANDOFF.md`:
   - Dòng "Cập nhật lần cuối": ngày hôm nay + tên máy (`hostname`).
   - "Trạng thái": SẴN SÀNG, hoặc ĐANG LÀM DỞ kèm mô tả cụ thể file/bước đang dở.
   - Cập nhật các mục Đã xong / Đã kiểm chứng / Chưa kiểm chứng / Việc tiếp theo / Vướng mắc. Chỉ ghi "đã kiểm chứng" cho thứ thật sự đã chạy.
3. Thêm MỘT mục mới vào CUỐI `docs/handoff/WORKLOG.md` theo mẫu có sẵn.
4. Nếu có quyết định kỹ thuật mới, thêm vào `docs/handoff/DECISIONS.md`. Nếu có quy ước/bối cảnh lâu dài mới, cập nhật `CLAUDE.md`.
5. Kiểm tra không có file bí mật bị stage (.env, secrets/, *.tfvars, backend.hcl, profiles.yml). Nếu có Terraform thay đổi, chạy `terraform fmt -recursive` (hoặc qua Docker).
6. Commit với thông điệp có tiền tố máy, ví dụ `[nha] Thêm Cube pre-aggregation` hoặc `[remote] ...`, rồi `git push`.
   Nếu push bị từ chối vì remote có commit mới: `git pull --rebase`, giải quyết xung đột (hỏi người dùng nếu không chắc), rồi push lại.
7. Báo lại ngắn gọn: đã commit gì, đã push chưa, phiên sau nên bắt đầu từ đâu.

Ghi chú thêm từ người dùng (nếu có): $ARGUMENTS
