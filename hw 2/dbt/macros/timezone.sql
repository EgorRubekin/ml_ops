{% macro clickhouse__convert_timezone(column, target_tz, source_tz) %}
    toTimeZone({{ column }}, '{{ target_tz }}')
{% endmacro %}
