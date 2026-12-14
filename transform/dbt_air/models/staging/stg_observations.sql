{{ config(enabled=false) }}
-- TODO (Lab 6): viết model rồi bỏ enabled=false.
-- Nguồn: source('bronze', 'observations')
-- Incremental merge theo event_id, Iceberg, partition theo ngày của obs_ts
-- Đổi observed_at (chuỗi ISO UTC) sang giờ Việt Nam: obs_ts; loại trùng bằng row_number()
-- Khi incremental chỉ đọc partition dt trong lookback_days ngày gần nhất (tiết kiệm tiền quét)
