"""Sinh các sơ đồ SVG cho báo cáo: kiến trúc, luồng xử lý, tech stack, cấu trúc dự án.

  python docs/diagrams/build_diagrams.py        # ghi ra docs/images/*.svg và *.png

PNG được chụp bằng Google Chrome/Chromium; máy không có thì chỉ ghi SVG.
Icon nằm trong docs/diagrams/icons/ (nguồn: xem README.md ở đó).
Sửa toạ độ / nội dung ngay trong file này rồi chạy lại.
"""
from __future__ import annotations

import base64
import re
import shutil
import subprocess
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "images"
ICONS = Path(__file__).resolve().parent / "icons"
FONT = "Inter, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'DejaVu Sans', sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'DejaVu Sans Mono', monospace"

INK, MUTED, LINE = "#14110f", "#5b6170", "#d7dae0"
AWS, LOCAL, SRC = "#d9690b", "#1d2bd8", "#4b5563"
CLOUD, STEP = "#232f3e", "#0073bb"
HOT, BATCH, AI, CTRL = "#d32f2f", "#1d4ed8", "#7c3aed", "#8a8f99"


def tw(text: str, size: float, bold: bool = False) -> float:
    """Ước lượng độ rộng chữ (px)."""
    return len(text) * size * (0.60 if bold else 0.55)


def icon_def(name: str) -> str:
    svg, png = ICONS / f"{name}.svg", ICONS / f"{name}.png"
    path, mime = (svg, "image/svg+xml") if svg.exists() else (png, "image/png")
    data = base64.b64encode(path.read_bytes()).decode()
    return f'<image id="ic-{name}" width="100" height="100" href="data:{mime};base64,{data}"/>'


class Svg:
    def __init__(self, w: int, h: int, title: str):
        self.w, self.h, self.title = w, h, title
        self.parts: list[str] = []
        self.icons: set[str] = set()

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

    def icon(self, name, x, y, size):
        """Đặt icon (góc trên trái x, y). Mỗi icon chỉ nhúng một lần trong <defs>."""
        self.icons.add(name)
        self.parts.append(f'<use href="#ic-{name}" transform="translate({x} {y}) scale({size / 100})"/>')

    def node(self, icon, cx, cy, title, sub="", size=56):
        """Icon có tâm (cx, cy), tên và chú thích nằm bên dưới."""
        self.icon(icon, cx - size / 2, cy - size / 2, size)
        ty = cy + size / 2 + 17
        self.text(cx, ty, title, size=12.5, weight=700, anchor="middle")
        if sub:
            self.text(cx, ty + 15, sub, size=11, color=MUTED, anchor="middle")

    def frame(self, x, y, w, h, title, color, icon=None):
        """Khung lớn viền liền, logo ở góc trên trái (kiểu AWS Cloud)."""
        self.rect(x, y, w, h, fill="none", stroke=color, rx=0, sw=1.6)
        if icon:
            self.rect(x, y, 30, 30, fill="#fff", stroke=color, rx=0, sw=1.6)
            self.icon(icon, x + 1, y + 1, 28)
        self.text(x + (40 if icon else 12), y + 20, title, size=13, color=color, weight=700)

    def group(self, x, y, w, h, title, color=CTRL, bg="none"):
        """Nhóm con viền nét đứt."""
        self.rect(x, y, w, h, fill=bg, stroke=color, rx=0, sw=1.3, dash="6 4")
        self.text(x + 10, y + 17, title, size=12, color=color, weight=700)

    def step(self, x, y, n, color=STEP):
        """Số thứ tự bước, tâm (x, y)."""
        self.rect(x - 10, y - 10, 20, 20, fill=color, stroke="#fff", rx=3, sw=1.5)
        self.text(x, y + 4.5, str(n), size=12, color="#fff", weight=700, anchor="middle")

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
            f"<defs>{markers}{''.join(icon_def(n) for n in sorted(self.icons))}</defs>"
            f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>'
            + "".join(self.parts)
            + "</svg>"
        )


