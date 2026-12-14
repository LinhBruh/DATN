{{ config(enabled=false) }}
-- TODO (Lab 6): viết model rồi bỏ enabled=false.
-- Cột đầu ra phải khớp bảng gold.fct_air_quality_hourly trong db/init.sql
-- Bước: self-join 12 giờ -> w* -> NowCast -> sub-index (macro vn_aqi_sub_index) -> VN_AQI -> level/category
-- Bẫy: greatest() trả null nếu có một đối số null (xem macro greatest_ignore_nulls)
