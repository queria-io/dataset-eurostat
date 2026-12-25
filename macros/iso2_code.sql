{#
  国の行なら ISO 3166-1 alpha-2 のコード。合計と、国の中の地域は空。
  Eurostat のコードが ISO と違うのはギリシャ（EL → GR）だけ。FX（フランス本土）は ISO の国コードではないので空にする
#}
{% macro iso2_code(geo) -%}
case
    when {{ geo }} = 'EL' then 'GR'
    when {{ geo }} <> 'FX' and regexp_full_match({{ geo }}, '{{ var("reusable_countries") | trim }}') then {{ geo }}
end
{%- endmacro %}
