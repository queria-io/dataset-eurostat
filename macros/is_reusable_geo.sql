{# 国・国の中の地域（NUTS。先頭 2 文字が国）か、EU・ユーロ圏・EEA・EFTA の合計なら true #}
{% macro is_reusable_geo(geo) -%}
regexp_full_match({{ geo }}, '(({{ var("reusable_countries") | trim }})([0-9A-Z]{0,3})(_.*)?)|((EU|EA|EEA)[0-9]*(_.*)?)|(EFTA.*)')
{%- endmacro %}
