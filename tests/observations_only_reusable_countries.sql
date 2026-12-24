-- 商用で再利用できない国（英国、米国、日本など）の値が混ざっていない
select distinct geo_code
from {{ ref('observations') }}
where regexp_matches(geo_code, '^(UK|US|JP|CN|KR|CA|RU|XK|BY)')
