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
    # TODO (Lab 1)
    # 1. None hoặc số âm -> None
    # 2. Tìm đoạn [BP_i, BP_i+1) chứa conc
    # 3. Nội suy tuyến tính giữa I_i và I_i+1, làm tròn
    # 4. Vượt bảng -> 500
    raise NotImplementedError("Lab 1: sub_index")


def nowcast(values_newest_first: Iterable[Optional[float]]) -> Optional[float]:
    """NowCast cho PM: values[0] là giờ hiện tại, tối đa 12 giá trị.

    Yêu cầu ít nhất 2 trong 3 giờ gần nhất có dữ liệu.
    """
    # TODO (Lab 1)
    # 1. Lấy tối đa 12 giá trị; kiểm tra điều kiện 2/3 giờ gần nhất
    # 2. w* = Cmin / Cmax (cẩn thận chia cho 0)
    # 3. w* > 0.5: trung bình có trọng số w*^(i-1)
    # 4. w* <= 0.5: tổng (1/2)^i * C_i, i bắt đầu từ 1
    # Bẫy: giờ thiếu dữ liệu (None) vẫn chiếm một vị trí i
    raise NotImplementedError("Lab 1: nowcast")


def category(aqi: Optional[int]) -> Optional[Category]:
    # TODO (Lab 1)
    # Ngưỡng trên của 5 mức đầu: 50, 100, 150, 200, 300
    raise NotImplementedError("Lab 1: category")


def compute_aqi(conc: dict) -> dict:
    """AQI tức thời từ một bản ghi nồng độ (dùng cho luồng realtime).

    Với PM, nếu không có lịch sử 12h thì dùng nồng độ hiện tại (xấp xỉ).
    Giá trị chính xác theo NowCast được tính lại ở tầng dbt.
    """
    # TODO (Lab 1)
    # 1. Tính sub_index cho từng chất trong BP
    # 2. VN_AQI = giá trị lớn nhất (bỏ qua None)
    # 3. Trả về dict có các khoá: vn_aqi, level, category, color, advice,
    #    dominant_pollutant (dùng POLLUTANT_LABEL), sub_indices
    # 4. Không có chất nào hợp lệ -> {'vn_aqi': None, 'sub_indices': ...}
    raise NotImplementedError("Lab 1: compute_aqi")
