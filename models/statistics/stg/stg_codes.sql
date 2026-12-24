select
    lower(split_part(c.dataflow, ':', 2)) as dataset_code,
    d.position,
    c.dimension,
    d.name as dimension_name,
    c.code,
    c.name
from {{ ref('raw_codes') }} c
join {{ ref('raw_dimensions') }} d using (dataflow, dimension)
where c.dimension != 'geo' or {{ is_reusable_geo('c.code') }}
