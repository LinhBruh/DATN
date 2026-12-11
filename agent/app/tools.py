"""Các công cụ (tool) mà AI agent được phép gọi."""
from __future__ import annotations

import time
from datetime import date, timedelta
from typing import Literal, Optional

import boto3
import httpx
import jwt
import psycopg
from boto3.dynamodb.conditions import Key
from langchain_core.tools import tool

from . import config

try:  # trong Docker, aqi.py được copy vào app/
    from .aqi import category, compute_aqi
except ImportError:  # chạy local: dùng bản gốc ở ingestion/common
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ingestion" / "common"))
    from aqi import category, compute_aqi
from .locations import known_places, resolve

SOURCE_LABEL = {
    "openaq": "trạm đo thực tế (OpenAQ)",
    "open_meteo": "mô hình CAMS (Open-Meteo)",
    "sim_sensor": "cảm biến giả lập",
    "open_meteo_weather": "thời tiết (Open-Meteo)",
}


# ------------------------------------------------------------------ 1. Hiện tại
def _from_dynamodb(loc: dict) -> list[dict]:
    table = boto3.resource("dynamodb", region_name=config.AWS_REGION).Table(config.DDB_LATEST_TABLE)
    return table.query(KeyConditionExpression=Key("location_id").eq(loc["location_id"]))["Items"]


def _from_open_meteo(loc: dict) -> list[dict]:
    r = httpx.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={"latitude": loc["lat"], "longitude": loc["lon"], "timezone": "Asia/Ho_Chi_Minh",
                "current": "pm2_5,pm10,nitrogen_dioxide,sulphur_dioxide,ozone,carbon_monoxide"},
        timeout=15,
    ).json()["current"]
    conc = {"pm2_5": r["pm2_5"], "pm10": r["pm10"], "no2": r["nitrogen_dioxide"],
            "so2": r["sulphur_dioxide"], "o3": r["ozone"], "co": r["carbon_monoxide"]}
    return [{"source": "open_meteo", "observed_at": r["time"], **conc, **compute_aqi(conc)}]


@tool
def get_current_air_quality(location: str) -> str:
    """Lấy chất lượng không khí HIỆN TẠI (VN_AQI, PM2.5, thời tiết) tại một quận/thành phố.
    Dùng cho câu hỏi về "bây giờ", "hôm nay", "hiện tại"."""
    locs = resolve(location)
    if not locs:
        return f"Không nhận ra địa điểm '{location}'. Hệ thống có dữ liệu: {known_places()}."
    lines = []
    for loc in locs[:4]:
        try:
            items = _from_dynamodb(loc)
        except Exception:
            items = []
        if not any("vn_aqi" in i for i in items):  # chưa có dữ liệu realtime -> gọi API trực tiếp
            items += _from_open_meteo(loc)
        for it in items:
            src = SOURCE_LABEL.get(it["source"], it["source"])
            if it["source"] == "open_meteo_weather":
                lines.append(f"- {loc['name']} ({loc['city']}), {src}: nhiệt độ {it.get('temperature')}°C, "
                             f"độ ẩm {it.get('humidity')}%, gió {it.get('wind_speed')} km/h")
            elif it.get("vn_aqi") is not None:
                lines.append(f"- {loc['name']} ({loc['city']}), {src}, lúc {it['observed_at']}: VN_AQI {it['vn_aqi']} "
                             f"({it['category']}), chất chính {it['dominant_pollutant']}, PM2.5 {it.get('pm2_5')} µg/m³")
    return "\n".join(lines) or "Chưa có dữ liệu."


# ------------------------------------------------------------------ 2. Semantic layer
Metric = Literal[
    "avg_vn_aqi", "max_vn_aqi", "avg_pm2_5", "max_pm2_5", "avg_pm10", "unhealthy_hours",
    "pct_unhealthy_hours", "avg_temperature", "avg_humidity", "avg_wind_speed",
    "days_exceed_qcvn", "days_exceed_who", "pct_days_exceed_qcvn",
]
DAILY_ONLY = {"days_exceed_qcvn", "days_exceed_who", "pct_days_exceed_qcvn"}


def _cube_load(query: dict) -> list[dict]:
    token = jwt.encode({"exp": int(time.time()) + 300}, config.CUBEJS_API_SECRET, algorithm="HS256")
    for _ in range(10):
        r = httpx.post(f"{config.CUBE_API_URL}/load", json={"query": query},
                       headers={"Authorization": token}, timeout=60).json()
        if r.get("error") == "Continue wait":
            time.sleep(1)
            continue
        if "error" in r:
            raise RuntimeError(r["error"])
        return r["data"]
    raise TimeoutError("Cube chưa trả kết quả")


