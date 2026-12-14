import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ingestion" / "common"))

import aqi  # noqa: E402


def test_sub_index_pm25_breakpoints():
    assert aqi.sub_index("pm2_5", 0) == 0
    assert aqi.sub_index("pm2_5", 25) == 50
    assert aqi.sub_index("pm2_5", 37.5) == 75
    assert aqi.sub_index("pm2_5", 600) == 500
    assert aqi.sub_index("pm2_5", None) is None


def test_category_levels():
    assert aqi.category(50).name == "Tốt"
    assert aqi.category(51).name == "Trung bình"
    assert aqi.category(151).level == 4
    assert aqi.category(350).name == "Nguy hại"


def test_nowcast_constant_series_equals_value():
    assert abs(aqi.nowcast([40.0] * 12) - 40.0) < 1e-9


def test_nowcast_requires_recent_data():
    assert aqi.nowcast([None, None, 30.0, 30.0]) is None


def test_compute_aqi_picks_dominant():
    r = aqi.compute_aqi({"pm2_5": 60, "pm10": 80, "no2": 40})
    assert r["dominant_pollutant"] == "PM2.5"
    assert r["category"] == "Kém"


def test_nowcast_volatile_series_uses_half_weight():
    # Cmin/Cmax = 0.1 <= 0.5 -> tổng (1/2)^i * C_i
    assert abs(aqi.nowcast([100.0] + [10.0] * 11) - 54.998) < 0.001


def test_nowcast_missing_hour_keeps_position():
    # Giờ thứ 2 thiếu: trọng số của giờ thứ 3 vẫn là w^2
    w = 0.8
    expected = (50 + w**2 * 40) / (1 + w**2)
    assert abs(aqi.nowcast([50.0, None, 40.0]) - expected) < 1e-9


def test_compute_aqi_without_data():
    assert aqi.compute_aqi({})["vn_aqi"] is None
