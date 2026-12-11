"""Lambda đọc Kinesis (hot path):
1. Tính AQI tức thời cho event air_quality / sensor.
2. Ghi giá trị mới nhất vào DynamoDB (agent đọc để trả lời "bây giờ").
3. Nếu mức AQI tăng lên >= ALERT_LEVEL thì gửi cảnh báo SNS (+ Telegram nếu cấu hình).
"""
from __future__ import annotations

import base64
import json
import os
import time
import urllib.parse
import urllib.request
from decimal import Decimal

import boto3

from aqi import compute_aqi

TABLE = boto3.resource("dynamodb").Table(os.environ["DDB_TABLE"])
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
ALERT_LEVEL = int(os.environ.get("ALERT_LEVEL", "4"))  # 4 = "Xấu" (AQI >= 151)
TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "")
TTL_SECONDS = 7 * 24 * 3600
sns = boto3.client("sns")

AIR_KEYS = ["pm2_5", "pm10", "no2", "so2", "o3", "co"]
WEATHER_KEYS = ["temperature", "humidity", "wind_speed", "wind_direction", "precipitation", "pressure"]


def _dec(v):
    return Decimal(str(round(v, 3))) if isinstance(v, (int, float)) else v


def _notify(evt: dict, result: dict) -> None:
    text = (
        f"⚠️ Cảnh báo chất lượng không khí\n"
        f"Vị trí: {evt['location_id']} (nguồn: {evt['source']})\n"
        f"VN_AQI: {result['vn_aqi']} – {result['category']} (chất chính: {result['dominant_pollutant']})\n"
        f"Thời điểm: {evt['observed_at']}\nKhuyến cáo: {result['advice']}"
    )
    if SNS_TOPIC_ARN:
        sns.publish(TopicArn=SNS_TOPIC_ARN, Subject="[AirQ] Cảnh báo AQI", Message=text)
    if TG_TOKEN and TG_CHAT:
        data = urllib.parse.urlencode({"chat_id": TG_CHAT, "text": text}).encode()
        urllib.request.urlopen(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", data=data, timeout=10)


def _handle(evt: dict) -> None:
    etype = evt.get("event_type")
    if etype not in ("air_quality", "sensor", "weather"):
        return
    item = {
        "location_id": evt["location_id"],
        "source": evt["source"],
        "observed_at": evt["observed_at"],
        "updated_at": int(time.time()),
        "expires_at": int(time.time()) + TTL_SECONDS,
    }
    keys = WEATHER_KEYS if etype == "weather" else AIR_KEYS
    item.update({k: _dec(evt.get(k)) for k in keys if evt.get(k) is not None})

    result = None
    if etype != "weather":
        result = compute_aqi({k: evt.get(k) for k in AIR_KEYS})
        if result["vn_aqi"] is not None:
            item.update({
                "vn_aqi": result["vn_aqi"], "level": result["level"], "category": result["category"],
                "dominant_pollutant": result["dominant_pollutant"],
            })

    old = TABLE.put_item(Item=item, ReturnValues="ALL_OLD").get("Attributes", {})
    if result and result.get("level", 0) >= ALERT_LEVEL and int(old.get("level", 0)) < result["level"]:
        _notify(evt, result)


def lambda_handler(event, context):
    failures = []
    for rec in event["Records"]:
        try:
            _handle(json.loads(base64.b64decode(rec["kinesis"]["data"])))
        except Exception as exc:
            print(f"Lỗi record {rec['kinesis']['sequenceNumber']}: {exc!r}")
            failures.append({"itemIdentifier": rec["kinesis"]["sequenceNumber"]})
    return {"batchItemFailures": failures}
