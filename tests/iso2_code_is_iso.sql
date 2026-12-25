-- 国の行には ISO の 2 文字コードがあり、Eurostat 独自のコードは残っていない
select distinct geo_code, iso2_code
from {{ ref('series') }}
where iso2_code in ('EL', 'FX', 'EU', 'EA')
    or (iso2_code is null and length(geo_code) = 2 and geo_code not in ('FX', 'EU', 'EA'))
