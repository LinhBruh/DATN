"""Tính chỉ số VN_AQI theo QĐ 1459/QĐ-TCMT (2019) của Tổng cục Môi trường.

Lưu ý: bảng breakpoint dưới đây cần được đối chiếu lại với văn bản gốc trước khi
đưa vào báo cáo. Đơn vị nồng độ: µg/m³ cho mọi chất (kể cả CO).

- PM2.5 / PM10: AQI giờ dùng giá trị NowCast (12 giờ gần nhất).
- O3, NO2, SO2, CO: AQI giờ dùng trung bình 1 giờ.
- VN_AQI = max các AQI thành phần.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

I_BREAKPOINTS = [0, 50, 100, 150, 200, 300, 400, 500]

# Breakpoint nồng độ (µg/m³) tương ứng với I_BREAKPOINTS
BP = {
    "pm2_5": [0, 25, 50, 80, 150, 250, 350, 500],
    "pm10": [0, 50, 150, 250, 350, 420, 500, 600],
    "o3": [0, 160, 200, 300, 400, 800, 1000, 1200],
    "no2": [0, 100, 200, 700, 1200, 2350, 3100, 3850],
    "so2": [0, 125, 350, 550, 800, 1600, 2100, 2630],
    "co": [0, 10000, 30000, 45000, 60000, 90000, 120000, 150000],
}

POLLUTANT_LABEL = {
    "pm2_5": "PM2.5", "pm10": "PM10", "o3": "O3", "no2": "NO2", "so2": "SO2", "co": "CO",
}


@dataclass(frozen=True)
class Category:
    level: int
    name: str
    color: str
    advice: str


CATEGORIES = [
    Category(1, "Tốt", "#00e400", "Không ảnh hưởng đến sức khỏe."),
    Category(2, "Trung bình", "#ffff00", "Nhóm nhạy cảm nên hạn chế thời gian ở bên ngoài."),
    Category(3, "Kém", "#ff7e00", "Nhóm nhạy cảm cần hạn chế hoạt động ngoài trời."),
    Category(4, "Xấu", "#ff0000", "Mọi người nên hạn chế ra ngoài; nhóm nhạy cảm tránh ra ngoài."),
    Category(5, "Rất xấu", "#8f3f97", "Mọi người hạn chế tối đa hoạt động ngoài trời."),
    Category(6, "Nguy hại", "#7e0023", "Mọi người nên ở trong nhà, đóng cửa."),
]


def sub_index(pollutant: str, conc: Optional[float]) -> Optional[int]:
    """AQI thành phần theo nội suy tuyến tính giữa hai breakpoint."""
    if conc is None or conc < 0:
        return None
    bps = BP[pollutant]
    for k in range(len(bps) - 1):
        if conc < bps[k + 1]:
            lo, hi = bps[k], bps[k + 1]
            i_lo, i_hi = I_BREAKPOINTS[k], I_BREAKPOINTS[k + 1]
            return round((i_hi - i_lo) / (hi - lo) * (conc - lo) + i_lo)
    return 500


def nowcast(values_newest_first: Iterable[Optional[float]]) -> Optional[float]:
    """NowCast cho PM: values[0] là giờ hiện tại, tối đa 12 giá trị.

    Yêu cầu ít nhất 2 trong 3 giờ gần nhất có dữ liệu.
    """
    vals = list(values_newest_first)[:12]
    if sum(v is not None for v in vals[:3]) < 2:
        return None
    present = [v for v in vals if v is not None]
    c_max, c_min = max(present), min(present)
    w_star = c_min / c_max if c_max > 0 else 1.0
    if w_star > 0.5:
        num = sum(w_star ** i * v for i, v in enumerate(vals) if v is not None)
        den = sum(w_star ** i for i, v in enumerate(vals) if v is not None)
        return num / den
    # w* <= 1/2  ->  NowCast = Σ (1/2)^i * c_i  (i bắt đầu từ 1)
    return sum(0.5 ** (i + 1) * v for i, v in enumerate(vals) if v is not None)


def category(aqi: Optional[int]) -> Optional[Category]:
    if aqi is None:
        return None
    for limit, cat in zip([50, 100, 150, 200, 300], CATEGORIES):
        if aqi <= limit:
            return cat
    return CATEGORIES[-1]


def compute_aqi(conc: dict) -> dict:
    """AQI tức thời từ một bản ghi nồng độ (dùng cho luồng realtime).

    Với PM, nếu không có lịch sử 12h thì dùng nồng độ hiện tại (xấp xỉ).
    Giá trị chính xác theo NowCast được tính lại ở tầng dbt.
    """
    subs = {p: sub_index(p, conc.get(p)) for p in BP}
    valid = {p: v for p, v in subs.items() if v is not None}
    if not valid:
        return {"vn_aqi": None, "sub_indices": subs}
    dominant = max(valid, key=valid.get)
    aqi = valid[dominant]
    cat = category(aqi)
    return {
        "vn_aqi": aqi,
        "level": cat.level,
        "category": cat.name,
        "color": cat.color,
        "advice": cat.advice,
        "dominant_pollutant": POLLUTANT_LABEL[dominant],
        "sub_indices": subs,
    }
