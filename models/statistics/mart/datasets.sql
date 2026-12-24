{# 収録した統計の一覧 #}

select
    c.dataset_code,
    c.title,
    c.last_updated_on,
    s.dimensions,
    s.series_count,
    'https://ec.europa.eu/eurostat/databrowser/product/view/' || c.dataset_code as source_url
from {{ ref('stg_contents') }} c
join (
    select dataset_code, any_value(map_keys(dimensions)) as dimensions, count(*) as series_count
    from {{ ref('stg_series') }}
    group by dataset_code
) s using (dataset_code)
order by c.dataset_code