@tool
def query_air_metrics(
    metric: Metric,
    date_from: str,
    date_to: str,
    group_by: Literal["city", "name", "region", "none"] = "city",
    granularity: Literal["day", "week", "month", "none"] = "none",
    city: Optional[str] = None,
    source: Literal["open_meteo", "openaq", "sim_sensor"] = "open_meteo",
) -> str:
    """Truy vấn số liệu LỊCH SỬ qua semantic layer (Cube). date_from/date_to dạng YYYY-MM-DD.
    Ví dụ: số ngày vượt QCVN của Hà Nội tháng 11 -> metric=days_exceed_qcvn, city=Hà Nội.
    days_exceed_* chỉ có ở mức ngày; các metric khác tính theo giờ."""
    view, time_dim = ("air_quality_days", "obs_date") if metric in DAILY_ONLY else ("air_quality", "obs_hour")
    td = {"dimension": f"{view}.{time_dim}", "dateRange": [date_from, date_to]}
    if granularity != "none":
        td["granularity"] = granularity
    filters = [{"member": f"{view}.source", "operator": "equals", "values": [source]}]
    if city:
        locs = resolve(city)
        if locs:
            filters.append({"member": f"{view}.city", "operator": "equals", "values": [locs[0]["city"]]})
    query = {
        "measures": [f"{view}.{metric}"],
        "dimensions": [] if group_by == "none" else [f"{view}.{group_by}"],
        "timeDimensions": [td],
        "filters": filters,
        "order": {f"{view}.{metric}": "desc"},
        "limit": 50,
    }
    rows = _cube_load(query)
    if not rows:
        return "Không có dữ liệu cho truy vấn này."
    simplify = lambda k: k.split(".")[-1]  # noqa: E731
    return "\n".join(
        ", ".join(f"{simplify(k)}={round(v, 1) if isinstance(v, float) else v}" for k, v in row.items())
        for row in rows[:30]
    )


# ------------------------------------------------------------------ 3. Dự báo
@tool
def get_air_forecast(location: str, hours: int = 24) -> str:
    """Dự báo PM2.5 / VN_AQI ước tính trong vài giờ tới (tối đa 72h) tại một địa điểm.
    Dùng cho câu hỏi "chiều nay", "ngày mai", "nên ra ngoài lúc nào"."""
    locs = resolve(location)
    if not locs:
        return f"Không nhận ra địa điểm '{location}'."
    loc = locs[0]
    data = httpx.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={"latitude": loc["lat"], "longitude": loc["lon"], "hourly": "pm2_5,pm10",
                "forecast_hours": min(hours, 72), "timezone": "Asia/Ho_Chi_Minh"},
        timeout=15,
    ).json()["hourly"]
    rows = []
    for t, p25, p10 in zip(data["time"], data["pm2_5"], data["pm10"]):
        aqi = compute_aqi({"pm2_5": p25, "pm10": p10})["vn_aqi"]
        rows.append((t, aqi, p25))
    rows = [r for r in rows if r[1] is not None]
    worst, best = max(rows, key=lambda r: r[1]), min(rows, key=lambda r: r[1])
    timeline = "; ".join(f"{t[11:16]} AQI {a}" for t, a, _ in rows[::3])
    return (f"Dự báo {loc['name']} ({loc['city']}), nguồn mô hình CAMS, AQI ước tính từ nồng độ giờ:\n"
            f"- Cao nhất: {worst[1]} ({category(worst[1]).name}) lúc {worst[0]}\n"
            f"- Thấp nhất: {best[1]} ({category(best[1]).name}) lúc {best[0]}\n- Diễn biến: {timeline}")


# ------------------------------------------------------------------ 4. RAG
@tool
def search_guidelines(query: str, k: int = 4) -> str:
    """Tìm trong tài liệu quy chuẩn và khuyến cáo (QCVN 05:2023, QĐ 1459 về VN_AQI, WHO 2021, Bộ Y tế).
    Dùng cho câu hỏi về ngưỡng, quy định, ảnh hưởng sức khỏe, cách phòng tránh."""
    emb = httpx.post(f"{config.OLLAMA_BASE_URL}/api/embed",
                     json={"model": config.EMBED_MODEL, "input": [query]}, timeout=60).json()["embeddings"][0]
    with psycopg.connect(config.PG_DSN) as conn:
        rows = conn.execute(
            "SELECT doc_name, page, content, 1 - (embedding <=> %s::vector) AS score "
            "FROM rag.chunks ORDER BY embedding <=> %s::vector LIMIT %s",
            (str(emb), str(emb), k),
        ).fetchall()
    if not rows:
        return "Kho tài liệu đang trống."
    return "\n\n".join(f"[{d}, trang {p}] (độ liên quan {s:.2f})\n{c}" for d, p, c, s in rows)


TOOLS = [get_current_air_quality, query_air_metrics, get_air_forecast, search_guidelines]


def today_context() -> str:
    t = date.today()
    return f"Hôm nay là {t.isoformat()}; tháng trước bắt đầu {(t.replace(day=1) - timedelta(days=1)).replace(day=1)}."
