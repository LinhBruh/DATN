# CLAUDE.md – Hướng dẫn cho Claude Code (đọc trước khi làm việc)

Dự án này được làm từ **nhiều máy / nhiều phiên Claude Code** (máy remote và máy ở nhà).
Memory của Claude Code nằm trên từng máy và KHÔNG đồng bộ, nên mọi ngữ cảnh chung phải nằm trong repo:

| File | Vai trò |
|---|---|
| `CLAUDE.md` (file này) | Bối cảnh dự án, quyết định đã chốt, quy ước – ít thay đổi |
| `docs/handoff/HANDOFF.md` | **Trạng thái hiện tại**: đang làm gì, việc tiếp theo, vướng mắc – cập nhật cuối mỗi phiên |
| `docs/handoff/WORKLOG.md` | Nhật ký các phiên (chỉ thêm vào cuối, không sửa mục cũ) |
| `docs/handoff/DECISIONS.md` | Các quyết định kỹ thuật và lý do (ADR rút gọn) |

## ⚠️ CHẾ ĐỘ GIA SƯ (ưu tiên cao nhất khi làm việc với code)

Người dùng muốn **tự viết code để học**. Claude hướng dẫn, KHÔNG làm hộ. Giáo trình: `docs/learning/README.md`.

- **Mặc định: hướng dẫn từng bước, từng dòng, kèm giải thích vì sao** (người dùng yêu cầu 2026-12-22, thay cho kiểu
  chỉ gợi ý theo bậc). Với mỗi phần `TODO (Lab N)`:
  1. Nói mục tiêu của bước và khái niệm cần biết, ngắn gọn.
  2. Đưa đoạn code nhỏ để người dùng **tự gõ**, rồi giải thích từng dòng: dòng đó làm gì, vì sao cần, bỏ đi thì sao.
  3. Cho lệnh kiểm tra và kết quả mong đợi. Chia bước nhỏ, đợi người dùng làm xong rồi mới sang phần sau.
- **Claude không tự sửa file bài tập** (các phần `TODO (Lab N)`), trừ khi người dùng nhờ viết hẳn phần đó. Code hướng dẫn
  nên được chạy thử trước ở thư mục tạm; không chép nguyên từ nhánh `solution` mà chưa kiểm tra.
- **Người dùng chỉ dùng terminal trên máy remote** (không có IDE): ghi rõ lệnh mở file (`nano <đường dẫn>`), vị trí cần
  chèn, phím lưu/thoát, lệnh chạy từ thư mục nào. Không hướng dẫn kiểu bấm chuột trong VS Code.
- Khi review: chạy test/validate, chỉ ra lỗi và lý do, để người dùng tự sửa. Cuối lab hỏi các "Câu hỏi bảo vệ".
- Vẫn làm giúp bình thường: cài môi trường, đọc lỗi, git, tài liệu, và các phần không phải TODO.
- Bản đầy đủ ở nhánh `solution`, phần lớn chưa chạy thật: coi là tham khảo, không phải đáp án chuẩn. Không merge vào `main`.

## Quy trình bắt buộc giữa các máy

1. **Đầu phiên**: hook `SessionStart` tự chạy `scripts/session_start.sh` (fetch git, báo nếu máy đang chậm hơn remote,
   in HANDOFF). Nếu máy đang chậm hơn remote → chạy `/sync-start` (hoặc `git pull --ff-only`) TRƯỚC khi sửa code.
2. **Trong phiên**: commit nhỏ, thông điệp rõ ràng (tiếng Việt hoặc Anh đều được), tiền tố `[remote]` / `[nha]` tuỳ máy.
3. **Cuối phiên**: chạy `/handoff` → cập nhật HANDOFF.md, thêm 1 mục vào WORKLOG.md, commit và push.
   Không bao giờ kết thúc phiên mà để thay đổi chưa commit nếu phiên khác có thể tiếp tục.
