{# 系列と、次元のコードの名前を次元の順につないだ系列名 #}

with entries as (
    select dataset_code, series_key, unnest(map_entries(dimensions)) as entry
    from {{ ref('stg_series') }}
),

codes as (
    select dataset_code, dimension, code, position, name
    from {{ ref('stg_codes') }}
),

labels as (
    select
        e.dataset_code,
        e.series_key,
        string_agg(coalesce(c.name, e.entry.value), ' | ' order by c.position) as name
    from entries e
    left join codes c
        on c.dataset_code = e.dataset_code
        and c.dimension = e.entry.key
        and c.code = e.entry.value
    group by e.dataset_code, e.series_key
)

select s.dataset_code, s.series_key, l.name, s.geo_code, s.iso2_code, s.dimensions
from {{ ref('stg_series') }} s
join labels l using (dataset_code, series_key)
order by s.dataset_code, s.series_key
