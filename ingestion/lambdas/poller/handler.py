"""Lambda poller: gọi API nguồn -> chuẩn hóa thành event -> đẩy vào Kinesis.

EventBridge Scheduler gọi hàm với input dạng {"sources": ["open_meteo_air", ...]}.
Mọi event có chung schema (xem docs/README) để Firehose/Athena đọc được.
"""
from __future__ import annotations

import csv
import io
import json
import os
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone

import boto3

STREAM_NAME = os.environ["STREAM_NAME"]
OPENAQ_API_KEY = os.environ.get("OPENAQ_API_KEY", "")
FIRMS_MAP_KEY = os.environ.get("FIRMS_MAP_KEY", "")
VN_BBOX = "102.1,8.4,109.5,23.4"  # west,south,east,north

kinesis = boto3.client("kinesis")
with open(os.path.join(os.path.dirname(__file__), "locations.json"), encoding="utf-8") as f:
    LOCATIONS = json.load(f)["locations"]

# ppb/ppm -> µg/m³ (25°C, 1 atm)
MOLAR_MASS = {"no2": 46.01, "so2": 64.07, "o3": 48.00, "co": 28.01}
OPENAQ_PARAM = {"pm25": "pm2_5", "pm10": "pm10", "no2": "no2", "so2": "so2", "o3": "o3", "co": "co"}
_openaq_location_cache: dict[str, int | None] = {}


