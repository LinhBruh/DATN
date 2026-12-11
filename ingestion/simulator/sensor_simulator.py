"""Giả lập cảm biến bụi mịn gửi dữ liệu mỗi vài giây.

Chế độ:
  --mode iot      : MQTT qua AWS IoT Core (chứng chỉ trong secrets/)
  --mode kinesis  : ghi thẳng vào Kinesis (không cần IoT Core)
  --mode stdout   : in ra màn hình để thử

Ví dụ:
  python ingestion/simulator/sensor_simulator.py --mode stdout --interval 2
  python ingestion/simulator/sensor_simulator.py --mode iot --endpoint xxxx-ats.iot.ap-southeast-1.amazonaws.com
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCATIONS = json.loads((ROOT / "config" / "locations.json").read_text(encoding="utf-8"))["locations"]

# PM2.5 nền theo vùng (µg/m³) – mùa khô miền Bắc cao hơn
BASE_PM25 = {"Bắc": 65.0, "Trung": 30.0, "Nam": 35.0}


class Sensor:
    def __init__(self, loc: dict):
        self.loc = loc
        self.base = BASE_PM25[loc["region"]] * random.uniform(0.85, 1.15)
        self.spike = 0.0

    def read(self) -> dict:
        now = datetime.now(timezone.utc)
        h_local = (now.hour + 7) % 24
        # 2 đỉnh giao thông: 7–9h và 18–21h
        diurnal = 1 + 0.25 * math.exp(-((h_local - 8) ** 2) / 4) + 0.35 * math.exp(-((h_local - 20) ** 2) / 6)
        if random.random() < 0.002:  # sự kiện đột biến (đốt rác, cháy...)
            self.spike = random.uniform(60, 150)
        self.spike *= 0.97
        pm25 = max(1.0, self.base * diurnal + self.spike + random.gauss(0, 4))
        return {
            "event_id": str(uuid.uuid4()),
            "source": "sim_sensor",
            "event_type": "sensor",
            "location_id": self.loc["location_id"],
            "lat": self.loc["lat"],
            "lon": self.loc["lon"],
            "observed_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "ingested_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "pm2_5": round(pm25, 1),
            "pm10": round(pm25 * random.uniform(1.4, 1.8), 1),
            "temperature": round(random.gauss(24, 2), 1),
            "humidity": round(min(100, random.gauss(75, 8)), 1),
        }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["iot", "kinesis", "stdout"], default="stdout")
    ap.add_argument("--interval", type=float, default=5.0)
    ap.add_argument("--endpoint", help="AWS IoT Data-ATS endpoint")
    ap.add_argument("--stream", default="airq-dev-events")
    ap.add_argument("--certs", default=str(ROOT / "secrets"))
    args = ap.parse_args()

    sensors = [Sensor(l) for l in LOCATIONS]

    if args.mode == "iot":
        import paho.mqtt.client as mqtt

        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="airq-sim")
        certs = Path(args.certs)
        client.tls_set(str(certs / "AmazonRootCA1.pem"), str(certs / "sensor.pem.crt"), str(certs / "sensor.private.key"))
        client.connect(args.endpoint, 8883)
        client.loop_start()
        send = lambda e: client.publish(f"airq/sensors/{e['location_id']}", json.dumps(e), qos=1)  # noqa: E731
    elif args.mode == "kinesis":
        import boto3

        kin = boto3.client("kinesis")
        send = lambda e: kin.put_record(StreamName=args.stream, Data=json.dumps(e).encode(), PartitionKey=e["location_id"])  # noqa: E731
    else:
        send = lambda e: print(json.dumps(e, ensure_ascii=False))  # noqa: E731

    print(f"Đang giả lập {len(sensors)} cảm biến, chế độ={args.mode}, mỗi {args.interval}s. Ctrl+C để dừng.")
    try:
        while True:
            for s in sensors:
                send(s.read())
            time.sleep(args.interval)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
