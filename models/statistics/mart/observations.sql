{# 値。系列に絞り込んで読むことが多いので、統計・系列・時期の順に並べる #}

select
    o.dataset_code,
    o.series_key,
    s.geo_code,
    s.iso2_code,
    o.time_period,
    o.year,
    o.value,
    o.flag,
    'https://ec.europa.eu/eurostat/databrowser/product/view/' || o.dataset_code as source_url
from {{ ref('stg_observations') }} o
join {{ ref('stg_series') }} s using (dataset_code, series_key)
order by o.dataset_code, o.series_key, o.time_period
