{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='event_id',
    partitioned_by=['day(obs_ts)']
) }}

-- Chuẩn hóa: đổi giờ UTC -> giờ Việt Nam, loại trùng theo event_id
with src as (
    select
        event_id,
        source,
        event_type,
        location_id,
        cast(from_iso8601_timestamp(observed_at) at time zone '{{ var("tz") }}' as timestamp(6)) as obs_ts,
        cast(from_iso8601_timestamp(ingested_at) at time zone '{{ var("tz") }}' as timestamp(6)) as ingested_ts,
        pm2_5, pm10, no2, so2, o3, co,
        temperature, humidity, wind_speed, wind_direction, precipitation, pressure,
        row_number() over (partition by event_id order by ingested_at desc) as rn
    from {{ source('bronze', 'observations') }}
    where event_type in ('air_quality', 'sensor', 'weather')
    {% if is_incremental() %}
      and dt >= date_format(current_date - interval '{{ var("lookback_days") }}' day, '%Y-%m-%d')
    {% endif %}
)

select * from src
where rn = 1
  and obs_ts is not null
