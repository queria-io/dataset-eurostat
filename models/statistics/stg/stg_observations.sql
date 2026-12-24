select
    lower(split_part(dataflow, ':', 2)) as dataset_code,
    series_key,
    time_period,
    cast(left(time_period, 4) as integer) as year,
    value,
    attributes['OBS_FLAG'] as flag
from {{ ref('raw_observations') }}