# ======================================================================= 1. Kiến trúc
ARCH_STEPS = [
    "EventBridge gọi Lambda poller theo lịch để lấy dữ liệu API",
    "Cảm biến giả lập gửi MQTT qua TLS vào IoT Core",
    "Poller và IoT Core ghi sự kiện vào Kinesis",
    "Lambda processor đọc batch (≤ 5s), tính VN_AQI tức thời",
    "Ghi giá trị mới nhất của từng trạm vào DynamoDB",
    "AQI ≥ 151: gửi email qua SNS và tin nhắn Telegram",
    "Firehose gom 5 phút, ghi JSON nén vào S3 bronze",
    "dbt chạy SQL trên Athena, ghi bảng Iceberg silver/gold",
    "Sync job đọc bảng gold, chép về PostgreSQL",
    "Tài liệu quy chuẩn được cắt đoạn, embed, lưu vào pgvector",
    "Người dùng hỏi trên Chainlit, câu hỏi chuyển tới agent",
    "Agent gọi LLM qua Ollama và lấy số liệu bằng 4 tool",
]


def architecture() -> str:
    s = Svg(1440, 1170, "Kiến trúc hệ thống giám sát chất lượng không khí: AWS và máy local")
    s.text(20, 36, "Kiến trúc tổng thể – hybrid AWS + on-prem", size=22, weight=700)
    s.legend(690, 31, [(HOT, "Realtime (hot path)", False), (BATCH, "Batch (cold path)", False),
                       (AI, "Hỏi đáp AI", False), (CTRL, "Điều khiển", True)])

    r1, r2, r3, l1, l2 = 185, 350, 490, 715, 895

    # Khung
    s.group(20, 66, 190, 520, "Nguồn dữ liệu", SRC)
    s.frame(245, 66, 955, 520, "AWS Cloud · ap-southeast-2 (Sydney) · dựng bằng Terraform", CLOUD, "aws-cloud")
    s.group(1225, 66, 195, 200, "Kênh cảnh báo", SRC)
    s.frame(20, 625, 1180, 375, "Máy local (on-prem) · Docker Compose · GTX 1650 4GB", LOCAL, "docker")
    s.group(650, 100, 515, 178, "Xử lý realtime", HOT)
    s.group(810, 291, 355, 280, "Data lake (medallion)", BATCH)
    s.group(445, 432, 350, 139, "Vận hành · bảo mật · IaC", CTRL)

    # Đường đi (vẽ trước để icon nằm trên)
    # Realtime
    for y in (150, 250):
        s.arrow([(146, y), (228, y)], HOT, head=False)
    s.arrow([(228, 150), (228, r2)], HOT, head=False)
    s.arrow([(146, r2), (306, r2)], HOT)
    s.arrow([(340, 254), (340, 316)], CTRL, dashed=True)
    s.arrow([(146, r3), (306, r3)], HOT)
    s.arrow([(374, r2), (486, r2)], HOT)
    s.arrow([(374, r3), (425, r3), (425, r2)], HOT, head=False)
    s.arrow([(520, 318), (520, r1), (686, r1)], HOT)
    s.arrow([(754, r1), (866, r1)], HOT)
    s.arrow([(720, 252), (720, 267), (1080, 267), (1080, 253)], HOT)
    s.arrow([(900, 153), (900, 141), (1275, 141), (1275, 165)], HOT)
    s.arrow([(720, 153), (720, 128), (1370, 128), (1370, 153)], HOT)
    s.arrow([(1322, 266), (1322, l2 - 34)], HOT)
    # Batch
    s.arrow([(554, r2), (686, r2)], BATCH)
    s.arrow([(754, r2), (866, r2)], BATCH)
    s.arrow([(900, 418), (900, r3 - 33)], BATCH)
    s.arrow([(934, r3), (1046, r3)], BATCH)
    s.arrow([(1080, r3 - 33), (1080, 418)], BATCH)
    s.arrow([(1100, l1 - 33), (1100, 558)], BATCH)
    s.arrow([(1050, 558), (1050, 660), (720, 660), (720, l1 - 33)], BATCH)
    s.arrow([(686, l1), (554, l1)], BATCH)
    s.arrow([(149, l1), (266, l1)], BATCH)
    s.arrow([(334, l1), (486, l1)], BATCH)
    s.arrow([(520, 783), (520, l2 - 33)], BATCH)
    s.arrow([(485, 783), (485, 815), (115, 815), (115, l2 - 33)], BATCH)
    # Hỏi đáp AI
    s.arrow([(1288, l2), (934, l2)], AI)
    s.arrow([(866, l2), (754, l2)], AI)
    s.arrow([(686, l2), (554, l2)], AI)
    s.arrow([(705, l2 - 33), (705, 836), (555, 836), (555, 783)], AI)
    s.arrow([(720, 963), (720, 982), (300, 982), (300, 963)], AI)
    s.arrow([(1114, r1), (1182, r1), (1182, 815), (735, 815), (735, l2 - 33)], AI)

    # Nguồn dữ liệu
    s.node("open-meteo", 115, 150, "Open-Meteo", "không khí + thời tiết")
    s.node("openaq", 115, 250, "OpenAQ v3", "trạm đo thực tế")
    s.node("nasa", 115, r2, "NASA FIRMS", "điểm cháy")
    s.node("sensor", 115, r3, "Cảm biến giả lập", "Python · mỗi 5 giây")

    # AWS
    s.node("eventbridge", 340, r1, "EventBridge Scheduler", "30 phút · 1 giờ · 3 giờ")
    s.node("lambda", 340, r2, "Lambda poller", "chuẩn hoá schema")
    s.node("iot-core", 340, r3, "AWS IoT Core", "MQTT · TLS")
    s.node("kinesis", 520, r2, "Kinesis Data Streams", "1 shard · lưu 24h")
    s.node("lambda", 720, r1, "Lambda processor", "tính VN_AQI")
    s.node("sns", 900, r1, "Amazon SNS", "AQI ≥ 151 (mức Xấu)")
    s.node("dynamodb", 1080, r1, "DynamoDB", "giá trị mới nhất")
    s.node("firehose", 720, r2, "Data Firehose", "gom 5 phút · GZIP")
    s.node("s3", 900, r2, "S3 bronze", "JSON · event_type/dt/hr")
    s.node("glue", 900, r3, "Glue Data Catalog", "partition projection")
    s.node("athena", 1080, r3, "Amazon Athena", "SQL trên S3")
    s.node("iceberg", 1080, r2, "S3 silver / gold", "Apache Iceberg")
    for i, (ic, t, sub) in enumerate([("cloudwatch", "CloudWatch", "log"), ("budgets", "Budgets", "chi phí"),
                                      ("iam", "IAM", "phân quyền"), ("terraform", "Terraform", "IaC")]):
        s.node(ic, 490 + 87 * i, r3, t, sub, size=46)
    s.node("email", 1275, r1, "Email", "qua SNS")
    s.node("telegram", 1370, r1, "Telegram", "Bot API")

    # Local
    s.node("documents", 115, l1, "Tài liệu", "QCVN 05 · QĐ 1459 · WHO")
    s.node("python", 300, l1, "RAG ingest", "chunk · embed bge-m3")
    s.node("postgresql", 520, l1, "PostgreSQL + pgvector", "gold · rag.chunks")
    s.node("pandas", 720, l1, "Sync job", "awswrangler · hằng giờ")
    s.node("dbt", 1080, l1, "dbt-athena", "staging → VN_AQI → marts")
    s.node("grafana", 115, l2, "Grafana", "dashboard")
    s.node("ollama", 300, l2, "Ollama", "Qwen 3–4B · bge-m3")
    s.node("cube", 520, l2, "Cube.dev", "semantic layer")
    s.node("langgraph", 720, l2, "LangGraph Agent", "FastAPI · 4 tool")
    s.node("chainlit", 900, l2, "Chainlit UI", "chatbot tiếng Việt")
    s.node("user", 1322, l2, "Người dùng", "hỏi · nhận cảnh báo")

    # Số bước
    for n, x, y in [(1, 340, 284), (2, 178, r3), (3, 455, r2), (4, 600, r1), (5, 990, 267), (6, 1212, 134),
                    (7, 625, r2), (8, 1100, 605), (9, 885, 660), (10, 212, l1), (11, 1110, l2), (12, 620, l2)]:
        s.step(x, y, n)
    for i, t in enumerate(ARCH_STEPS):
        x, y = 30 + (i // 4) * 470, 1035 + (i % 4) * 32
        s.step(x, y, i + 1)
        s.text(x + 20, y + 4.5, t, size=12.5)
    return s.render()


# ======================================================================= 2. Luồng xử lý
def dataflow() -> str:
    s = Svg(1440, 740, "Ba luồng xử lý: realtime, batch và hỏi đáp AI")
    s.text(20, 36, "Luồng xử lý dữ liệu", size=22, weight=700)
    # (tiêu đề bước, công nghệ, tầng dữ liệu, icon)
    lanes = [
        ("A", "Realtime (hot path)", "độ trễ vài giây", HOT, 160, [
            ("Thu thập", "Lambda poller · IoT Core", "", ["lambda", "iot-core"]),
            ("Đệm sự kiện", "Kinesis Data Streams", "", ["kinesis"]),
            ("Tính AQI tức thời", "Lambda processor", "", ["lambda"]),
            ("Lưu trạng thái", "DynamoDB · mới nhất", "", ["dynamodb"]),
            ("Cảnh báo", "SNS · Telegram", "", ["sns", "telegram"]),
        ]),
        ("B", "Batch (cold path)", "chu kỳ 1 giờ", BATCH, 200, [
            ("Ghi thô", "Firehose → S3", "bronze", ["firehose", "s3"]),
            ("Làm sạch", "stg_observations", "silver", ["dbt"]),
            ("Gộp theo giờ", "int_air_hourly", "silver", ["dbt"]),
            ("NowCast + VN_AQI", "fct_air_quality_hourly", "gold", ["iceberg"]),
            ("Gộp ngày, QCVN", "fct_air_quality_daily", "gold", ["iceberg"]),
            ("Phục vụ", "Postgres → Cube", "serving", ["postgresql", "cube"]),
        ]),
        ("C", "Hỏi đáp AI agent", "LLM local", AI, 260, [
            ("Đặt câu hỏi", "Chainlit UI", "", ["chainlit"]),
            ("Chọn công cụ", "LangGraph + Qwen", "", ["langgraph", "qwen"]),
            ("Gọi công cụ", "", "", []),
            ("Tổng hợp câu trả lời", "LLM qua Ollama", "", ["ollama"]),
            ("Trả lời", "kèm nguồn, thời điểm", "", ["user"]),
        ]),
    ]
    tools = [("dynamodb", "Hiện tại", "DynamoDB"), ("cube", "Số liệu", "Cube"),
             ("open-meteo", "Dự báo", "Open-Meteo"), ("postgresql", "Quy chuẩn", "pgvector")]
    y, size = 62, 56
    for code, name, note, color, h, steps in lanes:
        s.rect(20, y, 1400, h, fill="none", stroke=color, rx=0, sw=1.4, dash="6 4")
        mid = y + h / 2
        s.text(40, mid - 22, f"Luồng {code}", size=13, color=color, weight=700)
        s.text(40, mid + 2, name, size=17, weight=700)
        s.text(40, mid + 24, note, size=12, color=MUTED)
        x0, x1 = 325, 1330
        gap = (x1 - x0) / (len(steps) - 1)
        cy = mid - (12 if code == "B" else 0)
        half = []
        for i, (title, tech, tier, icons) in enumerate(steps):
            cx = x0 + i * gap
            if icons:
                w = len(icons) * size + (len(icons) - 1) * 8
                for j, ic in enumerate(icons):
                    s.icon(ic, cx - w / 2 + j * (size + 8), cy - size / 2, size)
            else:                       # bước "gọi công cụ": 4 tool trong một khung
                w = 210
                s.group(cx - w / 2, y + 48, w, h - 62, "", color)
                for j, (ic, a, b) in enumerate(tools):
                    ty = y + 58 + j * 46
                    s.icon(ic, cx - w / 2 + 14, ty, 36)
                    s.text(cx - w / 2 + 62, ty + 15, a, size=12.5, weight=700)
                    s.text(cx - w / 2 + 62, ty + 31, b, size=11, color=MUTED)
            half.append(w / 2)
            ny = y + 28 if not icons else cy - size / 2 - 20
            tx = cx - (24 + tw(title, 13, True)) / 2
            s.step(tx + 10, ny, i + 1, color)
            s.text(tx + 26, ny + 4.5, title, size=13, weight=700)
            if tech:
                s.text(cx, cy + size / 2 + 18, tech, size=12, color=MUTED, anchor="middle")
            if tier:
                w_ = tw(tier, 11, True) + 16
                s.rect(cx - w_ / 2, cy + size / 2 + 28, w_, 18, fill="#fff", stroke=color, rx=9, sw=1)
                s.text(cx, cy + size / 2 + 41, tier, size=11, color=color, weight=600, anchor="middle")
        for i in range(len(steps) - 1):
            cx = x0 + i * gap
            s.arrow([(cx + half[i] + 10, cy), (cx + gap - half[i + 1] - 10, cy)], color)
        y += h + 18
    return s.render()


# ======================================================================= 3. Tech stack
def techstack() -> str:
    layers = [
        ("Hạ tầng & IaC", "quản lý bằng code", [
            ("terraform", "Terraform", "a"), ("s3", "S3 remote state", "a"), ("iam", "AWS IAM", "a"),
            ("budgets", "AWS Budgets", "a"), ("cloudwatch", "CloudWatch Logs", "a"),
            ("docker", "Docker Compose", "l"), ("githubactions", "GitHub Actions", "n")]),
        ("Thu thập", "API + cảm biến", [
            ("eventbridge", "EventBridge", "a"), ("lambda", "AWS Lambda", "a"), ("python", "Python 3.12", "a"),
            ("iot-core", "IoT Core · MQTT", "a"), ("kinesis", "Kinesis Streams", "a"),
            ("firehose", "Data Firehose", "a")]),
        ("Lưu trữ", "lakehouse + serving", [
            ("s3", "Amazon S3", "a"), ("iceberg", "Apache Iceberg", "a"), ("glue", "Glue Catalog", "a"),
            ("dynamodb", "DynamoDB", "a"), ("postgresql", "PostgreSQL 16", "l")]),
        ("Xử lý & biến đổi", "realtime + batch", [
            ("lambda", "Stream processor", "a"), ("athena", "Amazon Athena", "a"), ("dbt", "dbt-athena", "l"),
            ("pandas", "awswrangler", "l")]),
        ("Semantic layer", "metric dùng chung", [
            ("cube", "Cube.dev", "l"), ("yaml", "Cubes + views", "l")]),
        ("AI & RAG", "chạy trên GPU 4GB", [
            ("ollama", "Ollama", "l"), ("qwen", "Qwen 3–4B", "l"), ("baai", "bge-m3", "l"),
            ("postgresql", "pgvector · HNSW", "l"), ("langgraph", "LangGraph", "l")]),
        ("Ứng dụng", "người dùng cuối", [
            ("fastapi", "FastAPI", "l"), ("chainlit", "Chainlit", "l"), ("grafana", "Grafana", "l"),
            ("sns", "Amazon SNS", "a"), ("telegram", "Telegram Bot", "a")]),
        ("Chất lượng & đánh giá", "đo được, kiểm thử được", [
            ("pytest", "pytest", "n"), ("dbt", "dbt tests", "l"), ("documents", "Bộ câu hỏi eval", "l"),
            ("toolkit", "RAGAS", "l")]),
    ]
    style = {"a": (AWS, "AWS"), "l": (LOCAL, "Máy local"), "n": (SRC, "CI / chung")}
    row_h, top = 104, 66
    s = Svg(1440, top + len(layers) * row_h + 14, "Tech stack theo từng tầng của hệ thống")
    s.text(20, 36, "Tech stack theo tầng", size=22, weight=700)
    lx = 1090
    for c, name in style.values():
        s.parts.append(f'<rect x="{lx}" y="28" width="22" height="5" fill="{c}"/>')
        s.text(lx + 30, 36, name, size=12)
        lx += 30 + tw(name, 12) + 28
    for i, (name, note, chips) in enumerate(layers):
        y = top + i * row_h
        s.rect(20, y, 1400, row_h - 10, fill="#fff", stroke=LINE, rx=0, sw=1.2)
        s.text(40, y + 43, name, size=15, weight=700)
        s.text(40, y + 63, note, size=12, color=MUTED)
        for j, (ic, chip, k) in enumerate(chips):
            cx = 345 + j * 160
            s.icon(ic, cx - 24, y + 9, 48)
            s.text(cx, y + 73, chip, size=12.5, weight=600, anchor="middle")
            s.parts.append(f'<rect x="{cx - 24}" y="{y + 80}" width="48" height="4" fill="{style[k][0]}"/>')
    return s.render()


# ======================================================================= 4. Cấu trúc dự án
TREE = [
    ("DATN/", "", "n", ""),
    ("├── infra/terraform/", "Hạ tầng AWS dạng code", "a", "terraform"),
    ("│   ├── bootstrap/", "bucket lưu Terraform state", "a", "s3"),
    ("│   ├── envs/dev/", "ghép các module cho môi trường dev", "a", "terraform"),
    ("│   └── modules/", "s3_lake · kinesis · firehose · lambda_fn · scheduler", "a", "aws-cloud"),
    ("│                ", "dynamodb · alerts · iot_core · analytics · budget", "a", ""),
    ("├── ingestion/", "Thu thập dữ liệu", "a", "lambda"),
    ("│   ├── common/aqi.py", "tính VN_AQI + NowCast (dùng chung)", "a", "python"),
    ("│   ├── lambdas/poller/", "gọi Open-Meteo, OpenAQ, FIRMS → Kinesis", "a", "lambda"),
    ("│   ├── lambdas/stream_processor/", "AQI tức thời → DynamoDB, SNS", "a", "lambda"),
    ("│   └── simulator/", "cảm biến giả lập (MQTT / Kinesis)", "a", "sensor"),
    ("├── transform/dbt_air/", "dbt trên Athena: bronze → silver → gold", "l", "dbt"),
    ("│   ├── models/staging/", "stg_observations", "l", "dbt"),
    ("│   ├── models/intermediate/", "int_air_hourly", "l", "dbt"),
    ("│   ├── models/marts/", "fct hourly · fct daily · dim_location", "l", "dbt"),
    ("│   └── macros/vn_aqi.sql", "breakpoint VN_AQI dạng macro", "l", "dbt"),
    ("├── sync/", "đồng bộ gold Athena → Postgres", "l", "pandas"),
    ("├── db/init.sql", "schema gold + rag (pgvector)", "l", "postgresql"),
    ("├── semantic/cube/model/", "cubes + views cho agent", "l", "cube"),
    ("├── rag/", "nạp tài liệu QCVN / WHO vào pgvector", "l", "documents"),
    ("├── agent/app/", "LangGraph agent + FastAPI + 4 tools", "l", "langgraph"),
    ("├── ui/", "chatbot Chainlit", "l", "chainlit"),
    ("├── dashboards/grafana/", "datasource + dashboard tự động", "l", "grafana"),
    ("├── eval/", "bộ câu hỏi + script đánh giá", "n", "toolkit"),
    ("├── tests/", "unit test VN_AQI", "n", "pytest"),
    ("├── docs/", "sơ đồ (file này sinh ra)", "n", "documents"),
    ("├── config/locations.json", "12 điểm giám sát 3 miền", "n", "documents"),
    ("├── docker-compose.yml", "stack local", "l", "docker"),
    ("├── Makefile", "lệnh tắt: make help", "n", "toolkit"),
    ("└── .github/workflows/ci.yml", "terraform validate + pytest", "n", "githubactions"),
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
    for i, (path, note, k, ic) in enumerate(TREE):
        y = top + i * lh
        c = style[k][0]
        s.parts.append(f'<circle cx="36" cy="{y - 4}" r="4" fill="{c}"/>')
        s.text(50, y, path, size=13.5, family=MONO, weight=600 if path.rstrip().endswith("/") else 400)
        if note:
            s.text(500, y, note, size=13, color=MUTED)
        if ic:
            s.icon(ic, 470, y - 15, 20)
    return s.render()


def write_png(name: str) -> bool:
    """Chụp SVG ra PNG độ phân giải gấp đôi bằng Chrome headless."""
    chrome = next(filter(None, map(shutil.which, ["google-chrome", "chromium", "chromium-browser"])), None)
    if not chrome:
        return False
    svg = OUT / f"{name}.svg"
    w, h = re.search(r'width="(\d+)" height="(\d+)" role', svg.read_text(encoding="utf-8")).groups()
    subprocess.run([chrome, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={w},{h}", f"--screenshot={OUT / name}.png", svg.as_uri()],
                   check=True, capture_output=True, timeout=60)
    return True


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("architecture", architecture), ("dataflow", dataflow),
                     ("techstack", techstack), ("project-structure", structure)]:
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print(f"docs/images/{name}.svg" + (" + .png" if write_png(name) else " (không có Chrome, bỏ qua PNG)"))


if __name__ == "__main__":
    main()
