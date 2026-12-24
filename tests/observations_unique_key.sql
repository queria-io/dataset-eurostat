-- 1 行が 1 系列の 1 期
select dataset_code, series_key, time_period, count(*) as n
from {{ ref('observations') }}
group by all
having count(*) > 1
