{# Dùng đúng tên schema khai báo (airq_silver / airq_gold) thay vì ghép với target #}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {{ custom_schema_name if custom_schema_name else target.schema }}
{%- endmacro %}
