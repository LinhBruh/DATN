"""Sinh các sơ đồ SVG cho báo cáo: kiến trúc, luồng xử lý, tech stack, cấu trúc dự án.

  python docs/diagrams/build_diagrams.py        # ghi ra docs/images/*.svg

Sửa toạ độ / nội dung ngay trong file này rồi chạy lại.
"""
from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "images"
FONT = "Inter, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'DejaVu Sans', sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'DejaVu Sans Mono', monospace"

INK, MUTED, LINE = "#14110f", "#5b6170", "#d7dae0"
AWS, AWS_BG = "#d9690b", "#fff5ea"
LOCAL, LOCAL_BG = "#1d2bd8", "#eef0ff"
SRC, SRC_BG = "#4b5563", "#f4f5f7"
ALERT, ALERT_BG = "#c81e1e", "#fff0f0"
HOT, BATCH, AI, CTRL = "#d32f2f", "#1d4ed8", "#7c3aed", "#8a8f99"


def tw(text: str, size: float, bold: bool = False) -> float:
    """Ước lượng độ rộng chữ (px)."""
    return len(text) * size * (0.60 if bold else 0.55)


class Svg:
    def __init__(self, w: int, h: int, title: str):
        self.w, self.h, self.title = w, h, title
        self.parts: list[str] = []
        self.boxes: dict[str, tuple[float, float, float, float]] = {}

    # ------------------------------------------------------------ primitives
    def text(self, x, y, s, size=13, color=INK, weight=400, anchor="start", family=FONT):
        self.parts.append(
            f'<text x="{x}" y="{y}" xml:space="preserve" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{escape(s)}</text>'
        )

    def rect(self, x, y, w, h, fill="#fff", stroke=LINE, rx=8, sw=1.2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def zone(self, x, y, w, h, title, color, bg):
        self.rect(x, y, w, h, fill=bg, stroke=color, rx=14, sw=1.4, dash="6 4")
        self.text(x + 14, y + 22, title, size=13, color=color, weight=700)

    def box(self, key, x, y, w, h, title, sub="", color=INK):
        self.boxes[key] = (x, y, w, h)
        self.parts.append(
            f'<rect x="{x}" y="{y + 2}" width="{w}" height="{h}" rx="9" fill="#000" opacity="0.06"/>'
        )
        self.rect(x, y, w, h, fill="#fff", stroke=color, rx=9, sw=1.5)
        self.parts.append(f'<rect x="{x}" y="{y}" width="5" height="{h}" rx="2" fill="{color}"/>')
        cy = y + h / 2
        if sub:
            self.text(x + w / 2 + 2, cy - 3, title, size=13, weight=700, anchor="middle")
            self.text(x + w / 2 + 2, cy + 14, sub, size=11, color=MUTED, anchor="middle")
        else:
            self.text(x + w / 2 + 2, cy + 5, title, size=13, weight=700, anchor="middle")

    def label(self, x, y, s, color):
        w = tw(s, 11) + 12
        self.rect(x - w / 2, y - 9, w, 18, fill="#fff", stroke=color, rx=9, sw=1)
        self.text(x, y + 4, s, size=11, color=color, weight=600, anchor="middle")

    def arrow(self, pts, color, label=None, at=None, dashed=False, head=True):
        d = " ".join(f"{'M' if i == 0 else 'L'}{x},{y}" for i, (x, y) in enumerate(pts))
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        mk = f' marker-end="url(#ah-{color[1:]})"' if head else ""
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"{dash}{mk}/>'
        )
        if label:
            if at is None:
                (x1, y1), (x2, y2) = pts[len(pts) // 2 - 1], pts[len(pts) // 2]
                at = ((x1 + x2) / 2, (y1 + y2) / 2)
            self.label(at[0], at[1], label, color)

    def legend(self, x, y, items):
        for color, name, dashed in items:
            dash = ' stroke-dasharray="5 4"' if dashed else ""
            self.parts.append(
                f'<line x1="{x}" y1="{y}" x2="{x + 26}" y2="{y}" stroke="{color}" stroke-width="2"{dash} '
                f'marker-end="url(#ah-{color[1:]})"/>'
            )
            self.text(x + 34, y + 4, name, size=12, color=INK)
            x += 34 + tw(name, 12) + 26

    def render(self) -> str:
        colors = {HOT, BATCH, AI, CTRL}
        markers = "".join(
            f'<marker id="ah-{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for c in colors
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
            f'height="{self.h}" role="img" aria-label="{escape(self.title)}">'
            f"<defs>{markers}</defs>"
            f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>'
            + "".join(self.parts)
            + "</svg>"
        )


# ======================================================================= 1. Kiến trúc
def architecture() -> str:
    s = Svg(1440, 930, "Kiến trúc hệ thống giám sát chất lượng không khí: AWS và máy local")
    s.text(24, 36, "Kiến trúc tổng thể – hybrid AWS + on-prem", size=22, weight=700)
    s.legend(640, 31, [(HOT, "Realtime (hot path)", False), (BATCH, "Batch (cold path)", False),
                       (AI, "Hỏi đáp AI", False), (CTRL, "Điều khiển", True)])

    s.zone(20, 70, 220, 480, "Nguồn dữ liệu", SRC, SRC_BG)
    s.zone(260, 70, 920, 480, "AWS · ap-southeast-1 · dựng bằng Terraform", AWS, AWS_BG)
    s.zone(1200, 70, 220, 200, "Cảnh báo", ALERT, ALERT_BG)
    s.zone(20, 580, 1400, 330, "Máy local (on-prem) · Docker Compose · GTX 1650 4GB", LOCAL, LOCAL_BG)

    # Sources
    for i, (t, sub) in enumerate([("Open-Meteo AQ", "PM2.5, PM10, NO₂, O₃…"), ("Open-Meteo Weather", "nhiệt độ, độ ẩm, gió"),
                                  ("OpenAQ v3", "trạm đo thực tế"), ("NASA FIRMS", "điểm cháy")]):
        s.box(f"s{i}", 40, 110 + 80 * i, 180, 58, t, sub, SRC)
    s.box("sim", 40, 460, 180, 58, "Cảm biến giả lập", "Python · mỗi 5 giây", SRC)

    # AWS
    s.box("sched", 290, 110, 170, 58, "EventBridge Scheduler", "30 phút · 1 giờ · 3 giờ", AWS)
    s.box("poller", 290, 230, 170, 58, "Lambda poller", "chuẩn hoá schema", AWS)
    s.box("cw", 290, 340, 170, 58, "CloudWatch · Budgets", "log, cảnh báo chi phí", AWS)
    s.box("iot", 290, 460, 170, 58, "AWS IoT Core", "MQTT · TLS", AWS)
    s.box("kin", 510, 330, 180, 58, "Kinesis Data Streams", "1 shard · lưu 24h", AWS)
    s.box("proc", 740, 110, 180, 58, "Lambda processor", "tính VN_AQI tức thời", AWS)
    s.box("sns", 970, 110, 180, 58, "Amazon SNS", "AQI ≥ 151 (mức Xấu)", AWS)
    s.box("ddb", 970, 210, 180, 58, "DynamoDB", "giá trị mới nhất", AWS)
    s.box("fh", 740, 330, 180, 58, "Kinesis Firehose", "gom 5 phút · GZIP", AWS)
    s.box("bronze", 740, 460, 180, 58, "S3 bronze", "JSON · event_type/dt/hr", AWS)
    s.box("athena", 970, 460, 180, 58, "Glue Catalog + Athena", "partition projection", AWS)
    s.box("iceberg", 970, 330, 180, 58, "S3 silver / gold", "Apache Iceberg", AWS)
    s.box("notify", 1220, 110, 180, 58, "Email · Telegram", "thông báo tức thì", ALERT)

    # Local
    s.box("docs", 40, 640, 180, 58, "Tài liệu", "QCVN 05 · QĐ 1459 · WHO", LOCAL)
    s.box("rag", 290, 640, 170, 58, "RAG ingest", "chunk · embed bge-m3", LOCAL)
    s.box("pg", 510, 640, 180, 58, "PostgreSQL + pgvector", "gold · rag.chunks", LOCAL)
    s.box("sync", 740, 640, 180, 58, "Sync job", "awswrangler · hằng giờ", LOCAL)
    s.box("dbt", 970, 640, 180, 58, "dbt-athena", "staging → VN_AQI → marts", LOCAL)
    s.box("grafana", 40, 800, 180, 58, "Grafana", "dashboard realtime", LOCAL)
    s.box("ollama", 290, 800, 170, 58, "Ollama", "Qwen 3–4B · bge-m3", LOCAL)
    s.box("cube", 510, 800, 180, 58, "Cube.dev", "semantic layer", LOCAL)
    s.box("agent", 740, 800, 180, 58, "LangGraph Agent", "FastAPI · 4 tools", LOCAL)
    s.box("ui", 970, 800, 180, 58, "Chainlit UI", "chatbot tiếng Việt", LOCAL)
    s.box("user", 1220, 800, 180, 58, "Người dùng", "hỏi · nhận cảnh báo", LOCAL)

    # Hot path
    for i in range(4):
        s.arrow([(220, 139 + 80 * i), (245, 139 + 80 * i)], HOT, head=False)
    s.arrow([(245, 139), (245, 379)], HOT, head=False)
    s.arrow([(245, 259), (290, 259)], HOT)
    s.arrow([(375, 168), (375, 230)], CTRL, "gọi theo lịch", dashed=True)
    s.arrow([(220, 489), (290, 489)], HOT, "MQTT", at=(255, 470))
    s.arrow([(460, 259), (485, 259), (485, 359), (510, 359)], HOT)
    s.arrow([(460, 489), (485, 489), (485, 359)], HOT, head=False)
    s.label(485, 420, "PutRecords", HOT)
    s.arrow([(600, 330), (600, 139), (740, 139)], HOT, "đọc batch ≤ 5s", at=(600, 230))
    s.arrow([(920, 139), (970, 139)], HOT)
    s.arrow([(830, 168), (830, 239), (970, 239)], HOT, "ghi trạng thái", at=(900, 239))
    s.arrow([(1150, 139), (1220, 139)], HOT)
    s.arrow([(1310, 168), (1310, 800)], HOT, "cảnh báo", at=(1310, 420))

    # Batch path
    s.arrow([(690, 359), (740, 359)], BATCH)
    s.arrow([(830, 388), (830, 460)], BATCH, "ghi S3", at=(830, 424))
    s.arrow([(920, 489), (970, 489)], BATCH)
    s.arrow([(1060, 460), (1060, 388)], BATCH, "dbt ghi Iceberg", at=(1060, 424))
    s.arrow([(1100, 640), (1100, 518)], BATCH, "chạy SQL", at=(1100, 572))
    s.arrow([(1010, 518), (1010, 610), (830, 610), (830, 640)], BATCH, "đọc gold", at=(920, 610))
    s.arrow([(740, 669), (690, 669)], BATCH)
    s.arrow([(220, 669), (290, 669)], BATCH)
    s.arrow([(460, 669), (510, 669)], BATCH)
    s.arrow([(600, 698), (600, 800)], BATCH, "SQL", at=(600, 742))
    s.arrow([(545, 698), (545, 762), (130, 762), (130, 800)], BATCH, "truy vấn", at=(250, 762))

    # AI path
    s.arrow([(1220, 829), (1150, 829)], AI)
    s.arrow([(970, 829), (920, 829)], AI)
    s.arrow([(740, 829), (690, 829)], AI)
    s.arrow([(800, 800), (800, 735), (655, 735), (655, 698)], AI, "vector search", at=(728, 735))
    s.arrow([(830, 858), (830, 888), (375, 888), (375, 858)], AI, "tool calling", at=(600, 888))
    s.arrow([(1150, 239), (1185, 239), (1185, 772), (880, 772), (880, 800)], AI, "AQI hiện tại", at=(1060, 772))
    return s.render()


# ======================================================================= 2. Luồng xử lý
def dataflow() -> str:
    s = Svg(1440, 760, "Ba luồng xử lý: realtime, batch và hỏi đáp AI")
    s.text(24, 36, "Luồng xử lý dữ liệu", size=22, weight=700)
    lanes = [
        ("A", "Realtime (hot path)", "độ trễ vài giây", HOT, "#fff3f3", [
            ("Thu thập", "Lambda poller · IoT Core", ""),
            ("Đệm sự kiện", "Kinesis Data Streams", ""),
            ("Tính AQI tức thời", "Lambda processor", ""),
            ("Lưu trạng thái", "DynamoDB · mới nhất", ""),
            ("Cảnh báo", "SNS · Telegram", ""),
        ]),
        ("B", "Batch (cold path)", "chu kỳ 1 giờ", BATCH, "#f0f4ff", [
            ("Ghi thô", "Firehose → S3", "bronze"),
            ("Làm sạch", "stg_observations", "silver"),
            ("Gộp theo giờ", "int_air_hourly", "silver"),
            ("NowCast + VN_AQI", "fct_air_quality_hourly", "gold"),
            ("Gộp ngày, QCVN", "fct_air_quality_daily", "gold"),
            ("Phục vụ", "Sync → Postgres → Cube", "serving"),
        ]),
        ("C", "Hỏi đáp AI agent", "LLM local", AI, "#f6f1ff", [
            ("Đặt câu hỏi", "Chainlit UI", ""),
            ("Chọn công cụ", "LangGraph + Qwen", ""),
            ("Gọi công cụ", "", ""),
            ("Tổng hợp câu trả lời", "LLM qua Ollama", ""),
            ("Trả lời", "kèm nguồn, thời điểm", ""),
        ]),
    ]
    tool_chips = [("Hiện tại", "DynamoDB"), ("Số liệu", "Cube"), ("Dự báo", "Open-Meteo"), ("Quy chuẩn", "pgvector")]
    y = 64
    for code, name, note, color, bg, steps in lanes:
        h = 236 if code == "C" else 180
        s.rect(20, y, 1400, h, fill=bg, stroke=color, rx=14, sw=1.2)
        s.text(44, y + 40, f"Luồng {code}", size=13, color=color, weight=700)
        s.text(44, y + 64, name, size=17, weight=700)
        s.text(44, y + 86, note, size=12, color=MUTED)
        n = len(steps)
        x0, span = 250, 1150
        bw = 168 if n == 6 else 196
        gap = (span - n * bw) / (n - 1)
        by = y + (h - 96) / 2 if code != "C" else y + 40
        for i, (title, tech, tier) in enumerate(steps):
            x = x0 + i * (bw + gap)
            bh = 96 if not (code == "C" and i == 2) else 176
            s.box(f"{code}{i}", x, by, bw, bh, "", "", color)
            s.parts.append(f'<circle cx="{x + 24}" cy="{by + 24}" r="12" fill="{color}"/>')
            s.text(x + 24, by + 28.5, str(i + 1), size=12, color="#fff", weight=700, anchor="middle")
            s.text(x + 44, by + 29, title, size=12.5 if n == 6 else 13, weight=700)
            if tech:
                s.text(x + 16, by + 58, tech, size=12, color=MUTED)
            if tier:
                tw_ = tw(tier, 11, True) + 16
                s.rect(x + 16, by + 68, tw_, 18, fill=bg, stroke=color, rx=9, sw=1)
                s.text(x + 16 + tw_ / 2, by + 81, tier, size=11, color=color, weight=600, anchor="middle")
            if code == "C" and i == 2:
                for j, (a, b) in enumerate(tool_chips):
                    cy = by + 46 + j * 31
                    s.rect(x + 14, cy, bw - 28, 25, fill=bg, stroke=color, rx=6, sw=1)
                    s.text(x + 24, cy + 17, a, size=12, weight=600)
                    s.text(x + bw - 22, cy + 17, b, size=11, color=MUTED, anchor="end")
            if i < n - 1:
                ay = by + 48
                s.arrow([(x + bw + 4, ay), (x + bw + gap - 4, ay)], color)
        y += h + 22
    return s.render()


# ======================================================================= 3. Tech stack
def techstack() -> str:
    layers = [
        ("Hạ tầng & IaC", "quản lý bằng code", [("Terraform", "a"), ("S3 remote state", "a"), ("AWS IAM", "a"),
                                                 ("AWS Budgets", "a"), ("CloudWatch Logs", "a"), ("GitHub Actions", "n")]),
        ("Thu thập", "API + cảm biến", [("EventBridge Scheduler", "a"), ("AWS Lambda · Python 3.12", "a"),
                                        ("AWS IoT Core · MQTT", "a"), ("Kinesis Data Streams", "a"), ("Kinesis Firehose", "a")]),
        ("Lưu trữ", "lakehouse + serving", [("Amazon S3", "a"), ("Apache Iceberg", "a"), ("Glue Data Catalog", "a"),
                                            ("DynamoDB", "a"), ("PostgreSQL 16", "l")]),
        ("Xử lý & biến đổi", "realtime + batch", [("Lambda stream processor", "a"), ("Amazon Athena", "a"),
                                                  ("dbt-athena", "l"), ("awswrangler", "l")]),
        ("Semantic layer", "metric dùng chung", [("Cube.dev", "l"), ("YAML cubes + views", "l"),
                                                 ("Pre-aggregations", "l"), ("REST · SQL API", "l")]),
        ("AI & RAG", "chạy trên GPU 4GB", [("Ollama", "l"), ("Qwen2.5-3B / Qwen3-4B", "l"), ("bge-m3", "l"),
                                           ("pgvector · HNSW", "l"), ("LangGraph · LangChain v1", "l")]),
        ("Ứng dụng", "người dùng cuối", [("FastAPI", "l"), ("Chainlit", "l"), ("Grafana", "l"),
                                          ("SNS · Telegram Bot", "a")]),
        ("Chất lượng & đánh giá", "đo được, kiểm thử được", [("pytest", "n"), ("dbt tests", "l"),
                                                             ("Bộ câu hỏi eval", "l"), ("RAGAS", "l")]),
    ]
    style = {"a": (AWS, AWS_BG, "AWS"), "l": (LOCAL, LOCAL_BG, "Máy local"), "n": (SRC, SRC_BG, "CI / chung")}
    row_h, top = 70, 90
    s = Svg(1440, top + len(layers) * row_h + 30, "Tech stack theo từng tầng của hệ thống")
    s.text(24, 36, "Tech stack theo tầng", size=22, weight=700)
    lx = 820
    for k in ("a", "l", "n"):
        c, bg, name = style[k]
        s.rect(lx, 22, 18, 18, fill=bg, stroke=c, rx=4, sw=1.4)
        s.text(lx + 26, 36, name, size=12)
        lx += 26 + tw(name, 12) + 34
    for i, (name, note, chips) in enumerate(layers):
        y = top + i * row_h
        s.rect(20, y, 1400, row_h - 10, fill="#fafafb" if i % 2 else "#ffffff", stroke=LINE, rx=10, sw=1)
        s.text(40, y + 27, name, size=15, weight=700)
        s.text(40, y + 46, note, size=12, color=MUTED)
        x = 280
        for chip, k in chips:
            c, bg, _ = style[k]
            w = tw(chip, 13, True) + 28
            s.rect(x, y + 14, w, 32, fill=bg, stroke=c, rx=16, sw=1.4)
            s.text(x + w / 2, y + 35, chip, size=13, weight=600, anchor="middle")
            x += w + 12
    return s.render()


# ======================================================================= 4. Cấu trúc dự án
TREE = [
    ("DATN/", "", "n"),
    ("├── infra/terraform/", "Hạ tầng AWS dạng code", "a"),
    ("│   ├── bootstrap/", "bucket lưu Terraform state", "a"),
    ("│   ├── envs/dev/", "ghép các module cho môi trường dev", "a"),
    ("│   └── modules/", "s3_lake · kinesis · firehose · lambda_fn · scheduler", "a"),
    ("│                ", "dynamodb · alerts · iot_core · analytics · budget", "a"),
    ("├── ingestion/", "Thu thập dữ liệu", "a"),
    ("│   ├── common/aqi.py", "tính VN_AQI + NowCast (dùng chung)", "a"),
    ("│   ├── lambdas/poller/", "gọi Open-Meteo, OpenAQ, FIRMS → Kinesis", "a"),
    ("│   ├── lambdas/stream_processor/", "AQI tức thời → DynamoDB, SNS", "a"),
    ("│   └── simulator/", "cảm biến giả lập (MQTT / Kinesis)", "a"),
    ("├── transform/dbt_air/", "dbt trên Athena: bronze → silver → gold", "l"),
    ("│   ├── models/staging/", "stg_observations", "l"),
    ("│   ├── models/intermediate/", "int_air_hourly", "l"),
    ("│   ├── models/marts/", "fct hourly · fct daily · dim_location", "l"),
    ("│   └── macros/vn_aqi.sql", "breakpoint VN_AQI dạng macro", "l"),
    ("├── sync/", "đồng bộ gold Athena → Postgres", "l"),
    ("├── db/init.sql", "schema gold + rag (pgvector)", "l"),
    ("├── semantic/cube/model/", "cubes + views cho agent", "l"),
    ("├── rag/", "nạp tài liệu QCVN / WHO vào pgvector", "l"),
    ("├── agent/app/", "LangGraph agent + FastAPI + 4 tools", "l"),
    ("├── ui/", "chatbot Chainlit", "l"),
    ("├── dashboards/grafana/", "datasource + dashboard tự động", "l"),
    ("├── eval/", "bộ câu hỏi + script đánh giá", "n"),
    ("├── tests/", "unit test VN_AQI", "n"),
    ("├── docs/", "sơ đồ (file này sinh ra)", "n"),
    ("├── config/locations.json", "12 điểm giám sát 3 miền", "n"),
    ("├── docker-compose.yml", "stack local", "l"),
    ("├── Makefile", "lệnh tắt: make help", "n"),
    ("└── .github/workflows/ci.yml", "terraform validate + pytest", "n"),
]


def structure() -> str:
    lh, top = 26, 96
    s = Svg(1100, top + len(TREE) * lh + 30, "Cấu trúc thư mục dự án")
    s.text(24, 36, "Cấu trúc dự án", size=22, weight=700)
    style = {"a": (AWS, "Chạy trên AWS"), "l": (LOCAL, "Chạy local"), "n": (SRC, "Chung")}
    lx = 600
    for c, name in style.values():
        s.parts.append(f'<circle cx="{lx + 6}" cy="31" r="6" fill="{c}"/>')
        s.text(lx + 18, 36, name, size=12)
        lx += 18 + tw(name, 12) + 30
    s.rect(20, top - 26, 1060, len(TREE) * lh + 22, fill="#fafafb", stroke=LINE, rx=12)
    for i, (path, note, k) in enumerate(TREE):
        y = top + i * lh
        c = style[k][0]
        s.parts.append(f'<circle cx="40" cy="{y - 4}" r="4" fill="{c}"/>')
        s.text(56, y, path, size=13.5, family=MONO, weight=600 if path.rstrip().endswith("/") else 400)
        if note:
            s.text(500, y, note, size=13, color=MUTED)
    return s.render()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("architecture", architecture), ("dataflow", dataflow),
                     ("techstack", techstack), ("project-structure", structure)]:
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print(f"docs/images/{name}.svg")


if __name__ == "__main__":
    main()
