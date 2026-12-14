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
    # TODO (Lab 4)
    # 1. Chỉ xử lý air_quality / sensor / weather
    # 2. Tính AQI bằng compute_aqi (không áp dụng cho weather)
    # 3. put_item vào TABLE (dùng _dec cho số), lấy lại item cũ
    # 4. Gọi _notify CHỈ khi mức tăng lên và >= ALERT_LEVEL (tránh spam)
    raise NotImplementedError("Lab 4: _handle")


def lambda_handler(event, context):
    # TODO (Lab 4)
    # 1. Giải mã base64 + JSON từng record
    # 2. Trả về batchItemFailures để chỉ thử lại phần lỗi
    raise NotImplementedError("Lab 4: lambda_handler")
