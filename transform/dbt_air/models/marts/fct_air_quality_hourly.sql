{{ config(materialized='table', partitioned_by=['month(obs_hour)']) }}

-- VN_AQI giờ: PM dùng NowCast 12h, khí dùng trung bình 1h
with h as (
    select * from {{ ref('int_air_hourly') }}
),

win as (  -- mỗi giờ a ghép với 12 giờ gần nhất b (i = 1 là giờ hiện tại)
    select
        a.location_id, a.source, a.obs_hour,
        b.pm2_5 as c25, b.pm10 as c10,
        date_diff('hour', b.obs_hour, a.obs_hour) + 1 as i
    from h a
    join h b
      on a.location_id = b.location_id
     and a.source = b.source
     and b.obs_hour between a.obs_hour - interval '11' hour and a.obs_hour
),

w as (
    select
        location_id, source, obs_hour,
        coalesce(min(c25) / nullif(max(c25), 0), 1) as w25,
        coalesce(min(c10) / nullif(max(c10), 0), 1) as w10,
        count_if(i <= 3 and c25 is not null) as recent25,
        count_if(i <= 3 and c10 is not null) as recent10
    from win
    group by 1, 2, 3
),

nowcast as (
    select
        win.location_id, win.source, win.obs_hour,
        case
            when max(w.recent25) < 2 then null
            when max(w.w25) > 0.5
                then sum(power(w.w25, i - 1) * c25) / nullif(sum(case when c25 is not null then power(w.w25, i - 1) end), 0)
            else sum(power(0.5, i) * c25)
        end as pm2_5_nowcast,
        case
            when max(w.recent10) < 2 then null
            when max(w.w10) > 0.5
                then sum(power(w.w10, i - 1) * c10) / nullif(sum(case when c10 is not null then power(w.w10, i - 1) end), 0)
            else sum(power(0.5, i) * c10)
        end as pm10_nowcast
    from win
    join w using (location_id, source, obs_hour)
    group by 1, 2, 3
),

sub as (
    select
        h.*,
        n.pm2_5_nowcast,
        n.pm10_nowcast,
        {{ vn_aqi_sub_index('n.pm2_5_nowcast', 'pm2_5') }} as aqi_pm2_5,
        {{ vn_aqi_sub_index('n.pm10_nowcast', 'pm10') }} as aqi_pm10,
        {{ vn_aqi_sub_index('h.no2', 'no2') }} as aqi_no2,
        {{ vn_aqi_sub_index('h.so2', 'so2') }} as aqi_so2,
        {{ vn_aqi_sub_index('h.o3', 'o3') }} as aqi_o3,
        {{ vn_aqi_sub_index('h.co', 'co') }} as aqi_co
    from h
    join nowcast n using (location_id, source, obs_hour)
),

final as (
    select
        *,
        {{ greatest_ignore_nulls(['aqi_pm2_5', 'aqi_pm10', 'aqi_no2', 'aqi_so2', 'aqi_o3', 'aqi_co']) }} as vn_aqi
    from sub
)

select
    location_id,
    source,
    obs_hour,
    pm2_5, pm10, no2, so2, o3, co,
    pm2_5_nowcast, pm10_nowcast,
    aqi_pm2_5, aqi_pm10, aqi_no2, aqi_so2, aqi_o3, aqi_co,
    vn_aqi,
    {{ vn_aqi_level('vn_aqi') }} as aqi_level,
    {{ vn_aqi_category(vn_aqi_level('vn_aqi')) }} as aqi_category,
    case vn_aqi
        when aqi_pm2_5 then 'PM2.5' when aqi_pm10 then 'PM10' when aqi_o3 then 'O3'
        when aqi_no2 then 'NO2' when aqi_so2 then 'SO2' when aqi_co then 'CO'
    end as dominant_pollutant,
    temperature, humidity, wind_speed, wind_direction, precipitation,
    n_readings
from final
