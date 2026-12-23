# DECISIONS – quyết định kỹ thuật

> Mỗi quyết định: bối cảnh → lựa chọn → lý do. Không xoá mục cũ; nếu đổi ý, thêm mục mới và ghi "thay thế #N".

1. **Đề tài: chất lượng không khí thay vì chứng khoán.** Dữ liệu API chính thức, miễn phí, chạy 24/7 (chứng khoán
   chỉ có trong giờ giao dịch, `vnstock` không chính thức); ít rủi ro khi bảo vệ; hợp với LLM nhỏ.
2. **Hybrid AWS + local.** Thu thập/lưu trữ trên AWS (lab Terraform, DEA-C01); LLM, semantic layer, UI chạy local
   (không tốn phí API, dữ liệu không ra ngoài).
3. **LLM local 3–4B (qwen2.5:3b / qwen3:4b) qua Ollama.** GPU 4GB không chạy nổi 7B. Semantic layer bù cho model nhỏ:
   agent chọn metric có sẵn thay vì tự viết SQL.
4. **Kinesis provisioned 1 shard + Firehose dynamic partitioning.** Rẻ hơn on-demand; dynamic partitioning cho phép
   thêm newline cho bản tin IoT và phân vùng theo event_type.
5. **Glue table bằng Terraform + partition projection, không dùng crawler.** Schema xác định, không tốn phí crawler.
6. **Cube trên Postgres local (sync từ Athena) thay vì Cube trên Athena.** Truy vấn của chatbot nhanh, không tốn phí Athena.
7. **Cảm biến giả lập qua IoT Core.** Dữ liệu thật chỉ cập nhật theo giờ; giả lập tạo luồng tần suất cao để demo streaming.
8. **VN_AQI theo QĐ 1459/QĐ-TCMT**: PM dùng NowCast 12h, khí dùng trung bình 1h. ⚠️ Breakpoint cần đối chiếu văn bản gốc.
9. **Đồng bộ giữa các máy bằng Git + docs/handoff/**, vì memory Claude Code không đồng bộ giữa máy.
10. **Người dùng tự viết phần lõi, Claude làm gia sư.** Mục tiêu chính là học và bảo vệ được đồ án. Bản AI viết giữ ở nhánh
    `solution` để đối chiếu, không merge vào `main`.
11. **Vùng AWS `ap-southeast-2` (Sydney)** thay cho Singapore: tài khoản Free plan bị SCP giới hạn trong vùng chính lúc đăng ký.
    Free plan còn chặn Kinesis/Firehose → trước Lab 3 phải nâng Paid plan hoặc thay kiến trúc (chưa quyết).
12. **Gia sư hướng dẫn từng dòng** (2026-12-22, thay cách gợi ý theo bậc của #10; phần còn lại của #10 giữ nguyên).
    Người dùng làm hoàn toàn bằng terminal trên máy remote và muốn hiểu lý do của từng dòng; vẫn tự gõ, Claude không sửa file bài tập.
13. **Nâng Paid plan, giữ Kinesis/Firehose** (2026-12-23, chốt phần còn mở ở #11): streaming là điểm nhấn của đồ án; credit ~160 USD
    đủ dùng nếu destroy sau mỗi buổi lab.
