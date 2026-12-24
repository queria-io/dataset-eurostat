select
    dataset_code,
    title,
    strptime(last_updated_on, '%d.%m.%Y')::date as last_updated_on
from {{ ref('raw_contents') }}