def _get(url: str, headers: dict | None = None, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "airq-thesis/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def make_event(source: str, event_type: str, loc: dict | None, observed_at: str, **metrics) -> dict:
    location_id = loc["location_id"] if loc else metrics.pop("location_id", "unknown")
    event_id = f"{source}:{location_id}:{observed_at}" if loc else str(uuid.uuid4())
    return {
        "event_id": event_id,
        "source": source,
        "event_type": event_type,
        "location_id": location_id,
        "lat": loc["lat"] if loc else metrics.pop("lat", None),
        "lon": loc["lon"] if loc else metrics.pop("lon", None),
        "observed_at": observed_at,
        "ingested_at": _now_iso(),
        **metrics,
    }


# ---------------------------------------------------------------- Open-Meteo
def _open_meteo(base: str, current: str) -> list[dict]:
    qs = urllib.parse.urlencode({
        "latitude": ",".join(str(l["lat"]) for l in LOCATIONS),
        "longitude": ",".join(str(l["lon"]) for l in LOCATIONS),
        "current": current,
        "timezone": "GMT",
    })
    data = json.loads(_get(f"{base}?{qs}"))
    return data if isinstance(data, list) else [data]


def fetch_open_meteo_air() -> list[dict]:
    rows = _open_meteo(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone",
    )
    events = []
    for loc, row in zip(LOCATIONS, rows):
        c = row["current"]
        events.append(make_event(
            "open_meteo", "air_quality", loc, c["time"] + ":00Z",
            pm2_5=c.get("pm2_5"), pm10=c.get("pm10"), no2=c.get("nitrogen_dioxide"),
            so2=c.get("sulphur_dioxide"), o3=c.get("ozone"), co=c.get("carbon_monoxide"),
        ))
    return events


def fetch_open_meteo_weather() -> list[dict]:
    rows = _open_meteo(
        "https://api.open-meteo.com/v1/forecast",
        "temperature_2m,relative_humidity_2m,precipitation,surface_pressure,wind_speed_10m,wind_direction_10m",
    )
    events = []
    for loc, row in zip(LOCATIONS, rows):
        c = row["current"]
        events.append(make_event(
            "open_meteo_weather", "weather", loc, c["time"] + ":00Z",
            temperature=c.get("temperature_2m"), humidity=c.get("relative_humidity_2m"),
            precipitation=c.get("precipitation"), pressure=c.get("surface_pressure"),
            wind_speed=c.get("wind_speed_10m"), wind_direction=c.get("wind_direction_10m"),
        ))
    return events


# ---------------------------------------------------------------- OpenAQ v3
def _to_ugm3(param: str, value: float, unit: str) -> float:
    unit = unit.lower()
    if param in MOLAR_MASS and unit == "ppm":
        return value * MOLAR_MASS[param] * 1000 / 24.45
    if param in MOLAR_MASS and unit == "ppb":
        return value * MOLAR_MASS[param] / 24.45
    return value


def fetch_openaq() -> list[dict]:
    if not OPENAQ_API_KEY:
        print("OPENAQ_API_KEY trống, bỏ qua OpenAQ")
        return []
    headers = {"X-API-Key": OPENAQ_API_KEY}
    events = []
    for loc in LOCATIONS:
        lid = loc["location_id"]
        if lid not in _openaq_location_cache:
            qs = urllib.parse.urlencode({"coordinates": f"{loc['lat']},{loc['lon']}", "radius": 15000, "limit": 1})
            res = json.loads(_get(f"https://api.openaq.org/v3/locations?{qs}", headers))["results"]
            _openaq_location_cache[lid] = res[0] if res else None
        station = _openaq_location_cache[lid]
        if not station:
            continue
        sensors = {s["id"]: s["parameter"] for s in station.get("sensors", [])}
        latest = json.loads(_get(f"https://api.openaq.org/v3/locations/{station['id']}/latest", headers))["results"]
        metrics, observed = {}, None
        for m in latest:
            p = sensors.get(m["sensorsId"])
            if not p or p["name"] not in OPENAQ_PARAM:
                continue
            key = OPENAQ_PARAM[p["name"]]
            metrics[key] = _to_ugm3(key, m["value"], p.get("units", "µg/m³"))
            observed = max(observed or "", m["datetime"]["utc"])
        if metrics:
            obs = observed.replace("+00:00", "Z")
            events.append(make_event("openaq", "air_quality", loc, obs, station_name=station.get("name"), **metrics))
    return events


# ---------------------------------------------------------------- NASA FIRMS
def fetch_firms() -> list[dict]:
    if not FIRMS_MAP_KEY:
        print("FIRMS_MAP_KEY trống, bỏ qua FIRMS")
        return []
    url = f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{FIRMS_MAP_KEY}/VIIRS_SNPP_NRT/{VN_BBOX}/1"
    reader = csv.DictReader(io.StringIO(_get(url, timeout=40).decode()))
    events = []
    for r in list(reader)[:1000]:
        t = r["acq_time"].zfill(4)
        observed = f"{r['acq_date']}T{t[:2]}:{t[2:]}:00Z"
        events.append(make_event(
            "nasa_firms", "fire_hotspot", None, observed,
            location_id="firms", lat=float(r["latitude"]), lon=float(r["longitude"]),
            frp=float(r["frp"] or 0), confidence=r.get("confidence"),
        ))
    return events


FETCHERS = {
    "open_meteo_air": fetch_open_meteo_air,
    "open_meteo_weather": fetch_open_meteo_weather,
    "openaq": fetch_openaq,
    "firms": fetch_firms,
}


def put_events(events: list[dict]) -> int:
    failed = 0
    for i in range(0, len(events), 500):
        batch = [
            {"Data": json.dumps(e, ensure_ascii=False).encode(), "PartitionKey": e["location_id"]}
            for e in events[i:i + 500]
        ]
        resp = kinesis.put_records(StreamName=STREAM_NAME, Records=batch)
        if resp["FailedRecordCount"]:
            retry = [r for r, res in zip(batch, resp["Records"]) if "ErrorCode" in res]
            failed += kinesis.put_records(StreamName=STREAM_NAME, Records=retry)["FailedRecordCount"]
    return failed


def lambda_handler(event, context):
    sources = event.get("sources") or list(FETCHERS)
    summary = {}
    for name in sources:
        try:
            events = FETCHERS[name]()
            failed = put_events(events) if events else 0
            summary[name] = {"sent": len(events) - failed, "failed": failed}
        except Exception as exc:  # một nguồn lỗi không làm hỏng các nguồn khác
            print(f"[{name}] lỗi: {exc!r}")
            summary[name] = {"error": str(exc)}
    print(json.dumps(summary))
    return summary
