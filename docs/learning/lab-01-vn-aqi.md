# Lab 1: Tính VN_AQI

**File**: `ingestion/common/aqi.py` · **Đề bài dạng test**: `tests/test_aqi.py` · Không cần AWS, 2–4 giờ.

## Chuẩn bị (một lần)
Máy này chưa có `make` và pip, lại dùng Python 3.14 trong khi dự án dùng 3.12, nên cài `make` và `uv`:
```bash
sudo apt install make
curl -LsSf https://astral.sh/uv/install.sh | sh     # mở terminal mới sau khi cài
cd ~/DATN
uv venv --python 3.12 && source .venv/bin/activate
uv pip install pytest
make test        # 8 test đỏ là đúng
```

## Nghĩ trước
1. Vì sao không dùng thẳng nồng độ µg/m³ mà phải quy ra AQI?
2. PM2.5 và CO có thang nồng độ khác nhau hàng nghìn lần. AQI giúp so sánh chúng thế nào?

## Các bước
**1. `category()`** dễ nhất, làm trước. AQI 50 là "Tốt", 51 là "Trung bình".

**2. `sub_index()`** nội suy tuyến tính trong đoạn chứa nồng độ C:

    AQI = (I[i+1] - I[i]) / (BP[i+1] - BP[i]) * (C - BP[i]) + I[i]

Tính tay trước: PM2.5 = 60 nằm trong đoạn nào của `BP["pm2_5"]`? Ra AQI bao nhiêu? (Đáp số: 117)

**3. `nowcast()`** trung bình 12 giờ, giờ càng gần trọng số càng lớn.
- w* = Cmin / Cmax. Nồng độ ổn định thì w* gần 1; biến động mạnh thì w* nhỏ.
- w* > 0.5: tổng(w*^(i-1) × Cᵢ) / tổng(w*^(i-1)), với i = 1 là giờ hiện tại.
- w* ≤ 0.5: tổng((1/2)^i × Cᵢ).
- Thiếu 2 trong 3 giờ gần nhất thì trả `None`.

**4. `compute_aqi()`** ghép lại: AQI chung là giá trị **lớn nhất**, không phải trung bình.

## Kiểm tra
```bash
python -m pytest -q tests -k category     # chạy từng phần
make test                                  # cuối cùng: 8 passed
```

## Đối chiếu văn bản gốc (bắt buộc cho báo cáo)
Bảng `BP` được nhập theo trí nhớ của AI. Tải QĐ 1459/QĐ-TCMT (2019) và so từng số, so cả công thức NowCast.
Với QCVN 05:2023/BTNMT, tra giới hạn PM2.5 trung bình 24 giờ và **để ý chú thích về mốc áp dụng theo năm**:
code đang để 50 (`qcvn_pm25_24h` trong `dbt_project.yml`), có thể không còn đúng cho năm 2026.

## Câu hỏi bảo vệ
1. Vì sao VN_AQI lấy max chứ không lấy trung bình?
2. Vì sao PM cần NowCast, còn NO2 chỉ cần trung bình 1 giờ?
3. Luồng realtime dùng nồng độ tức thời thay NowCast. Kết quả lệch thế nào khi có đỉnh bụi ngắn?
