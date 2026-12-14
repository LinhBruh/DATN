# Lab 6: Biến đổi dữ liệu bằng dbt

**Viết**: `stg_observations`, `int_air_hourly`, `fct_air_quality_hourly`, `fct_air_quality_daily`, macro `vn_aqi_sub_index`.
**Đề bài**: cột đầu ra theo `db/init.sql`, test trong `_staging.yml`, `_marts.yml`, `tests/`.

## Chuẩn bị
Cần vài giờ dữ liệu bronze (NowCast cần ít nhất 2 trong 3 giờ gần nhất).
```bash
uv pip install -r transform/dbt_air/requirements.txt
cp transform/dbt_air/profiles.yml.example transform/dbt_air/profiles.yml   # LAKE_BUCKET nằm trong .env
```

## Nghĩ trước
1. Vì sao tách 3 tầng thay vì viết một câu SQL lớn?
2. Vì sao staging nên incremental, còn marts ở quy mô này có thể build lại toàn bộ?

## Các bước
1. Staging → `dbt run -s stg_observations`. Chạy 2 lần, số dòng không được tăng gấp đôi.
2. Intermediate → chú ý cảm biến giả lập gửi nhiều bản ghi mỗi giờ.
3. Macro: xem SQL sinh ra bằng `dbt compile`, so với `sub_index()` ở Lab 1.
4. `fct_air_quality_hourly` khó nhất. Viết từng CTE và chạy thử từng bước trên Athena. Join theo **khoảng cách giờ**, không dùng `lag()`
   (nghĩ xem `lag()` sai ở đâu khi thiếu giờ).
5. Daily. Bỏ `enabled=false` ở từng model khi viết xong.

## Kiểm tra
- `make dbt-build` qua hết test.
- Lấy 12 giờ PM2.5 của một trạm, tính bằng `nowcast()` + `sub_index()` Python, so với kết quả SQL. Phải khớp.

## Câu hỏi bảo vệ
1. `merge` khác `insert_overwrite` thế nào? Iceberg giúp gì ở đây?
2. Dữ liệu đến muộn 4 ngày thì sao khi `lookback_days = 3`?
