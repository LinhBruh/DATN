-- Nồng độ âm là dữ liệu lỗi từ nguồn
select *
from {{ ref('fct_air_quality_hourly') }}
where pm2_5 < 0 or pm10 < 0 or no2 < 0 or so2 < 0 or o3 < 0 or co < 0
