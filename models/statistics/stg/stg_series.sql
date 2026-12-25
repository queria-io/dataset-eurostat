{# 商用で再利用できる国・地域の系列だけを残す。データフローの名前（ESTAT:NAMA_10_GDP）は統計コードに直す #}

select
    lower(split_part(dataflow, ':', 2)) as dataset_code,
    series_key,
    dimensions['geo'] as geo_code,
    {{ iso2_code("dimensions['geo']") }} as iso2_code,
    dimensions
from {{ ref('raw_series') }}
where {{ is_reusable_geo("dimensions['geo']") }}
