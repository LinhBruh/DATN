---
description: Bắt đầu phiên - kéo code mới nhất từ máy khác và tóm tắt việc cần làm
---
Bắt đầu một phiên làm việc trên máy này theo quy trình trong CLAUDE.md:

1. Chạy `git status`. Nếu có thay đổi chưa commit, liệt kê ra và HỎI người dùng muốn commit, stash hay giữ nguyên – không tự xử lý.
2. Chạy `git pull --ff-only`. Nếu không fast-forward được (hai máy cùng sửa), dừng lại, giải thích tình huống và hỏi người dùng; không dùng --force hay reset --hard.
3. Đọc `docs/handoff/HANDOFF.md`, 3 mục cuối của `docs/handoff/WORKLOG.md`, và lướt `docs/handoff/DECISIONS.md`.
4. Nếu HANDOFF có trạng thái "ĐANG LÀM DỞ" từ máy khác, nêu rõ phần nào đang dở.
5. Tóm tắt cho người dùng (ngắn, tiếng Việt): trạng thái hiện tại, việc tiếp theo được đề xuất, vướng mắc. Hỏi muốn làm việc nào.

$ARGUMENTS
