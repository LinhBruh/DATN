{# AQI thành phần: nội suy tuyến tính giữa 2 breakpoint (QĐ 1459/QĐ-TCMT) #}
{% macro vn_aqi_sub_index(conc, pollutant) -%}
{%- set bp = var('vn_aqi_breakpoints')[pollutant] -%}
{%- set I = [0, 50, 100, 150, 200, 300, 400, 500] -%}
case
    when {{ conc }} is null or {{ conc }} < 0 then null
    {%- for k in range(bp | length - 1) %}
    when {{ conc }} < {{ bp[k + 1] }} then cast(round(
        ({{ I[k + 1] }} - {{ I[k] }}) * 1.0 / ({{ bp[k + 1] }} - {{ bp[k] }}) * ({{ conc }} - {{ bp[k] }}) + {{ I[k] }}
    ) as integer)
    {%- endfor %}
    else 500
end
{%- endmacro %}

{# Mức 1..6 từ giá trị VN_AQI #}
{% macro vn_aqi_level(aqi) -%}
case
    when {{ aqi }} is null then null
    when {{ aqi }} <= 50 then 1
    when {{ aqi }} <= 100 then 2
    when {{ aqi }} <= 150 then 3
    when {{ aqi }} <= 200 then 4
    when {{ aqi }} <= 300 then 5
    else 6
end
{%- endmacro %}

{% macro vn_aqi_category(level) -%}
case {{ level }}
    when 1 then 'Tốt' when 2 then 'Trung bình' when 3 then 'Kém'
    when 4 then 'Xấu' when 5 then 'Rất xấu' when 6 then 'Nguy hại'
end
{%- endmacro %}

{# max bỏ qua null (greatest() của Trino trả về null nếu có 1 đối số null) #}
{% macro greatest_ignore_nulls(cols) -%}
nullif(greatest({% for c in cols %}coalesce({{ c }}, -1){% if not loop.last %}, {% endif %}{% endfor %}), -1)
{%- endmacro %}
