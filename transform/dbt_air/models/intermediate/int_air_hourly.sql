{{ config(materialized='table') }}

-- Trung bình theo giờ cho mỗi (vị trí, nguồn) + ghép thời tiết cùng giờ
with air as (
    select
        location_id,
        source,
        date_trunc('hour', obs_ts) as obs_hour,
        avg(pm2_5) as pm2_5, avg(pm10) as pm10, avg(no2) as no2,
        avg(so2) as so2, avg(o3) as o3, avg(co) as co,
        count(*) as n_readings
    from {{ ref('stg_observations') }}
    where event_type in ('air_quality', 'sensor')
    group by 1, 2, 3
),

weather as (
    select
        location_id,
        date_trunc('hour', obs_ts) as obs_hour,
        avg(temperature) as temperature, avg(humidity) as humidity,
        avg(wind_speed) as wind_speed, avg(wind_direction) as wind_direction,
        sum(precipitation) as precipitation
    from {{ ref('stg_observations') }}
    where event_type = 'weather'
    group by 1, 2
)

select
    a.*,
    w.temperature, w.humidity, w.wind_speed, w.wind_direction, w.precipitation
from air a
left join weather w
    on a.location_id = w.location_id
   and a.obs_hour = w.obs_hour