4. Chỉ một máy làm tại một thời điểm. Nếu HANDOFF ghi "ĐANG LÀM DỞ" từ máy khác, hỏi người dùng trước khi sửa cùng file.
5. Xung đột git: không dùng `--force`, không `reset --hard` khi chưa hỏi người dùng.

## Bối cảnh dự án

- Đồ án tốt nghiệp: **giám sát chất lượng không khí và thời tiết gần realtime + Semantic layer + RAG + AI agent LLM local**.
- Người làm: sinh viên, đã có chứng chỉ AWS DEA-C01, muốn lab Terraform. Mức độ: đồ án, không phải production.
- Phần cứng local: **GTX 1650 4GB VRAM** → chỉ dùng LLM 3–4B lượng tử hoá (qwen2.5:3b, qwen3:4b), embedding bge-m3.
  Không đề xuất model ≥7B chạy local.
- Ngân sách AWS thấp: ưu tiên dịch vụ serverless / trả theo dùng; tránh MSK, OpenSearch Serverless, Redshift, EMR.
  Kinesis là khoản tốn nhất (~11–13 USD/tháng nếu bật 24/7) → nhắc `make tf-destroy` sau khi lab.

## Kiến trúc (chi tiết: README.md và docs/images/architecture.png)

- **Hot path**: EventBridge → Lambda poller / IoT Core (cảm biến giả lập) → Kinesis → Lambda stream processor
  → DynamoDB (giá trị mới nhất) + SNS/Telegram (cảnh báo khi VN_AQI ≥ 151).
- **Cold path**: Kinesis → Firehose → S3 bronze (JSON gzip, partition event_type/dt/hr) → dbt-athena
  → Iceberg silver/gold → sync về Postgres local.
- **Serving/AI (local, Docker Compose)**: Postgres + pgvector, Cube.dev (semantic layer), Ollama, LangGraph agent
  (FastAPI, 4 tool: hiện tại / metric qua Cube / dự báo Open-Meteo / RAG quy chuẩn), Chainlit UI, Grafana.

## Quy ước code

- Python 3.12, dùng type hints; Lambda chỉ dùng thư viện chuẩn + boto3 (không cần layer).
- Logic VN_AQI chỉ có MỘT bản Python: `ingestion/common/aqi.py` (Lambda và agent dùng chung). Bản SQL nằm ở
  `transform/dbt_air/macros/vn_aqi.sql` + breakpoint trong `dbt_project.yml`. Sửa một bên thì phải sửa bên kia.
- Schema event chung (bronze) khai báo ở `infra/terraform/modules/analytics/main.tf` (locals.columns).
  Thêm trường mới → cập nhật cả poller, Glue table, stg_observations.
- Thời gian: lưu UTC ở bronze; từ silver trở đi dùng giờ Việt Nam (Asia/Ho_Chi_Minh).
- Terraform: mọi tài nguyên qua module trong `infra/terraform/modules/`; chạy `terraform fmt -recursive` trước commit.
- Sơ đồ: sửa `docs/diagrams/build_diagrams.py` rồi chạy lại, không sửa tay file SVG.
- Không commit: `.env`, `secrets/*`, `*.tfvars`, `backend.hcl`, `profiles.yml`, PDF trong `rag/data/docs/`.

## Lệnh thường dùng

```bash
make help            # danh sách lệnh
make up / down       # stack local
make test            # unit test
make tf-plan / tf-apply / tf-destroy
make dbt-build && make sync
python docs/diagrams/build_diagrams.py && python docs/diagrams/build_page.py   # vẽ lại sơ đồ
```

## Việc cần lưu ý

- Bảng breakpoint VN_AQI và ngưỡng QCVN 05:2023 cần đối chiếu văn bản gốc (QĐ 1459/QĐ-TCMT) – xem DECISIONS.md.
- Phần lõi trên `main` là bài tập chưa viết (TODO theo lab); tiến độ từng lab xem HANDOFF.md.
- CI pytest đỏ cho đến khi xong Lab 1; `make up` cần Lab 9, trước đó dùng `make up-core`.
