{{ config(materialized='table') }}

select
    location_id,
    source,
    cast(obs_hour as date) as obs_date,
    avg(pm2_5) as avg_pm2_5,
    max(pm2_5) as max_pm2_5,
    avg(pm10) as avg_pm10,
    avg(vn_aqi) as avg_vn_aqi,
    max(vn_aqi) as max_vn_aqi,
    count(*) as hours_observed,
    count_if(vn_aqi > 150) as hours_aqi_unhealthy,
    avg(pm2_5) > {{ var('qcvn_pm25_24h') }} as pm2_5_exceed_qcvn,
    avg(pm2_5) > {{ var('who_pm25_24h') }} as pm2_5_exceed_who,
    avg(temperature) as avg_temperature,
    avg(humidity) as avg_humidity,
    avg(wind_speed) as avg_wind_speed,
    sum(precipitation) as total_precipitation
from {{ ref('fct_air_quality_hourly') }}
group by 1, 2, 3
